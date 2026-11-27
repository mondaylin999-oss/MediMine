"""Medicine Safety Engine — deterministic checks over structured records.
Generative AI is never used to decide whether an interaction or allergy conflict exists."""
from dataclasses import dataclass, field
from itertools import combinations

ENGINE_VERSION = "medicine-safety-0.1.0"

# Synonym normalization (DRAFT; replace with RxNorm normalization when integrated).
SYNONYMS = {"acetaminophen": "paracetamol", "apap": "paracetamol", "asa": "aspirin", "acetylsalicylic acid": "aspirin"}


def normalize(name: str) -> str:
    n = " ".join(name.lower().strip().split())
    return SYNONYMS.get(n, n)


@dataclass
class MedRecord:
    id: str
    generic_name: str
    ingredients: list[str]
    contraindications: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    review_status: str = "draft"


@dataclass
class InteractionRecord:
    a: str
    b: str
    severity: str
    description_en: str
    review_status: str = "draft"


@dataclass
class MedicineCheckResult:
    interactions: list[dict] = field(default_factory=list)
    allergy_conflicts: list[dict] = field(default_factory=list)
    duplicate_ingredients: list[dict] = field(default_factory=list)
    unknown_medicines: list[str] = field(default_factory=list)
    contraindications: list[dict] = field(default_factory=list)
    uses_unreviewed_data: bool = False
    engine_version: str = ENGINE_VERSION
    notice: str = ("This check only covers interactions recorded in MediMind's reviewed database. "
                   "No result does not mean a combination is safe. Ask a pharmacist or doctor.")


def check(meds: list[MedRecord], interactions: list[InteractionRecord], allergies: list[str],
          unknown: list[str] | None = None) -> MedicineCheckResult:
    res = MedicineCheckResult(unknown_medicines=list(unknown or []))
    index = {}
    for it in interactions:
        index[tuple(sorted((normalize(it.a), normalize(it.b))))] = it
    norm_allergies = {normalize(a) for a in allergies if a.strip()}
    for m in meds:
        if m.review_status != "approved":
            res.uses_unreviewed_data = True
        for ing in m.ingredients:
            if normalize(ing) in norm_allergies:
                res.allergy_conflicts.append({"medicine_id": m.id, "medicine": m.generic_name, "ingredient": normalize(ing)})
        if m.contraindications:
            res.contraindications.append({"medicine_id": m.id, "medicine": m.generic_name, "items": m.contraindications})
    # Duplicate active ingredient across products (e.g. two paracetamol-containing products).
    seen: dict[str, list[str]] = {}
    for m in meds:
        for ing in {normalize(i) for i in m.ingredients}:
            seen.setdefault(ing, []).append(m.generic_name)
    res.duplicate_ingredients = [{"ingredient": k, "medicines": v} for k, v in seen.items() if len(v) > 1]
    for m1, m2 in combinations(meds, 2):
        for i1 in m1.ingredients:
            for i2 in m2.ingredients:
                key = tuple(sorted((normalize(i1), normalize(i2))))
                if key in index:
                    it = index[key]
                    if it.review_status != "approved":
                        res.uses_unreviewed_data = True
                    res.interactions.append({"medicines": [m1.generic_name, m2.generic_name], "ingredients": list(key),
                                             "severity": it.severity, "description": it.description_en,
                                             "review_status": it.review_status})
    order = {"major": 0, "moderate": 1, "minor": 2}
    res.interactions.sort(key=lambda x: order.get(x["severity"], 3))
    return res
