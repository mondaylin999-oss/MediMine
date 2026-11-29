"""Tests for the bulk medicine importer (no network required)."""
from sqlalchemy import select

from app.models import MedicalSource, Medicine
from app.seed.import_medicines import (SOURCE_TITLE, filter_records, import_records, load_dataset)


def test_filter_records_keeps_drugs_and_adds_inn_aliases():
    raw = [
        {"rxcui": "1", "name": "TestDrugAlpha"},
        {"rxcui": "1", "name": "testdrugalpha"},              # duplicate after normalisation
        {"rxcui": "2", "name": "((2s,3s)-chemical-name)"},    # IUPAC-style, not drug-like
        {"rxcui": "3", "name": "ginger root extract"},        # botanical
        {"rxcui": "4", "name": "polyethylene glycol 3350"},   # digits/strength
        {"rxcui": "161", "name": "acetaminophen"},            # USAN with an INN alias
    ]
    out = filter_records(raw)
    names = [r["name"] for r in out]
    assert names == sorted(names)
    assert "testdrugalpha" in names and names.count("testdrugalpha") == 1
    assert "ginger root extract" not in names
    assert "polyethylene glycol 3350" not in names
    assert "paracetamol" in names, "INN alias should be searchable"
    paracetamol = next(r for r in out if r["name"] == "paracetamol")
    assert paracetamol["rxcui"] == "161"


def test_bundled_dataset_contains_thousands_of_unique_ingredients():
    records = load_dataset()
    assert len(records) >= 7000
    assert all(r["name"] == r["name"].lower() for r in records)
    assert len({r["name"] for r in records}) == len(records)
    assert any(r["name"] == "metformin" for r in records)
    assert any(r["name"] == "paracetamol" for r in records)


def test_import_is_idempotent_and_writes_draft_rows(db):
    records = [{"rxcui": "999001", "name": "testmedalpha"}, {"rxcui": "999002", "name": "testmedbeta"}]
    first = import_records(db, records)
    assert first["created"] == 2 and first["skipped"] == 0

    second = import_records(db, records)
    assert second["created"] == 0 and second["skipped"] == 2

    med = db.scalar(select(Medicine).where(Medicine.generic_name == "testmedalpha"))
    assert med is not None
    assert med.review_status == "draft" and med.is_demo is False
    assert med.rxnorm_cui == "999001"
    assert [i.ingredient_name for i in med.ingredients] == ["testmedalpha"]

    source = db.scalar(select(MedicalSource).where(MedicalSource.title == SOURCE_TITLE))
    assert source is not None and source.review_status == "pending_evaluation"
    assert source.licensing and "National Library of Medicine" in source.licensing


def test_import_never_overwrites_existing_content(db):
    existing = db.scalar(select(Medicine).where(Medicine.generic_name == "paracetamol"))
    assert existing is not None
    before = (existing.category, existing.review_status, existing.is_demo, existing.source_ids)

    summary = import_records(db, [{"rxcui": "161", "name": "paracetamol"}])
    assert summary["created"] == 0 and summary["skipped"] == 1

    db.refresh(existing)
    assert (existing.category, existing.review_status, existing.is_demo, existing.source_ids) == before
