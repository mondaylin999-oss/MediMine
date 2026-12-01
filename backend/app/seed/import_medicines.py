"""Bulk-import medicine ingredient names as DRAFT records.

The bundled dataset is a filtered extract of RxNorm ingredient concepts (IN) from the
U.S. National Library of Medicine. It contains names and RxCUIs only — no uses, warnings,
contraindications or dosing. Every imported row is `review_status="draft"` so production
(where ALLOW_UNREVIEWED_CONTENT=false) will not serve it until a reviewer approves it.

Usage (local SQLite):
    python -m app.seed.import_medicines
    python -m app.seed.import_medicines --limit 500 --dry-run

Usage (Supabase / any PostgreSQL):
    alembic upgrade head
    python -m app.seed.import_medicines --database-url "postgresql+psycopg://USER:PASS@HOST:5432/postgres"

Refresh from the live RxNorm API (requires network):
    python -m app.seed.import_medicines --source rxnorm --limit 7000
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.db.session import make_engine
from app.models import MedicalSource, Medicine, MedicineIngredient

DATASET_PATH = Path(__file__).with_name("data") / "rxnorm_ingredients.json"
RXNORM_ENDPOINT = "https://rxnav.nlm.nih.gov/REST/allconcepts.json?tty=IN"
SOURCE_ORG = "National Library of Medicine (RxNorm)"
SOURCE_TITLE = "RxNorm Ingredient Concepts (IN)"
SOURCE_LICENSING = (
    "RxNorm is produced by the U.S. National Library of Medicine. Names and RxCUIs are used for "
    "terminology/normalisation only. Verify current NLM/UMLS terms of service and attribution "
    "requirements before production use. Imported rows are unreviewed draft content."
)

# Ingredient concepts include botanicals, allergens and biological preparations. They are valid
# RxNorm concepts but are not useful as searchable medicine records in this app.
BIO_TERMS = (
    "extract", "oil", "pollen", "venom", "preparation", "wax", "root", "leaf", "flower", "seed",
    "bark", "whole", "twig", "fruit", "wood", "spore", "allergen", "protein", "vaccine",
    "organism", "bacteria", "virus", "fungus", "top", "rhizome", "aerial", "stem", "sprout",
    "gum", "resin", "latex", "juice", "pulp", "peel", "husk", "grain", "bean", "nut", "berry",
)
_NAME_RE = re.compile(r"[A-Za-z][A-Za-z0-9 '\-./]*")

# RxNorm uses USAN names; the app and Myanmar/UK users commonly use INN names. Add the
# international synonym as a separate searchable record pointing at the same RxCUI.
ALIASES = {
    "acetaminophen": ["paracetamol"],
    "albuterol": ["salbutamol"],
    "epinephrine": ["adrenaline"],
    "norepinephrine": ["noradrenaline"],
    "furosemide": ["frusemide"],
    "lidocaine": ["lignocaine"],
    "scopolamine": ["hyoscine"],
    "meperidine": ["pethidine"],
    "rifampin": ["rifampicin"],
    "amoxicillin": ["amoxycillin"],
    "nitroglycerin": ["glyceryl trinitrate"],
    "isoproterenol": ["isoprenaline"],
    "chlorpheniramine": ["chlorphenamine"],
    "levothyroxine": ["thyroxine"],
    "estradiol": ["oestradiol"],
    "estriol": ["oestriol"],
    "estrone": ["oestrone"],
    "phenobarbital": ["phenobarbitone"],
    "sulfadiazine": ["sulphadiazine"],
    "sulfamethoxazole": ["sulphamethoxazole"],
    "sulfasalazine": ["sulphasalazine"],
    # Added for the code catalog (app.seed.medicines_catalog): the INN names used in Myanmar and
    # the UK against the USAN/brand-neutral ingredient names RxNorm carries.
    "penicillin g": ["benzylpenicillin"],
    "penicillin v": ["phenoxymethylpenicillin"],
    "colistin": ["colistimethate"],
    "fusidate": ["fusidic acid"],
    "clavulanate": ["clavulanic acid"],
    "undecylenate": ["undecylenic acid"],
    "anthralin": ["dithranol"],
    "vitamin k": ["phytonadione"],
    "vitamin a": ["retinol"],
    "thiosulfate": ["sodium thiosulfate"],
    "trichlorfon": ["metrifonate"],
    "tafenoquine": ["tafenoquine succinate"],
    "nalidixate": ["nalidixic acid"],
    "ergonovine": ["ergometrine"],
    "glycopyrronium": ["glycopyrrolate"],
    "methotrimeprazine": ["levomepromazine"],
    "podofilox": ["podophyllotoxin"],
    "edetate calcium": ["edetate calcium disodium"],
    "psyllium": ["ispaghula"],
    "succinylcholine": ["suxamethonium"],
    "indomethacin": ["indometacin"],
    "pizotyline": ["pizotifen"],
    "cephalexin": ["cefalexin"],
    "cephalothin": ["cefalotin"],
    "acyclovir": ["aciclovir"],
    "valacyclovir": ["valaciclovir"],
    "nitroprusside": ["sodium nitroprusside"],
    "flupenthixol": ["flupentixol"],
    "chlormethiazole": ["clomethiazole"],
    "valproate": ["valproic acid"],
    "ethinyl estradiol": ["ethinylestradiol"],
    "carbocysteine": ["carbocisteine"],
    "ethamsylate": ["etamsylate"],
    "niacinamide": ["nicotinamide"],
    "alpha tocopherol": ["alpha-tocopherol"],
    "chenodeoxycholate": ["chenodeoxycholic acid"],
    "icosapent ethyl": ["icosapent"],
    "certolizumab pegol": ["certolizumab"],
    "aminocaproate": ["aminocaproic acid"],
    "argipressin": ["vasopressin"],
    "dl-lactic acid": ["lactic acid"],
    "ursodeoxycholate": ["ursodiol"],
    "pancreatin": ["pancrelipase"],
    "mefenamate": ["mefenamic acid"],
    "senna pod": ["sennosides"],
    "picosulfurate": ["sodium picosulfate"],
    "polyethylene glycols": ["macrogol"],
    "floxacillin": ["flucloxacillin"],
    "protamines": ["protamine"],
    "ethacrynate": ["ethacrynic acid"],
}


def _is_drug_like(name: str) -> bool:
    n = name.strip()
    if not n or len(n) > 60:
        return False
    if not _NAME_RE.fullmatch(n) or re.search(r"\d", n):
        return False
    low = n.lower()
    return not any(re.search(rf"\b{term}\b", low) for term in BIO_TERMS)


def filter_records(raw: list[dict]) -> list[dict]:
    """Normalise, filter and de-duplicate RxNorm concepts."""
    seen: set[str] = set()
    out: list[dict] = []
    for item in raw:
        name = str(item.get("name", "")).strip().lower()
        if not name or name in seen or not _is_drug_like(name):
            continue
        seen.add(name)
        out.append({"rxcui": str(item.get("rxcui") or "").strip() or None, "name": name})
    by_name = {r["name"]: r for r in out}
    for base, aliases in ALIASES.items():
        if base not in by_name:
            continue
        for alias in aliases:
            if alias not in by_name and _is_drug_like(alias):
                by_name[alias] = {"rxcui": by_name[base]["rxcui"], "name": alias}
    out = sorted(by_name.values(), key=lambda x: x["name"])
    return out


def load_dataset(path: Path = DATASET_PATH) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    records = data["records"] if isinstance(data, dict) else data
    return filter_records(records)


def fetch_rxnorm(timeout: int = 120) -> list[dict]:
    """Fetch the live RxNorm ingredient list. Requires outbound network access."""
    req = urllib.request.Request(RXNORM_ENDPOINT, headers={"User-Agent": "MediMind/0.1 medicine-import"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - fixed HTTPS URL
        payload = json.loads(resp.read().decode("utf-8"))
    return filter_records(payload["minConceptGroup"]["minConcept"])


def get_or_create_source(db: Session) -> MedicalSource:
    source = db.scalar(select(MedicalSource).where(MedicalSource.organization == SOURCE_ORG,
                                                   MedicalSource.title == SOURCE_TITLE))
    if source is None:
        source = MedicalSource(organization=SOURCE_ORG, title=SOURCE_TITLE, url=RXNORM_ENDPOINT,
                               source_type="api", retrieval_date=date.today(), licensing=SOURCE_LICENSING,
                               review_status="pending_evaluation")
        db.add(source)
        db.flush()
    return source


def import_records(db: Session, records: list[dict], *, batch_size: int = 500) -> dict[str, int]:
    """Idempotently insert medicine records. Existing generic names are never modified."""
    source = get_or_create_source(db)
    created = skipped = invalid = 0
    seen: set[str] = set()

    for start in range(0, len(records), batch_size):
        chunk = records[start:start + batch_size]
        names = []
        for r in chunk:
            name = str(r.get("name", "")).strip().lower()
            if not name or name in seen:
                invalid += 1
                continue
            seen.add(name)
            names.append(name)
        existing = set()
        if names:
            existing = {n.lower() for n in db.scalars(
                select(Medicine.generic_name).where(func.lower(Medicine.generic_name).in_(names)))}
        to_add = []
        for r in chunk:
            name = str(r.get("name", "")).strip().lower()
            if not name or name in existing:
                skipped += 1
                continue
            med = Medicine(
                generic_name=name, brand_names=[], category="RxNorm ingredient", classification="unknown",
                contraindications=[], warnings=[], side_effects=[], rxnorm_cui=r.get("rxcui"),
                source_ids=[str(source.id)], review_status="draft", version=1, is_demo=False,
            )
            med.ingredients = [MedicineIngredient(ingredient_name=name, rxnorm_cui=r.get("rxcui"))]
            to_add.append(med)
        db.add_all(to_add)
        db.commit()
        created += len(to_add)
    return {"created": created, "skipped": skipped, "invalid": invalid, "total": len(records)}


def _session_for(database_url: str | None) -> Session:
    if database_url:
        engine = make_engine(database_url)
        return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)()
    from app.db.session import SessionLocal
    return SessionLocal()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Import medicine ingredient names as draft records.")
    parser.add_argument("--file", default=str(DATASET_PATH), help="Bundled JSON dataset (default: RxNorm extract)")
    parser.add_argument("--source", choices=["file", "rxnorm"], default="file",
                        help="Read the bundled file, or fetch live from RxNorm")
    parser.add_argument("--limit", type=int, default=None, help="Import at most N records")
    parser.add_argument("--batch-size", type=int, default=500)
    parser.add_argument("--dry-run", action="store_true", help="Validate and count without writing")
    parser.add_argument("--database-url", default=None,
                        help="Override DATABASE_URL, e.g. a Supabase PostgreSQL connection string")
    args = parser.parse_args(argv)

    try:
        records = fetch_rxnorm() if args.source == "rxnorm" else load_dataset(Path(args.file))
    except Exception as exc:  # network/file errors should be actionable, not tracebacks
        print(f"Could not load medicine data: {exc}", file=sys.stderr)
        return 2
    if args.limit:
        records = records[:args.limit]
    if not records:
        print("No records to import after filtering.", file=sys.stderr)
        return 2

    if args.dry_run:
        print(f"Dry run: {len(records)} records ready. Example: {records[0]['name']} ({records[0]['rxcui']})")
        return 0

    try:
        with _session_for(args.database_url) as db:
            summary = import_records(db, records, batch_size=args.batch_size)
    except Exception as exc:
        print(f"Import failed: {exc}", file=sys.stderr)
        print("If the schema is missing, run `alembic upgrade head` against the same database first.", file=sys.stderr)
        return 1

    print("Medicine import complete: " + ", ".join(f"{k}={v}" for k, v in summary.items()))
    print("All imported rows are DRAFT and unreviewed. Approve them before production use.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
