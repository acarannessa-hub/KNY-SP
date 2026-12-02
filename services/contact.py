"""The public contact form: checks, spam guards and delivery to the organization inbox.

Messages are emailed to CONTACT_TO (optional setting) or, by default, to the
organization's Gmail that already sends the portal's emails (SMTP_USER). The
visitor's address is set as Reply-To, so officers answer with a normal reply.
Each message is logged in notification_log (kind "contact_message"), which is
what the hourly limits count.

Spam guards, no outside service needed:
  * a hidden "website" field people never fill in (bots do);
  * a signed timestamp: forms sent within 3 seconds of loading, or older than
    two hours, are not accepted;
  * at most 3 messages per sender address and 30 overall per hour.
"""
import os
import re
from datetime import datetime, timedelta, timezone
from email.utils import formataddr

from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from models import db, NotificationLog
from services.notifications import mailer

MIN_SECONDS = 3
MAX_AGE = 2 * 60 * 60
PER_SENDER_PER_HOUR = 3
TOTAL_PER_HOUR = 30
LIMITS = {"name": 150, "email": 254, "subject": 200, "message": 5000}
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
FOOTER = "\n\n--\nSent from the contact form on the Kaya Natin! Youth – Candelaria website."


class Spam(Exception):
    """Looks automated: pretend it worked, send nothing."""


def _serializer(secret):
    return URLSafeTimedSerializer(secret, salt="contact-form")


def new_token(secret):
    return _serializer(secret).dumps("contact")


def check_token(secret, token, now=None):
    """Returns "" when fine, or a message for an expired form. Raises Spam if too fast."""
    try:
        _, issued = _serializer(secret).loads(token or "", max_age=MAX_AGE, return_timestamp=True)
    except SignatureExpired:
        return "This page was open for a long time, so the form expired. Please send your message again."
    except BadSignature:
        raise Spam() from None
    now = now or datetime.now(timezone.utc)
    if (now - issued).total_seconds() < MIN_SECONDS:
        raise Spam()
    return ""


def clean(form):
    """(values, errors). Line breaks are removed from single-line fields."""
    values = {}
    for key in LIMITS:
        value = (form.get(key) or "").strip()
        if key != "message":
            value = re.sub(r"[\r\n]+", " ", value)
        values[key] = value
    errors = []
    if not values["name"]:
        errors.append("Please enter your name.")
    if not EMAIL_RE.match(values["email"]):
        errors.append("Please enter a valid email address so we can reply.")
    if not values["subject"]:
        errors.append("Please add a subject.")
    if len(values["message"]) < 10:
        errors.append("Please write a message (at least a sentence).")
    for key, limit in LIMITS.items():
        if len(values[key]) > limit:
            errors.append(f"The {key} is too long (up to {limit} characters).")
    return values, errors


def over_limit(email, now=None):
    now = now or datetime.now(timezone.utc)
    recent = NotificationLog.query.filter(
        NotificationLog.kind == "contact_message",
        NotificationLog.created_at >= now - timedelta(hours=1),
    )
    if recent.count() >= TOTAL_PER_HOUR:
        return True
    return recent.filter(db.func.lower(NotificationLog.sent_by) == email.lower()).count() >= PER_SENDER_PER_HOUR


def inbox():
    return (os.getenv("CONTACT_TO") or "").strip() or mailer.sender_address()


def deliver(values):
    """Email the message to the organization and log it. Returns (ok, error_text)."""
    to = inbox()
    subject = f"Website message: {values['subject']}"[:255]
    body = (
        "New message from the website contact form.\n\n"
        f"Name: {values['name']}\n"
        f"Email: {values['email']}\n"
        f"Subject: {values['subject']}\n\n"
        f"{values['message']}\n\n"
        f"Press Reply to answer {values['name']} directly."
    )
    entry = NotificationLog(kind="contact_message", subject=subject, body=body,
                            recipient_email=to, recipient_name="Organization inbox",
                            status="failed", sent_by=values["email"][:150])
    ok, error = False, ""
    if not to or not mailer.is_configured():
        error = "Email is not set up."
    else:
        try:
            with mailer.Mailer() as m:
                m.send(to, subject, body, reply_to=formataddr((values["name"], values["email"])), footer=FOOTER)
            ok = True
        except mailer.MailError as exc:
            error = str(exc)
    entry.status = "sent" if ok else "failed"
    entry.error = error or None
    db.session.add(entry)
    db.session.commit()
    return ok, error
