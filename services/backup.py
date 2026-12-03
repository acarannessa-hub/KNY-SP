"""Full data backup: one ZIP an admin can download and keep somewhere safe.

Inside the ZIP:
    data.json        every row of every table, exactly as stored (for restoring)
    csv/<table>.csv  the same rows as spreadsheets, safe to open in Excel
    README.txt       what is inside, when it was made, and row counts

Personal data is included (member names, emails, payers...), so the download
needs the admin's password and is recorded in the audit log. Password reset
tokens are left out on purpose: they are short-lived secrets and useless in a
backup. Nothing here touches Flask.
"""
import csv
import io
import json
import zipfile
from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import UUID

from sqlalchemy import inspect

from models import (
    db, Member, Profile, Fundraising, Sponsorship, MembershipFee, Expense, Due,
    AuditLog, ExportRequest, Event, NotificationLog,
)
from services.exports import safe_text

TABLES = [Member, Profile, Fundraising, Sponsorship, MembershipFee, Expense, Due,
          Event, NotificationLog, ExportRequest, AuditLog]


def _plain(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, UUID):
        return str(value)
    return value


def _rows(model):
    columns = [c.key for c in inspect(model).mapper.column_attrs]
    rows = []
    for record in model.query.order_by(*inspect(model).primary_key).all():
        rows.append({name: _plain(getattr(record, name)) for name in columns})
    return columns, rows


def build_zip(made_by="", now=None):
    """Return (zip_bytes, counts) for every table in TABLES."""
    now = now or datetime.now(timezone.utc)
    data, counts = {}, {}
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for model in TABLES:
            table = model.__tablename__
            columns, rows = _rows(model)
            data[table] = rows
            counts[table] = len(rows)
            out = io.StringIO()
            writer = csv.writer(out)
            writer.writerow(columns)
            for row in rows:
                writer.writerow([
                    safe_text(json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else ("" if v is None else v))
                    for v in (row[c] for c in columns)
                ])
            zf.writestr(f"csv/{table}.csv", "﻿" + out.getvalue())
        zf.writestr("data.json", json.dumps(
            {"made_at": now.isoformat(), "made_by": made_by, "tables": data},
            ensure_ascii=False, indent=1, default=str))
        lines = [
            "Kaya Natin! Youth – Candelaria: full data backup",
            f"Made: {now.astimezone().strftime('%Y-%m-%d %H:%M %Z')} by {made_by or 'an admin'}",
            "",
            "CONTAINS PERSONAL DATA (Data Privacy Act of 2012). Keep it private and",
            "store it somewhere only officers can reach, e.g. the organization's Google Drive.",
            "",
            "data.json  every row exactly as stored, for restoring if ever needed",
            "csv/       the same tables as spreadsheets for reading",
            "",
            "Rows per table:",
        ] + [f"  {table}: {count}" for table, count in counts.items()]
        zf.writestr("README.txt", "\n".join(lines) + "\n")
    return buffer.getvalue(), counts
