"""Event photos for the public Events page.

Photos live in Supabase Storage (free plan) in a public bucket, "event-images".
Every upload is checked, shrunk to at most 1600 px and saved as WebP, so a
poster takes roughly 100-300 KB. Photos of finished events are deleted by the
daily job (see app.cleanup_past_event_images), keeping well inside the free plan.

When Supabase is not configured (local development), photos are kept in
instance/event-images and served by the app instead.
"""
import io
import json
import logging
import os
import secrets
import urllib.error
import urllib.request

log = logging.getLogger(__name__)

BUCKET = "event-images"
MAX_UPLOAD_BYTES = 4 * 1024 * 1024        # Vercel refuses request bodies over 4.5 MB
MAX_SIDE = 1600
ALLOWED = {"JPEG", "PNG", "WEBP", "GIF"}
TIMEOUT = 15
LOCAL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "instance", BUCKET)


class ImageError(Exception):
    """A photo could not be accepted; the message is safe to show to officers."""


def _setting(*names):
    for name in names:
        value = (os.getenv(name) or "").strip()
        if value:
            return value
    return ""


def _remote():
    url = _setting("SUPABASE_URL").rstrip("/")
    key = _setting("SUPABASE_SECRET_KEY", "SUPABASE_SERVICE_ROLE_KEY")
    return (url, key) if url and key else (None, None)


def _headers(key, content_type="application/json"):
    headers = {"apikey": key, "Content-Type": content_type, "User-Agent": "kny-sp/1.0"}
    if not key.startswith("sb_"):
        headers["Authorization"] = f"Bearer {key}"
    return headers


def _call(method, url, key, data=None, content_type="application/json", extra=None):
    headers = _headers(key, content_type)
    headers.update(extra or {})
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as error:
        return error.code, error.read() or b""
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        log.error("Cannot reach Supabase Storage: %s", error)
        return 0, b""


def _ensure_bucket(base, key):
    status, _ = _call("GET", f"{base}/storage/v1/bucket/{BUCKET}", key)
    if status == 200:
        return True
    body = json.dumps({"id": BUCKET, "name": BUCKET, "public": True,
                       "file_size_limit": MAX_UPLOAD_BYTES,
                       "allowed_mime_types": ["image/webp"]}).encode()
    status, raw = _call("POST", f"{base}/storage/v1/bucket", key, data=body)
    if status in (200, 201) or b"already exists" in raw.lower():
        return True
    log.error("Could not create the %s bucket (%s): %s", BUCKET, status, raw[:200])
    return False


def prepare(file_storage):
    """Check and shrink an uploaded photo. Returns WebP bytes or raises ImageError."""
    from PIL import Image, ImageOps, UnidentifiedImageError

    raw = file_storage.read(MAX_UPLOAD_BYTES + 1)
    if not raw:
        raise ImageError("The photo was empty. Choose the file again.")
    if len(raw) > MAX_UPLOAD_BYTES:
        raise ImageError("That photo is larger than 4 MB. Use a smaller one (a phone screenshot of the poster works).")
    try:
        image = Image.open(io.BytesIO(raw))
        kind = image.format
        image = ImageOps.exif_transpose(image)
    except (UnidentifiedImageError, OSError, ValueError):
        raise ImageError("That file isn't a photo we can read. Use a JPG, PNG or WebP image.") from None
    if kind not in ALLOWED:
        raise ImageError("Use a JPG, PNG or WebP image.")
    if image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
    image.thumbnail((MAX_SIDE, MAX_SIDE))
    out = io.BytesIO()
    image.save(out, "WEBP", quality=82, method=4)
    return out.getvalue()


def save(file_storage):
    """Store an uploaded photo; returns its object path. Raises ImageError."""
    data = prepare(file_storage)
    name = f"{secrets.token_hex(12)}.webp"
    base, key = _remote()
    if not base:
        os.makedirs(LOCAL_DIR, exist_ok=True)
        with open(os.path.join(LOCAL_DIR, name), "wb") as handle:
            handle.write(data)
        return name
    if not _ensure_bucket(base, key):
        raise ImageError("Photo storage isn't available right now. Save without a photo and try again later.")
    status, raw = _call("POST", f"{base}/storage/v1/object/{BUCKET}/{name}", key, data=data,
                        content_type="image/webp", extra={"x-upsert": "false", "Cache-Control": "max-age=31536000"})
    if status not in (200, 201):
        log.error("Photo upload failed (%s): %s", status, raw[:200])
        raise ImageError("The photo couldn't be uploaded. Save without a photo and try again later.")
    return name


def delete(path):
    """Remove a stored photo. Returns True when it is gone (or never existed)."""
    if not path:
        return True
    name = os.path.basename(path)
    base, key = _remote()
    if not base:
        try:
            os.remove(os.path.join(LOCAL_DIR, name))
        except FileNotFoundError:
            pass
        return True
    body = json.dumps({"prefixes": [name]}).encode()
    status, raw = _call("DELETE", f"{base}/storage/v1/object/{BUCKET}", key, data=body)
    if status in (200, 204, 404):
        return True
    log.error("Photo delete failed (%s): %s", status, raw[:200])
    return False


def url_for_path(path):
    """Public address of a stored photo, or None."""
    if not path:
        return None
    base, _ = _remote()
    if not base:
        return f"/event-images/{os.path.basename(path)}"
    return f"{base}/storage/v1/object/public/{BUCKET}/{os.path.basename(path)}"


def local_path(name):
    """File path for the local-development fallback, or None."""
    if _remote()[0]:
        return None
    safe = os.path.basename(name)
    full = os.path.join(LOCAL_DIR, safe)
    return full if safe.endswith(".webp") and os.path.isfile(full) else None
