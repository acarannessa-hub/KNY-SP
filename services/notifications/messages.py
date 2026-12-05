"""Wording of every email the website sends. Each function returns (subject, body)."""

from datetime import date, timezone
from zoneinfo import ZoneInfo

from .mailer import ORG_NAME

MANILA = ZoneInfo("Asia/Manila")

WARNING_CATEGORIES = {
    "dues": "Unpaid membership dues",
    "meetings": "Missed meetings",
    "conduct": "Conduct",
    "other": "Other",
}


def as_utc(dt):
    """Stored times are UTC; some databases hand them back without a zone."""
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt


def local(dt):
    return as_utc(dt).astimezone(MANILA)


def when_text(dt):
    d = local(dt)
    hour = d.strftime("%I").lstrip("0") or "12"
    return f"{d.strftime('%A')}, {d.day} {d.strftime('%B %Y')}, {hour}:{d.strftime('%M %p')}"


def short_date(dt):
    d = local(dt)
    return f"{d.strftime('%b')} {d.day}"


def kind_word(event):
    return "meeting" if event.kind == "meeting" else "event"


def _details(event):
    lines = [f"What: {event.title}", f"When: {when_text(event.starts_at)}"]
    if event.location:
        lines.append(f"Where: {event.location}")
    text = "\n".join(lines)
    if event.description:
        text += "\n\n" + event.description.strip()
    return text


def _sign_off():
    return f"Thank you,\n{ORG_NAME}"


def event_reminder(event, first_name, today):
    days = (local(event.starts_at).date() - today).days
    if days <= 0:
        phrase, short = "today", "today"
    elif days == 1:
        phrase, short = "tomorrow", "tomorrow"
    else:
        phrase, short = f"in {days} days", f"in {days} days"
    subject = f"Reminder: {event.title} {short} ({short_date(event.starts_at)})"
    body = (
        f"Hi {first_name},\n\n"
        f"This is a reminder that our {kind_word(event)} is {phrase}.\n\n"
        f"{_details(event)}\n\n"
        f"See you there!\n\n{_sign_off()}"
    )
    return subject, body


def event_announcement(event, first_name):
    label = "New meeting" if event.kind == "meeting" else "Upcoming event"
    subject = f"{label}: {event.title} ({short_date(event.starts_at)})"
    body = (
        f"Hi {first_name},\n\n"
        f"You're invited to our upcoming {kind_word(event)}.\n\n"
        f"{_details(event)}\n\n"
        f"We'll send you a reminder a few days before.\n\n{_sign_off()}"
    )
    return subject, body


def event_cancelled(event, first_name):
    subject = f"Cancelled: {event.title} ({short_date(event.starts_at)})"
    body = (
        f"Hi {first_name},\n\n"
        f"Please note that our {kind_word(event)} \"{event.title}\" scheduled for "
        f"{when_text(event.starts_at)} has been cancelled.\n\n"
        f"We'll let you know if it is rescheduled.\n\n{_sign_off()}"
    )
    return subject, body


def peso(amount):
    return f"₱{amount:,.2f}"


def dues_reminder(first_name, year, quarter, state, balance=None, note=""):
    period = f"{quarter} {year}"   # quarter is "Q1".."Q4"
    subject = f"Reminder: {period} membership dues"
    if state == "partial" and balance:
        status = (f"our records show a partial payment for your {period} membership dues, "
                  f"with a remaining balance of {peso(balance)}.")
    elif state == "unpaid" and balance:
        status = f"our records show that your {period} membership dues of {peso(balance)} are not yet paid."
    else:
        status = f"our records don't show a payment for your {period} membership dues yet."
    body = f"Hi {first_name},\n\nThis is a friendly reminder that {status}"
    if note.strip():
        body += "\n\n" + note.strip()
    body += (
        "\n\nIf you have already paid, please reply with your proof of payment so the "
        "treasurer can update the records, and disregard this reminder.\n\n"
        f"{_sign_off()}"
    )
    return subject, body


def warning(first_name, category, message):
    label = WARNING_CATEGORIES.get(category, "Notice")
    subject = f"Notice from {ORG_NAME}: {label}"
    body = (
        f"Hi {first_name},\n\n{message.strip()}\n\n"
        "If you have questions or concerns, please reply to this email or talk to "
        f"one of the officers.\n\n{_sign_off()}"
    )
    return subject, body


def test_email(sender_name):
    subject = f"Test email from the {ORG_NAME} website"
    body = (
        f"Hi {sender_name},\n\n"
        "This is a test. If you can read this, the website can send email: dues "
        "reminders, meeting and event reminders, and notices will reach members.\n\n"
        f"{_sign_off()}"
    )
    return subject, body


def password_reset(first_name, link, minutes):
    subject = f"Reset your {ORG_NAME} password"
    body = (
        f"Hi {first_name},\n\n"
        "Someone (hopefully you) asked to reset the password for your account on "
        f"the {ORG_NAME} website. To choose a new password, open this link:\n\n"
        f"{link}\n\n"
        f"The link works once and expires in {minutes} minutes.\n\n"
        "If you didn't ask for this, you can ignore this email. Your password "
        "stays the same.\n\n"
        f"{_sign_off()}"
    )
    return subject, body


def account_invite(first_name, link, login_id, role_label, hours):
    subject = f"Your account on the {ORG_NAME} website"
    role = f" as {role_label}" if role_label else ""
    body = (
        f"Hi {first_name},\n\n"
        f"An account has been created for you{role} on the {ORG_NAME} website.\n\n"
        f"You sign in with your membership ID: {login_id}\n"
        "(Your email is only used if you ever forget your password.)\n\n"
        "To start, choose your own password with this link:\n\n"
        f"{link}\n\n"
        f"The link works once and expires in {hours} hours. If it expires, use "
        "\"Forgot Password?\" on the login page to get a new one.\n\n"
        f"{_sign_off()}"
    )
    return subject, body


def export_requested(first_name, requester_email, summary, purpose, review_url):
    subject = f"Export request from {requester_email}"
    body = (
        f"Hi {first_name},\n\n"
        f"{requester_email} asked to export: {summary}.\n\n"
        f"Purpose: {purpose}\n\n"
        f"Review it here: {review_url}\n\n"
        f"{_sign_off()}"
    )
    return subject, body


def export_decided(first_name, approved, summary, note, expires_text, exports_url):
    if approved:
        subject = "Your export request was approved"
        body = (f"Hi {first_name},\n\nYour request to export {summary} was approved.\n\n"
                f"Download it from the Exports page before {expires_text}: {exports_url}")
    else:
        subject = "Your export request was not approved"
        body = f"Hi {first_name},\n\nYour request to export {summary} was not approved."
    if note:
        body += f"\n\nNote from the administrator: {note}"
    body += ("\n\nThe file may contain personal data. Use it only for organization business "
             "and delete it when you no longer need it.\n\n" if approved else "\n\n") + _sign_off()
    return subject, body


def password_changed(first_name, how):
    subject = f"Your {ORG_NAME} password was changed"
    body = (
        f"Hi {first_name},\n\n"
        f"The password for your account on the {ORG_NAME} website was just changed {how}.\n\n"
        "If this was you, there's nothing else to do.\n\n"
        "If it wasn't you, use \"Forgot Password?\" on the login page right away to "
        "set a new password, and tell an administrator.\n\n"
        f"{_sign_off()}"
    )
    return subject, body


def today_in_manila(now):
    return now.astimezone(MANILA).date() if now else date.today()
