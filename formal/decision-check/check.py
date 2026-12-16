"""Replay an independent decision proof packet using an already installed Mathlib cache."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
UP = ROOT / "upstream"
SPECS = UP / "specs/mathematical-foundations"
LEAN = UP / "lean"
TOOLCHAIN = (LEAN / "lean-toolchain").read_text().strip()
ROSTER = (
    "ants",
    "astronomy",
    "bees",
    "case-law",
    "causal-discovery",
    "music",
    "proof-repair",
    "replication-design",
    "supply-chains",
    "transit",
)
BIND = (
    "model.gnn.md",
    "design.json",
    "operators.py",
    "validation.py",
    "jax_policy.py",
    "intervention.json",
)
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
ENV = dict(
    os.environ,
    LEAN_NUM_THREADS="2",
    GIT_ALLOW_PROTOCOL="file",
    GIT_OPTIONAL_LOCKS="0",
    PYTHONDONTWRITEBYTECODE="1",
)


def require(condition, message):
    if not condition:
        raise ValueError(str(message))


def fingerprint(file):
    require(file.is_file() and not file.is_symlink(), file)
    return hashlib.sha256(file.read_bytes()).hexdigest()


def read(file):
    return json.loads(file.read_bytes())


def run(*cmd, cwd=ROOT, env=ENV):
    result = subprocess.run(
        cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=600
    )
    if result.returncode:
        raise RuntimeError((result.stdout + result.stderr)[-3000:])
    return result.stdout.strip()


def sources(repo, key):
    names = [f"studies/{key}/{f}" for f in BIND] + [f"settings/{key}.json"]
    return {f: fingerprint(repo / f) for f in names}


def declarations(file):
    raw = file.read_text()
    require(
        not re.search(r"\b(?:sorry|admit|axiom|native_decide|sorryAx)\b", raw), file
    )
    names = re.findall(r"^namespace ([\w.]+)$", raw, re.M)
    require(len(names) == 1, file)
    return [f"{names[0]}.{item}" for item in re.findall(r"^theorem (\w+)", raw, re.M)]


def verify_roster(repos, exported=False):
    claims = read(ROOT / "interpretations.json")
    expected = {"gnn-domain-" + d for d in ROSTER}
    require(set(claims) == expected, "domain roster changed")
    rows = {}
    for name in sorted(expected):
        local = ROOT / "domains" / name
        repo = repos / name
        note = read(local / "obligations.json")
        require(
            note["repository"] == name and note["schema"] == "gnn-lean-decision/v1",
            name,
        )
        file = local / "Integrated.lean"
        require(note["module"] == fingerprint(file), name + " module")
        inventory = set(declarations(file))
        require(set(note["studies"]) == {"primary", "second"}, name + " studies")
        for key, study in note["studies"].items():
            require(
                study["sources"] == sources(repo, key), name + " " + key + " sources"
            )
            require(study["claim"] == claims[name][key], name + " claim")
            expected_names = sorted(
                t for t in inventory if t.split(".")[-1].startswith(key + "_")
            )
            require(
                len(expected_names) >= 2 and study["theorems"] == expected_names,
                name + " theorems",
            )
            inventory.difference_update(expected_names)
        require(not inventory, name + " unassigned theorem")
        if exported:
            for src, dst in [
                (file, "Integrated.lean"),
                (local / "obligations.json", "integrated-obligations.json"),
            ]:
                require(
                    fingerprint(repo / "formal" / dst) == fingerprint(src),
                    f"{name}/{dst}",
                )
        rows[name] = fingerprint(local / "obligations.json")
    return rows


def check_hashes():
    inventory = read(ROOT / "sources.json")
    current = {
        p.relative_to(ROOT).as_posix(): fingerprint(p)
        for p in ROOT.rglob("*")
        if p.is_file()
        and p not in (ROOT / "receipt.json", ROOT / "sources.json")
        and "__pycache__" not in p.parts
        and p.name != ".DS_Store"
    }
    require(
        current == inventory, sorted(set(current.items()) ^ set(inventory.items()))[:4]
    )
    return fingerprint(ROOT / "sources.json")


def compile_proofs(packages, tmp):
    require(TOOLCHAIN == "leanprover/lean4:v4.37.0", "wrong Lean toolchain")
    lean = ["elan", "run", TOOLCHAIN, "lean"]
    version = run(*lean, "--version")
    require("version 4.37.0," in version, version)
    revisions = {}
    folders = [tmp]
    for p in read(LEAN / "lake-manifest.json")["packages"]:
        d = packages / p["name"]
        revision = run("git", "-C", d, "rev-parse", "HEAD")
        require(revision == p["rev"], p["name"] + " checkout mismatch")
        revisions[p["name"]] = revision
        folders.append(d / ".lake/build/lib/lean")
    env = ENV | {"LEAN_PATH": os.pathsep.join(map(str, folders))}
    (tmp / "FepSketches").mkdir()
    module_names = []
    ax = {}

    def compile_file(folder, key):
        dest = tmp / f"{key}.olean"
        out = run(
            *lean,
            "-R",
            folder,
            "-DwarningAsError=true",
            "-o",
            dest,
            folder / f"{key}.lean",
            cwd=tmp,
            env=env,
        )
        module_names.append(key.replace("/", "."))
        for name, raw in re.findall(r"'([\w.]+)' depends on axioms: \[([^\]]*)\]", out):
            axioms = sorted(s.strip() for s in raw.split(",") if s.strip())
            require(set(axioms) <= ALLOWED, f"{name} uses {axioms}")
            ax[name] = axioms
        for name in re.findall(r"'([\w.]+)' does not depend on any axioms", out):
            ax[name] = []

    for item in (
        "finite_probability",
        "finite_information",
        "markov_blanket",
        "native_blanket",
        "decision_risk",
    ):
        compile_file(LEAN, "FepSketches/" + item)
    for item in (
        "BinaryObservation",
        "BinaryObservationChecks",
        "JointRiskMargins",
        "JointRiskMarginsChecks",
    ):
        compile_file(SPECS, item)
    require(
        {"FEP.JointRiskMargins.worth_price_iff", "FEP.BinaryObservation.value_eq"}
        <= set(ax),
        "missing upstream axiom checks",
    )
    fep_declarations = dict(ax)
    ax.clear()
    compile_file(ROOT, "DecisionBridge")
    wanted = declarations(ROOT / "DecisionBridge.lean")
    imports = ["import DecisionBridge"]
    for suffix in ROSTER:
        file = ROOT / "domains" / ("gnn-domain-" + suffix) / "Integrated.lean"
        local = "Study" + suffix.title().replace("-", "")
        (tmp / (local + ".lean")).write_bytes(file.read_bytes())
        compile_file(tmp, local)
        imports.append("import " + local)
        wanted += declarations(file)
    require(len(wanted) == len(set(wanted)), "duplicate statement")
    audit = imports + ["", *("#print axioms " + t for t in wanted)]
    (tmp / "DecisionAudit.lean").write_text("\n".join(audit) + "\n")
    compile_file(tmp, "DecisionAudit")
    require(set(wanted) == set(ax), sorted(set(wanted) ^ set(ax)))
    return dict(
        toolchain=TOOLCHAIN,
        packages=revisions,
        modules=module_names,
        upstream=fep_declarations,
        theorems=ax,
    )


def replay(repos, packages, exported=False):
    digest = check_hashes()
    bindings = verify_roster(repos, exported)
    checks = [
        run(sys.executable, "-I", "-B", SPECS / file)
        for file in ("check_binary_observation.py", "check_joint_risk_margins.py")
    ]
    controls = {
        name: json.loads(
            run(sys.executable, "-I", "-B", ROOT / "controls.py", repos / name)
        )
        for name in bindings
    }
    if packages is None:
        proof = read(ROOT / "receipt.json")["proof"]
    else:
        with tempfile.TemporaryDirectory(prefix="decision-proof-") as tmp:
            proof = compile_proofs(packages, Path(tmp))
    validate_audit(proof)
    require(
        check_hashes() == digest and verify_roster(repos, exported) == bindings,
        "inputs changed",
    )
    return dict(
        schema="gnn-decision-audit/v1",
        source_manifest_sha256=digest,
        pin=read(ROOT / "upstream.json")["commit"],
        bindings=bindings,
        controls=controls,
        enumeration=checks,
        proof=proof,
    )


def validate_audit(proof):
    wanted = declarations(ROOT / "DecisionBridge.lean")
    for suffix in ROSTER:
        wanted += declarations(
            ROOT / "domains" / ("gnn-domain-" + suffix) / "Integrated.lean"
        )
    require(sorted(wanted) == sorted(proof["theorems"]), "incomplete domain audit")
    upstream_names = []
    for kind in ("JointRiskMargins", "BinaryObservation"):
        checks = (SPECS / (kind + "Checks.lean")).read_text()
        upstream_names += [
            "FEP." + kind + "." + declaration
            for declaration in re.findall(r"^#print axioms (\w+)$", checks, re.M)
        ]
    require(
        sorted(upstream_names) == sorted(proof["upstream"]), "incomplete upstream audit"
    )
    require(
        all(
            set(names) <= ALLOWED
            for section in ("theorems", "upstream")
            for names in proof[section].values()
        ),
        "unapproved axioms",
    )
    expected = {
        p["name"]: p["rev"] for p in read(LEAN / "lake-manifest.json")["packages"]
    }
    require(
        expected == proof["packages"] and proof["toolchain"] == TOOLCHAIN,
        "dependency drift",
    )
    for place in (UP / "lean", SPECS):
        for file in place.rglob("*.lean"):
            require(
                not re.search(
                    r"\b(?:sorry|admit|axiom|native_decide|sorryAx)\b", file.read_text()
                ),
                file,
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repositories", type=Path, required=True)
    gate = parser.add_mutually_exclusive_group(required=True)
    gate.add_argument(
        "--quick", action="store_true", help="audit stored proof metadata without Lean"
    )
    gate.add_argument(
        "--packages",
        type=Path,
        help="directory containing the nine installed Lake packages",
    )
    parser.add_argument(
        "--exported", action="store_true", help="compare exported formal files"
    )
    args = parser.parse_args()
    fresh = replay(
        args.repositories.resolve(),
        args.packages.resolve() if args.packages else None,
        args.exported,
    )
    require(
        fresh == read(ROOT / "receipt.json"),
        "proof replay disagrees with the stored evidence",
    )
    print(
        "Reconciled" if args.quick else "Compiled",
        len(fresh["proof"]["theorems"]),
        "integrated and",
        len(fresh["proof"]["upstream"]),
        "upstream declarations.",
    )
    total = sum(
        len(tests) for row in fresh["controls"].values() for tests in row.values()
    )
    print(total, "deterministic controls passed in 20 studies.")
    print(*fresh["enumeration"], sep="\n")


if __name__ == "__main__":
    main()
