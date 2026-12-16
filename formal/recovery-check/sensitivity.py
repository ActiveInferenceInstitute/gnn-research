"""Reconstruct exact contrasts from the binary64 arm values in the public ledgers."""

import hashlib
from fractions import Fraction as Q
import json
import math

PHASES = ("mechanism", "stress", "restored")
N = 512


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def exact(x):
    require(type(x) in (int, float) and math.isfinite(x), "arm value")
    return Q(x)


def delete(values):
    """Produce a lower certificate and matching top-k witness for a strict lead."""
    size = len(values)
    require(size >= 2, "at least two pairs")
    total = sum(values)
    if total == 0:
        return {"status": "tied", "count": 0}
    sign = 1 if total > 0 else -1
    x = [sign * v for v in values]
    total = abs(total)
    order = sorted(range(size), key=lambda i: -x[i])
    k = 0
    removed = 0
    while removed < total:
        removed += x[order[k]]
        k += 1
    z = x[order[k - 1]]
    excess = sum(max(0, v - z) for v in x)
    require(
        z > 0 and (k - 1) * z + excess < total <= removed == k * z + excess,
        "deletion bounds",
    )
    removed_set = set(order[:k])
    remaining = sum(v for i, v in enumerate(x) if i not in removed_set)
    require(
        remaining <= 0 < remaining + z and len(removed_set) == k, "deletion witness"
    )
    return dict(
        status="uniform" if k == size else "erasable",
        count=None if k == size else k,
        survives=k - 1,
        threshold=str(z),
        excess=str(excess),
        total=str(total),
        removed=str(removed),
        witness_sha256=sha(json.dumps(order[:k], separators=(",", ":")).encode()),
    )


def classify(g, r):
    if g * r > 0:
        return "crossover" if g < 0 else "erosion"
    if g:
        return "proposal" if g > 0 else "baseline"
    if r:
        return "recovery-only"
    return "tie"


def cell(rows, direction):
    require(len(rows) == N and direction in ("min", "max"), "direction or sample")
    gains = []
    costs = []
    for row in rows:
        a, b = map(exact, row["scores"])
        u, v = map(exact, row["recoveries"])
        g = (b - a) if direction == "max" else (a - b)
        r = v - u
        require(float(g) == row["gain"] and float(r) == row["recovery"], "row contrast")
        gains.append(g)
        costs.append(r)
    g = sum(gains) / N
    r = sum(costs) / N
    return dict(
        gain=str(g),
        recovery=str(r),
        regime=classify(g, r),
        break_even=str(g / r) if g * r > 0 else None,
        deletion=delete(gains),
        recovery_deletion=delete(costs),
    )


def analyze(root, baseline):
    output = {}
    labels = set()
    for name, record in sorted(baseline.items()):
        repo = root / name
        if not name.startswith("gnn-domain-"):
            continue
        studies = {}
        for key in ("primary", "second"):
            ledger_path = f"evidence/public-{key}.json"
            plan_path = f"studies/{key}/protocol.json"
            for path in (ledger_path, plan_path):
                p = repo / path
                require(
                    p.is_file()
                    and p.resolve() == p
                    and sha(p.read_bytes()) == record["bindings"][path],
                    name + "/" + path,
                )
            spec = json.loads((repo / plan_path).read_bytes())
            data = json.loads((repo / ledger_path).read_bytes())
            require(
                data["protocol"] == record["bindings"][plan_path]
                and spec["n"] == N
                and data["study"] == spec["study"] == record["id"] + "." + key
                and set(data["phases"]) == set(PHASES),
                "registration",
            )
            roster = [row["seed"] for row in data["phases"]["mechanism"]["rows"]]
            require(
                len(set(roster)) == N and labels.isdisjoint(roster), "distinct labels"
            )
            labels.update(roster)
            phases = {}
            for phase in PHASES:
                payload = data["phases"][phase]
                require(roster == [row["seed"] for row in payload["rows"]], "pairing")
                result = cell(payload["rows"], spec["direction"])
                for metric in ("gain", "recovery"):
                    require(
                        math.isclose(
                            float(Q(result[metric])),
                            payload["summary"][metric][0],
                            abs_tol=1e-13,
                            rel_tol=1e-13,
                        ),
                        "mean",
                    )
                slug = name.removeprefix("gnn-domain-").replace("-", "_")
                phases[phase] = dict(
                    result, theorem=f"StudyMargins.{slug}_{key}_{phase}"
                )
            studies[key] = dict(
                study=spec["study"],
                question=spec["question"],
                unit=spec["unit"],
                recovery=spec["recovery"],
                phases=phases,
            )
        output[name] = studies
    require(len(output) == 10 and len(labels) == 10240, "incomplete roster")
    return output


def lean_number(s):
    x = Q(s)
    return (
        f"({x.numerator} / {x.denominator} : ℝ)"
        if x.denominator != 1
        else f"({x.numerator} : ℝ)"
    )


def lean_case(c):
    name = c["theorem"].split(".")[1]
    g = lean_number(c["gain"])
    r = lean_number(c["recovery"])
    k = c["regime"]
    if k == "proposal":
        prop = f"∀ t : ℝ, 0 ≤ t → 0 < {g} - t*{r}"
        proof = "rw [all_prices]; norm_num"
    elif k == "baseline":
        prop = f"∀ t : ℝ, 0 ≤ t → 0 < -{g} - t*(-{r})"
        proof = "rw [all_prices]; norm_num"
    elif k == "crossover":
        prop = f"∀ t : ℝ, 0 < {g} - t*{r} ↔ {lean_number(c['break_even'])} < t"
        proof = f"intro t; rw [(tradeoff {g} {r} t (by norm_num)).1]; norm_num"
    elif k == "tie":
        prop = f"∀ t : ℝ, {g} - t*{r} = 0"
        proof = "intro t; ring"
    elif k == "recovery-only" and Q(c["recovery"]) < 0:
        prop = f"∀ t : ℝ, 0 < {g} - t*{r} ↔ 0 < t"
        proof = f"intro t; rw [(tradeoff {g} {r} t (by norm_num)).1]; norm_num"
    else:
        raise ValueError("unsupported release regime")
    d = c["deletion"]
    if d["status"] == "tied":
        return f"theorem {name} : {prop} := by\n  {proof}\n"
    z, ex, total, w = [
        lean_number(d[f]) for f in ("threshold", "excess", "total", "removed")
    ]
    return (
        f"theorem {name} :\n    ({prop}) ∧\n"
        f"    (0 ≤ {z} ∧ {d['survives']} * {z} + {ex} < {total} ∧ {total} ≤ {w}) := by\n"
        f"  constructor\n  · {proof}\n  · norm_num\n"
    )


def render(data):
    header = "import RecoveryMargins\n\nnamespace StudyMargins\nopen RecoveryMargins\n"
    cases = [
        lean_case(c)
        for studies in data.values()
        for s in studies.values()
        for c in s["phases"].values()
    ]
    return header + "\n" + "\n".join(cases) + "\nend StudyMargins\n"


def counts(data):
    from collections import Counter

    return dict(
        Counter(
            c["regime"]
            for studies in data.values()
            for s in studies.values()
            for c in s["phases"].values()
        )
    )
