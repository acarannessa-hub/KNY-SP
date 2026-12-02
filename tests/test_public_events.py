"""Portal-managed events on the public Events page, with photos and clean-up."""
import io
import os
import shutil
import tempfile
import unittest
import uuid
from datetime import datetime, timedelta, timezone

_TMP = tempfile.mkdtemp()
os.environ.setdefault("SUPABASE_DB_URL", "sqlite:///" + os.path.join(_TMP, "events.db").replace("\\", "/"))
os.environ.setdefault("SECRET_KEY", "test")
os.environ.setdefault("CRON_SECRET", "cron-test")
for name in ("SUPABASE_URL", "SUPABASE_SECRET_KEY", "SUPABASE_SERVICE_ROLE_KEY"):
    os.environ.pop(name, None)      # photos go to the local fallback folder

from app import app, cleanup_past_event_images  # noqa: E402
from models import db, Event, Member, Profile  # noqa: E402
from services import event_images  # noqa: E402

CSRF = "events-csrf"


def png_bytes(size=(2400, 1200)):
    from PIL import Image
    out = io.BytesIO()
    Image.new("RGB", size, (117, 98, 181)).save(out, "PNG")
    out.seek(0)
    return out


class PublicEventsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.admin_id = uuid.uuid4()
        with app.app_context():
            db.create_all()
            if not Profile.query.filter_by(email="events-admin@example.test").first():
                db.session.add(Member(membership_id="KNYC-E01", first_name="Eve", last_name="Admin", status="active"))
                db.session.flush()
                db.session.add(Profile(id=cls.admin_id, membership_id="KNYC-E01",
                                       email="events-admin@example.test", role="admin", status="active"))
                db.session.commit()
            else:
                cls.admin_id = Profile.query.filter_by(email="events-admin@example.test").first().id

    def setUp(self):
        with app.app_context():
            for e in Event.query.all():
                event_images.delete(e.image_path)
                db.session.delete(e)
            db.session.commit()
        self.c = app.test_client()
        with self.c.session_transaction() as s:
            s["_user_id"] = str(self.admin_id)
            s["_fresh"] = True
            s["_csrf_token"] = CSRF

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(event_images.LOCAL_DIR, ignore_errors=True)

    def add(self, **fields):
        data = {"csrf_token": CSRF, "date": "", "time": "", "location": "", "description": ""}
        data.update(fields)
        response = self.c.post("/admin/events/add", data=data, content_type="multipart/form-data")
        self.flashes = self.c.get("/admin/events").get_data(as_text=True)   # consume the confirmation message
        return response

    def future(self, days=5):
        return (datetime.now(timezone.utc) + timedelta(days=days)).strftime("%Y-%m-%d")

    def test_public_event_with_photo_and_private_meeting(self):
        self.add(title="Coastal Clean-up", kind="event", date=self.future(), time="08:00",
                 location="Candelaria beach", is_public="1", is_featured="1", photo=(png_bytes(), "poster.png"))
        self.add(title="Officers Meeting", kind="meeting", date=self.future(), time="18:00", is_public="1", is_featured="1")
        with app.app_context():
            ev = Event.query.filter_by(title="Coastal Clean-up").one()
            self.assertTrue(ev.is_public and ev.is_featured and ev.image_path)
            from PIL import Image
            with Image.open(event_images.local_path(ev.image_path)) as img:
                self.assertLessEqual(max(img.size), 1600)        # shrunk
                self.assertEqual(img.format, "WEBP")
            self.assertFalse(Event.query.filter_by(title="Officers Meeting").one().is_public)
        page = self.c.get("/events").get_data(as_text=True)
        self.assertIn("Coastal Clean-up", page)
        self.assertIn("Candelaria beach", page)
        self.assertIn("/event-images/", page)
        self.assertNotIn("Officers Meeting", page)

    def test_announcement_posts_without_time_and_expires(self):
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        self.add(title="Registration open", kind="announcement", date=today, description="Sign up at the hall.")
        with app.app_context():
            a = Event.query.filter_by(title="Registration open").one()
            self.assertTrue(a.is_public)
            self.assertIsNotNone(a.show_until)
        self.assertIn("Registration open", self.c.get("/events").get_data(as_text=True))
        with app.app_context():
            a = Event.query.filter_by(title="Registration open").one()
            a.show_until = datetime.now(timezone.utc) - timedelta(days=1)
            db.session.commit()
        self.assertNotIn("Registration open", self.c.get("/events").get_data(as_text=True))

    def test_past_event_photo_is_deleted_by_cleanup(self):
        self.add(title="Old Fun Run", kind="event", date=self.future(), time="06:00", is_public="1",
                 photo=(png_bytes((800, 600)), "run.png"))
        with app.app_context():
            ev = Event.query.filter_by(title="Old Fun Run").one()
            path = ev.image_path
            self.assertTrue(event_images.local_path(path))
            ev.starts_at = datetime.now(timezone.utc) - timedelta(days=2)
            db.session.commit()
            self.assertEqual(cleanup_past_event_images(), 1)
            self.assertIsNone(Event.query.filter_by(title="Old Fun Run").one().image_path)
            self.assertIsNone(event_images.local_path(path))
        self.assertNotIn("Old Fun Run", self.c.get("/events").get_data(as_text=True))

    def test_bad_file_is_refused_but_event_saved(self):
        self.add(title="Youth Summit", kind="event", date=self.future(), time="09:00", is_public="1",
                 photo=(io.BytesIO(b"not an image"), "notes.txt"))
        with app.app_context():
            ev = Event.query.filter_by(title="Youth Summit").one()
            self.assertIsNone(ev.image_path)

    def test_announcements_get_no_reminders(self):
        from services.notifications import service as notify
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        self.add(title="Notice", kind="announcement", date=today)
        with app.app_context():
            report = notify.run_daily_reminders()
            self.assertEqual(report.get("events", 0), 0)


if __name__ == "__main__":
    unittest.main()
