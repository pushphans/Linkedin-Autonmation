"""Tests for lead import (CSV of companies or contacts)."""

import pytest

from app import db
from app.leads import import_leads


@pytest.fixture
def conn(tmp_path):
    return db.init_db(tmp_path / "app.db")


def test_import_companies_csv(conn):
    csv_text = "domain,name,employees_max,funding\nacme.com,Acme,40,Series A\nbeta.com,Beta,20,Seed\n"
    result = import_leads(conn, csv_text)
    assert result == {"companies": 2, "contacts": 0}
    assert db.get_company_by_domain(conn, "acme.com")["name"] == "Acme"
    assert db.get_company_by_domain(conn, "acme.com")["employees_max"] == 40


def test_import_contacts_csv_with_company(conn):
    csv_text = "email,name,role,domain\nhr@acme.com,Jane,HR,acme.com\n"
    result = import_leads(conn, csv_text)
    assert result == {"companies": 0, "contacts": 1}
    contact = db.get_contact_by_email(conn, "hr@acme.com")
    assert contact["name"] == "Jane"
    # company created from the domain column
    assert db.get_company_by_domain(conn, "acme.com") is not None


def test_import_dedupes_by_domain(conn):
    import_leads(conn, "domain\nacme.com\n")
    import_leads(conn, "domain\nacme.com\n")
    assert len(db.list_companies(conn)) == 1


def test_import_dedupes_contacts_by_email(conn):
    import_leads(conn, "email\nhr@acme.com\n")
    import_leads(conn, "email\nhr@acme.com\n")
    assert len(db.list_contacts(conn)) == 1


def test_import_empty_csv(conn):
    assert import_leads(conn, "") == {"companies": 0, "contacts": 0}
