"""Lead import — load a CSV of companies or contacts (Apollo export or pasted).

POST /leads/import uses this. Dedupes by domain (companies) and email (contacts),
feeding Workflow B. The Sheet's Leads tab has columns: domain, source, added by.
"""

import csv
import io


def import_leads(conn, csv_text):
    """Parse CSV text and upsert companies/contacts. Returns counts."""
    reader = csv.DictReader(io.StringIO(csv_text))
    companies = 0
    contacts = 0
    for row in reader:
        # normalise keys (strip/lower)
        row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
        email = row.get("email")
        domain = row.get("domain")
        if email:
            company_id = None
            if domain:
                company = _upsert_company_by_domain(conn, domain, row)
                company_id = company["id"] if company else None
            from app import db

            db.upsert_contact(conn, email, company_id=company_id, name=row.get("name"), role=row.get("role"))
            contacts += 1
        elif domain:
            _upsert_company_by_domain(conn, domain, row)
            companies += 1
    return {"companies": companies, "contacts": contacts}


def _upsert_company_by_domain(conn, domain, row):
    from app import db

    return db.upsert_company(
        conn,
        domain,
        name=row.get("name") or row.get("company"),
        employees_min=_int_or_none(row.get("employees_min")),
        employees_max=_int_or_none(row.get("employees_max")),
        funding_stage=row.get("funding_stage") or row.get("funding"),
        funding_date=row.get("funding_date"),
        careers_url=row.get("careers_url") or row.get("careers"),
        source=row.get("source"),
        added_by=row.get("added_by"),
    )


def _int_or_none(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
