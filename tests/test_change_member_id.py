"""Changing a member's ID moves their account, payments and dues (with foreign keys enforced)."""
import os
import tempfile
import unittest
import uuid
from datetime import date
from decimal import Decimal

_TMP = tempfile.mkdtemp()
os.environ.setdefault("SUPABASE_DB_URL", "sqlite:///" + os.path.join(_TMP, "ids.db").replace("\\", "/"))
os.environ.setdefault("SECRET_KEY", "test")

from sqlalchemy import event  # noqa: E402

from app import app  # noqa: E402
from models import db, Due, Member, MembershipFee, Profile  # noqa: E402

CSRF = "ids-csrf"


class ChangeMemberIdTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        with app.app_context():
            # Enforce foreign keys like PostgreSQL does in production.
            if db.engine.dialect.name == "sqlite":
                @event.listens_for(db.engine, "connect")
                def _fk_on(dbapi_conn, _record):
                    dbapi_conn.execute("PRAGMA foreign_keys=ON")
            db.create_all()
            cls.admin = uuid.uuid4()
            admin_mid = f"ADM-{uuid.uuid4().hex[:5]}"
            db.session.add(Member(membership_id=admin_mid, first_name="Ad", last_name="Min", status="active"))
            db.session.flush()
            db.session.add(Profile(id=cls.admin, membership_id=admin_mid, email=f"{admin_mid}@example.test", role="admin", status="active"))
            cls.old = f"OLD-{uuid.uuid4().hex[:5]}"
            member = Member(membership_id=cls.old, first_name="Mia", last_name="Moved", status="active", email=f"{cls.old}@example.test")
            db.session.add(member)
            db.session.flush()
            cls.member_pk = member.id
            cls.account = uuid.uuid4()
            db.session.add(Profile(id=cls.account, membership_id=cls.old, email=f"{cls.old}@example.test", role="viewer", status="active"))
            db.session.add(MembershipFee(membership_id=cls.old, year=2026, quarter="Q1", payment_date=date.today(), amount=Decimal("30")))
            db.session.add(Due(membership_id=cls.old, year=2026, quarter="Q1", amount_due=Decimal("30"),
                               amount_paid=Decimal("30"), balance=Decimal("0"), status="paid"))
            db.session.commit()

    def test_changing_the_id_moves_everything(self):
        c = app.test_client()
        with c.session_transaction() as s:
            s["_user_id"] = str(self.admin)
            s["_fresh"] = True
            s["_csrf_token"] = CSRF
        new = f"NEW-{uuid.uuid4().hex[:5]}"
        r = c.post(f"/admin/members/{self.member_pk}/edit", data={
            "csrf_token": CSRF, "membership_id": new, "first_name": "Mia", "last_name": "Moved",
            "org_role_choice": "Official member", "status": "active", "email": f"{self.old}@example.test",
            "access": "viewer"})
        self.assertEqual(r.status_code, 302)
        with app.app_context():
            self.assertEqual(db.session.get(Member, self.member_pk).membership_id, new)
            self.assertEqual(db.session.get(Profile, self.account).membership_id, new)
            self.assertEqual(MembershipFee.query.filter_by(membership_id=new).count(), 1)
            self.assertEqual(Due.query.filter_by(membership_id=new).count(), 1)
            self.assertEqual(MembershipFee.query.filter_by(membership_id=self.old).count(), 0)


if __name__ == "__main__":
    unittest.main()
