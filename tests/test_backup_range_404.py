"""Full backup, the past-month table view and the 404 page."""
import io
import json
import os
import tempfile
import unittest
import uuid
import zipfile
from datetime import date, timedelta
from decimal import Decimal
from unittest import mock

_TMP = tempfile.mkdtemp()
os.environ.setdefault("SUPABASE_DB_URL", "sqlite:///" + os.path.join(_TMP, "backup.db").replace("\\", "/"))
os.environ.setdefault("SECRET_KEY", "test")

import app as app_module  # noqa: E402
from app import app  # noqa: E402
from models import db, AuditLog, Fundraising, Member, Profile  # noqa: E402

CSRF = "backup-csrf"


class BackupRangeNotFoundTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        with app.app_context():
            db.create_all()
            cls.admin = uuid.uuid4()
            mid = f"KNYC-B{uuid.uuid4().hex[:5]}"
            db.session.add(Member(membership_id=mid, first_name="Bea", last_name="Admin", status="active"))
            db.session.flush()
            db.session.add(Profile(id=cls.admin, membership_id=mid, email=f"{mid}@example.test", role="admin", status="active"))
            today = date.today()
            db.session.add_all([
                Fundraising(fundraising_date=today - timedelta(days=3), activity="Recent Bake Sale", amount=Decimal("500")),
                Fundraising(fundraising_date=today - timedelta(days=200), activity="Old Fun Run", amount=Decimal("900")),
            ])
            db.session.commit()

    def client(self):
        c = app.test_client()
        with c.session_transaction() as s:
            s["_user_id"] = str(self.admin)
            s["_fresh"] = True
            s["_csrf_token"] = CSRF
        return c

    def test_ledger_opens_on_the_past_month(self):
        page = self.client().get("/financial/fundraising").get_data(as_text=True)
        self.assertIn("Recent Bake Sale", page)
        self.assertNotIn("Old Fun Run", page)
        self.assertIn("Show all records", page)
        page = self.client().get("/financial/fundraising?range=all").get_data(as_text=True)
        self.assertIn("Old Fun Run", page)
        self.assertIn("Show only the past month", page)

    def test_backup_needs_password_and_contains_everything(self):
        c = self.client()
        with mock.patch.object(app_module, "password_is_correct", return_value=False):
            r = c.post("/admin/backup", data={"csrf_token": CSRF, "password": "wrong"})
        self.assertEqual(r.status_code, 302)
        with mock.patch.object(app_module, "password_is_correct", return_value=True):
            r = c.post("/admin/backup", data={"csrf_token": CSRF, "password": "right"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.mimetype, "application/zip")
        zf = zipfile.ZipFile(io.BytesIO(r.data))
        names = zf.namelist()
        self.assertIn("data.json", names)
        self.assertIn("csv/fundraising.csv", names)
        self.assertNotIn("csv/password_reset_tokens.csv", names)
        data = json.loads(zf.read("data.json"))
        activities = {row["activity"] for row in data["tables"]["fundraising"]}
        self.assertTrue({"Recent Bake Sale", "Old Fun Run"} <= activities)
        with app.app_context():
            self.assertTrue(AuditLog.query.filter_by(action="backup").count() >= 1)

    def test_unknown_page_shows_friendly_404(self):
        r = app.test_client().get("/this-page-does-not-exist")
        self.assertEqual(r.status_code, 404)
        page = r.get_data(as_text=True)
        self.assertIn("This page wandered off", page)
        self.assertIn("Back to home", page)


if __name__ == "__main__":
    unittest.main()
