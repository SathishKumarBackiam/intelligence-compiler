"""Finite program synthesis for an agent's repeated record-to-tool transformations."""
from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class Program:
    field: int
    strip: bool
    case: str

    def run(self, path):
        value = path.split("/")[self.field]
        if self.strip:
            value = value.strip()
        return {"keep": value, "lower": value.lower(), "upper": value.upper()}[self.case]


SPACE = tuple(Program(*params) for params in product((1, 0), (False, True),
                                                    ("keep", "lower", "upper")))


def valid(path):
    parts = path.split("/")
    return len(parts) == 2 and all(x.strip() for x in parts)


@dataclass(frozen=True)
class Routine:
    contract: str
    programs: tuple[Program, ...]

    def suggest(self, path, contract):
        if contract != self.contract:
            return None, "contract changed"
        if not valid(path):
            return None, "invalid shape"
        outputs = {p.run(path) for p in self.programs}
        if len(outputs) != 1:
            return None, "candidate disagreement"
        return outputs.pop(), "local"


def synthesize(examples, contract):
    rows = list(examples)
    if not rows or not contract or any(not valid(path) for path, _ in rows):
        raise ValueError("Need labeled two-field traces and a contract")
    candidates = tuple(p for p in SPACE if all(p.run(x) == y for x, y in rows))
    if not candidates:
        raise ValueError("No consistent routine. Keep the planner in control.")
    return Routine(contract, candidates)
