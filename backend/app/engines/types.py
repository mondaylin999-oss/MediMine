from dataclasses import dataclass, field


@dataclass(frozen=True)
class Observed:
    code: str
    present: bool
    severity: str | None = None
    duration_days: float | None = None
    onset: str | None = None
    progression: str | None = None


@dataclass
class AssessmentFacts:
    symptoms: list[Observed] = field(default_factory=list)
    raw_texts: list[str] = field(default_factory=list)
    age_group: str | None = None

    @property
    def present(self) -> dict[str, Observed]:
        return {s.code: s for s in self.symptoms if s.present}

    @property
    def absent(self) -> set[str]:
        return {s.code for s in self.symptoms if not s.present}
