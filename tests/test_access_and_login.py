"""Sign-in by membership ID, organization roles, per-member access and the viewer's read-only view."""
import os
import tempfile
import unittest
import uuid
from datetime import date
from decimal import Decimal
from unittest import mock

_TMP = tempfile.mkdtemp()
os.environ.setdefault("SUPABASE_DB_URL", "sqlite:///" + os.path.join(_TMP, "access.db").replace("\\", "/"))
os.environ.setdefault("SECRET_KEY", "test")

import app as app_module  # noqa: E402
from app import app  # noqa: E402
from models import db, Member, Profile, MembershipFee, Sponsorship  # noqa: E402

CSRF = "access-csrf"


def unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:6].upper()}"


class AccessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        with app.app_context():
            db.create_all()
            cls.ids = {}
            for role in ("admin", "encoder", "viewer"):
                mid = unique("KNYC")
                db.session.add(Member(membership_id=mid, first_name=role.title(), last_name="Person",
                                      status="active", email=f"{mid.lower()}@example.test"))
                db.session.flush()
                pid = uuid.uuid4()
                db.session.add(Profile(id=pid, membership_id=mid, email=f"{mid.lower()}@example.test", role=role, status="active"))
                cls.ids[role] = (pid, mid)
            other = unique("KNYC")
            db.session.add(Member(membership_id=other, first_name="Ana", last_name="Secret", status="active"))
            db.session.flush()
            db.session.add_all([
                MembershipFee(membership_id=cls.ids["viewer"][1], year=2026, quarter="Q4", payment_date=date.today(), amount=Decimal("30")),
                MembershipFee(membership_id=other, year=2026, quarter="Q4", payment_date=date.today(), amount=Decimal("30")),
                Sponsorship(sponsorship_date=date.today(), sponsor_name="Juan Private Donor", amount=Decimal("1000")),
            ])
            db.session.commit()

    def client(self, role):
        c = app.test_client()
        with c.session_transaction() as s:
            s["_user_id"] = str(self.ids[role][0])
            s["_fresh"] = True
            s["_csrf_token"] = CSRF
        return c

    # ---- sign-in ----
    def test_sign_in_with_membership_id(self):
        pid, mid = self.ids["encoder"]
        c = app.test_client()
        with c.session_transaction() as s:
            s["_csrf_token"] = CSRF
        with mock.patch.object(app_module.supabase_auth, "sign_in", return_value={"id": pid}) as sign_in:
            r = c.post("/login", data={"csrf_token": CSRF, "membership_id": mid.lower(), "password": "pw"})
        self.assertEqual(r.status_code, 302)
        self.assertIn("/dashboard", r.headers["Location"])
        sign_in.assert_called_once_with(f"{mid.lower()}@example.test", "pw")   # email looked up behind the scenes

    def test_unknown_id_gets_the_same_answer(self):
        c = app.test_client()
        with c.session_transaction() as s:
            s["_csrf_token"] = CSRF
        with mock.patch.object(app_module.supabase_auth, "sign_in") as sign_in:
            r = c.post("/login", data={"csrf_token": CSRF, "membership_id": "NOPE-999", "password": "pw"})
        self.assertEqual(r.status_code, 401)
        self.assertIn("Invalid membership ID or password", r.get_data(as_text=True))
        sign_in.assert_not_called()

    # ---- viewer ----
    def test_viewer_sees_finances_read_only_without_names(self):
        v = self.client("viewer")
        page = v.get("/financial/membership-fees?range=all").get_data(as_text=True)
        self.assertIn("You", page)
        self.assertIn("Another member", page)
        self.assertNotIn("Secret", page)
        self.assertNotIn('data-action="edit"', page)
        self.assertNotIn("+ Add record", page)
        page = v.get("/financial/sponsorships?range=all").get_data(as_text=True)
        self.assertNotIn("Juan Private Donor", page)
        self.assertEqual(v.post("/financial/expenses/add", data={"csrf_token": CSRF}).status_code, 403)

    def test_viewer_events_view_only_and_no_email_pages(self):
        v = self.client("viewer")
        page = v.get("/admin/events").get_data(as_text=True)
        self.assertNotIn("+ Add meeting", page)
        self.assertEqual(v.get("/admin/notifications").status_code, 403)
        self.assertEqual(v.get("/admin/notifications/warning").status_code, 403)

    def test_my_info_shows_own_payments(self):
        page = self.client("viewer").get("/me").get_data(as_text=True)
        self.assertIn("My info", page)
        self.assertIn(self.ids["viewer"][1], page)
        self.assertIn("₱30.00", page)

    # ---- encoder ----
    def test_encoder_has_finances_and_communications_not_members(self):
        e = self.client("encoder")
        self.assertEqual(e.get("/admin/notifications/dues").status_code, 200)
        self.assertEqual(e.get("/admin/members").status_code, 403)

    # ---- members page: org roles and access ----
    def test_org_role_others_and_giving_access(self):
        a = self.client("admin")
        mid = unique("KNYC")
        with mock.patch.object(app_module.supabase_auth, "create_user", return_value=uuid.uuid4()), \
                mock.patch.object(app_module.notify_mailer, "is_configured", return_value=True), \
                mock.patch.object(app_module.accounts, "send_invite", return_value="sent"):
            a.post("/admin/members/add", data={
                "csrf_token": CSRF, "membership_id": mid, "first_name": "Rita", "last_name": "Cruz",
                "org_role_choice": "Others", "org_role_other": "Adviser", "status": "active",
                "email": f"{mid.lower()}@example.test", "access": "encoder"})
        with app.app_context():
            member = Member.query.filter_by(membership_id=mid).one()
            self.assertEqual(member.org_role, "Adviser")
            profile = Profile.query.filter_by(membership_id=mid).one()
            self.assertEqual(profile.role, "encoder")
            member_id = member.id
        a.post(f"/admin/members/{member_id}/edit", data={
            "csrf_token": CSRF, "membership_id": mid, "first_name": "Rita", "last_name": "Cruz",
            "org_role_choice": "Committee head", "status": "active", "email": f"{mid.lower()}@example.test", "access": "none"})
        with app.app_context():
            self.assertEqual(Member.query.filter_by(membership_id=mid).one().org_role, "Committee head")
            self.assertEqual(Profile.query.filter_by(membership_id=mid).one().status, "inactive")

    def test_access_needs_an_email(self):
        a = self.client("admin")
        mid = unique("KNYC")
        r = a.post("/admin/members/add", data={
            "csrf_token": CSRF, "membership_id": mid, "first_name": "No", "last_name": "Mail",
            "org_role_choice": "Official member", "status": "active", "access": "viewer"}, follow_redirects=True)
        self.assertIn("add the member", r.get_data(as_text=True))
        with app.app_context():
            self.assertIsNone(Profile.query.filter_by(membership_id=mid).first())


if __name__ == "__main__":
    unittest.main()
