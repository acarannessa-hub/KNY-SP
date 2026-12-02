"""Public contact form: delivery to the organization inbox and spam guards."""
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

_TMP = tempfile.mkdtemp()
os.environ.setdefault("SUPABASE_DB_URL", "sqlite:///" + os.path.join(_TMP, "contact.db").replace("\\", "/"))
os.environ.setdefault("SECRET_KEY", "test")

from app import app  # noqa: E402
from models import db, NotificationLog  # noqa: E402
from services import contact  # noqa: E402
from services.notifications import mailer  # noqa: E402

CSRF = "contact-csrf"
SENT = []


class FakeMailer:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def send(self, to, subject, text, reply_to=None, footer=None):
        SENT.append({"to": to, "subject": subject, "text": text, "reply_to": reply_to, "footer": footer})


class BrokenMailer(FakeMailer):
    def send(self, *a, **k):
        raise mailer.MailError("Gmail refused the login.")


class ContactFormTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        with app.app_context():
            db.create_all()

    def setUp(self):
        SENT.clear()
        with app.app_context():
            NotificationLog.query.filter_by(kind="contact_message").delete()
            db.session.commit()
        self.c = app.test_client()
        with self.c.session_transaction() as s:
            s["_csrf_token"] = CSRF
        os.environ["SMTP_USER"] = "org@example.test"
        os.environ["SMTP_PASSWORD"] = "app-password"
        self.patch = mock.patch.object(mailer, "Mailer", FakeMailer)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()

    def token(self, seconds_ago=10):
        with app.app_context():
            issued = datetime.now(timezone.utc) - timedelta(seconds=seconds_ago)
            with mock.patch("itsdangerous.timed.TimestampSigner.get_timestamp", return_value=int(issued.timestamp())):
                return contact.new_token(app.secret_key)

    def post(self, **over):
        data = {"csrf_token": CSRF, "form_token": self.token(), "name": "Juan Dela Cruz",
                "email": "juan@example.test", "subject": "Volunteering",
                "message": "Hello! How can I join your next clean-up drive?"}
        data.update(over)
        return self.c.post("/contact", data=data, follow_redirects=True)

    def test_message_reaches_org_inbox_with_reply_to(self):
        r = self.post()
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(SENT), 1)
        self.assertEqual(SENT[0]["to"], "org@example.test")
        self.assertIn("juan@example.test", SENT[0]["reply_to"])
        self.assertIn("How can I join", SENT[0]["text"])
        self.assertIn("contact form", SENT[0]["footer"])
        self.assertIn("Your message was sent", r.get_data(as_text=True))
        with app.app_context():
            self.assertEqual(NotificationLog.query.filter_by(kind="contact_message", status="sent").count(), 1)

    def test_honeypot_and_too_fast_send_nothing(self):
        self.post(website="http://spam.example")
        self.post(form_token=self.token(seconds_ago=0))
        self.assertEqual(SENT, [])

    def test_expired_form_and_bad_email_are_explained(self):
        r = self.post(form_token=self.token(seconds_ago=3 * 60 * 60))
        self.assertIn("form expired", r.get_data(as_text=True))
        r = self.post(email="not-an-email")
        page = r.get_data(as_text=True)
        self.assertIn("valid email address", page)
        self.assertIn("How can I join", page)          # what they typed is kept
        self.assertEqual(SENT, [])

    def test_header_injection_is_neutralised(self):
        self.post(subject="Hi\r\nBcc: victim@example.test")
        self.assertEqual(len(SENT), 1)
        self.assertNotIn("\n", SENT[0]["subject"])

    def test_per_sender_hourly_limit(self):
        for _ in range(3):
            self.post()
        r = self.post()
        self.assertEqual(len(SENT), 3)
        self.assertIn("several messages in the last hour", r.get_data(as_text=True))

    def test_delivery_failure_is_logged_and_explained(self):
        with mock.patch.object(mailer, "Mailer", BrokenMailer):
            r = self.post()
        self.assertIn("be sent right now", r.get_data(as_text=True))
        with app.app_context():
            self.assertEqual(NotificationLog.query.filter_by(kind="contact_message", status="failed").count(), 1)


if __name__ == "__main__":
    unittest.main()
