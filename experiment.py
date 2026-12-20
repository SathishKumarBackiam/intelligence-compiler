from itertools import product
from compiler import synthesize, valid
from runner import main

TRACES = [("iris/iris", "iris"), (" NOVA /east", "nova")]
PROBES = ["oak/oak", "east/elm", "Grove/west", " oak /cedar", " north /north",
          "maple/west", "Vale/VALE", "east/ivy", "PEAR/PEAR", "reed/reed",
          "/west", "bad/key/shape"]


def planner(path, contract):
    """Known reference for synthetic traces. No hosted model is invoked."""
    pieces = [s.strip() for s in path.split("/")]
    if len(pieces) != 2 or "" in pieces:
        return "ASK"
    if contract == "tenant-first":
        return pieces[0].lower()
    if contract == "tenant-last":
        return pieces[-1].lower()
    return "ASK"


def experiment():
    """Measure work deferred to a reference planner and errors on local execution."""
    rows = []
    for n, contract, path in product((1, 2), ("tenant-first", "tenant-last"), PROBES):
        plan = synthesize(TRACES[:n], "tenant-first")
        truth = planner(path, contract)
        value, reason = plan.suggest(path, contract)
        first = plan.programs[0].run(path) if path.count("/") == 1 else None
        in_scope = valid(path) and contract == plan.contract
        outputs = {"always_plan": None, "first_fit": first,
                   "first_in_scope": first if in_scope else None,
                   "unique_program": value if len(plan.programs) == 1 else None,
                   "guarded": value}
        rows.append({"training_size": n, "consistent": len(plan.programs),
                     "contract": contract, "path": path, "reference": truth,
                     "local_output": outputs, "guard": reason})
    scores = {}
    for key in rows[0]["local_output"]:
        calls = [r for r in rows if r["local_output"][key] is not None]
        scores[key] = {"local": len(calls), "deferred": len(rows)-len(calls),
                       "wrong_local": sum(r["local_output"][key] != r["reference"] for r in calls)}
    return {"summary": scores, "cases": rows}


if __name__ == "__main__":
    main(experiment)
