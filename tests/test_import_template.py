"""Blank CSV import templates: every heading is one the importer recognises."""
import os
import tempfile
import unittest
import uuid

_TMP = tempfile.mkdtemp()
os.environ.setdefault("SUPABASE_DB_URL", "sqlite:///" + os.path.join(_TMP, "tpl.db").replace("\\", "/"))
os.environ.setdefault("SECRET_KEY", "test")

from app import app  # noqa: E402
from models import db, Member, Profile  # noqa: E402
from services.finance import LEDGERS  # noqa: E402
from services.finance import ingestion, membership_import  # noqa: E402


class ImportTemplateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        with app.app_context():
            db.create_all()
            cls.ids = {}
            for role in ("encoder", "viewer"):
                pid = uuid.uuid4()
                mid = f"KNYC-T{role[0].upper()}{uuid.uuid4().hex[:4]}"
                db.session.add(Member(membership_id=mid, first_name=role, last_name="Tester", status="active"))
                db.session.flush()
                db.session.add(Profile(id=pid, membership_id=mid, email=f"{role}-{mid}@example.test", role=role, status="active"))
                cls.ids[role] = pid
            db.session.commit()

    def client(self, role):
        c = app.test_client()
        with c.session_transaction() as s:
            s["_user_id"] = str(self.ids[role])
            s["_fresh"] = True
        return c

    def test_every_template_round_trips_through_the_importer(self):
        for key in LEDGERS:
            data = ingestion.template_csv(key)
            self.assertTrue(data.startswith("\ufeff".encode("utf-8")))
            headers, rows = ingestion.read_table(f"{key}.csv", data)
            self.assertEqual(rows, [])
            if key == "membership_fees":
                self.assertTrue(membership_import.is_treasurer_format(headers))
            else:
                mapped = [ingestion.field_for_header(key, h) for h in headers]
                self.assertNotIn(None, mapped, key)
                self.assertTrue(set(LEDGERS[key].required_fields) <= set(mapped), key)

    def test_encoder_downloads_viewer_cannot(self):
        r = self.client("encoder").get("/financial/expenses/import-template.csv")
        self.assertEqual(r.status_code, 200)
        self.assertIn("attachment", r.headers["Content-Disposition"])
        self.assertIn("Expense_Date", r.get_data(as_text=True))
        r = self.client("viewer").get("/financial/expenses/import-template.csv")
        self.assertIn(r.status_code, (302, 403))
        self.assertEqual(self.client("encoder").get("/financial/nope/import-template.csv").status_code, 404)


if __name__ == "__main__":
    unittest.main()
