"""Guards for the code-resident medicine catalog.

The catalog is hand-written data, so these tests keep it inside the promises its module docstring
makes: nearly a thousand entries, every generic name resolvable to a bundled RxNorm ingredient
concept (or a documented USAN/INN synonym), and no invented clinical fields.
"""
from app.seed import medicines_catalog as mc
from app.seed.import_medicines import load_dataset


def test_catalog_size_is_about_a_thousand():
    assert 900 <= len(mc.CATALOG) <= 1100


def test_generic_names_are_unique_and_lowercase():
    names = [entry[0] for entry in mc.CATALOG]
    assert len(names) == len(set(names))
    assert all(name == name.lower().strip() for name in names)


def test_every_name_resolves_to_rxnorm_or_documented_alias():
    known = {record["name"] for record in load_dataset()}
    unknown = sorted(name for name, _, _, _ in mc.CATALOG if name not in known)
    assert not unknown, f"names not in the bundled RxNorm extract or ALIASES: {unknown}"


def test_entries_carry_a_class_a_use_phrase_and_a_classification():
    for name, category, uses, classification in mc.CATALOG:
        assert name and category and uses
        assert classification in {"otc", "prescription", "varies"}


def test_records_are_draft_safe_and_minimal():
    records = mc.records()
    assert len(records) == len(mc.CATALOG)
    for record in records:
        assert record["generic_name"] == record["ingredients"][0]
        assert record["general_uses_en"].startswith("Commonly used for ")
        # No dosing, no brand names and no invented pharmacology.
        assert record["brand_names"] == []
        assert record["contraindications"] == []
        assert record["side_effects"] == []
        assert record["warnings"] == mc.SHARED_WARNINGS
        assert record["category"] and record["classification"]
    assert len(mc.by_name()) == len(records)
