"""Check recovery sensitivity with release ledgers, a local FEP source and a pinned Lean cache."""

import argparse
import os
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sensitivity import analyze, counts, render, require, sha  # noqa: E402

REV = "be32b8e6daf0eeed1972381a26e863d8ae6eb629"
LEAN = "leanprover/lean4:v4.37.0"
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
ENV = dict(
    os.environ,
    GIT_CONFIG_NOSYSTEM="1",
    GIT_CONFIG_GLOBAL=os.devnull,
    GIT_OPTIONAL_LOCKS="0",
    GIT_NO_REPLACE_OBJECTS="1",
    GIT_ALLOW_PROTOCOL="file",
    LEAN_NUM_THREADS="2",
    PYTHONDONTWRITEBYTECODE="1",
)
UPSTREAM = (
    "finite_probability",
    "finite_information",
    "markov_blanket",
    "native_blanket",
    "decision_risk",
)


def load(p):
    return json.loads(p.read_bytes())


def run(*args, env=ENV):
    p = subprocess.run(args, env=env, capture_output=True, text=True, timeout=360)
    require(p.returncode == 0, (p.stdout + "\n" + p.stderr)[-1500:])
    return p.stdout.strip()


def history(repos, records):
    """Read the pre-revision public objects, independently of current manuscript edits."""
    for name, row in records.items():
        cmd = ["git", "-C", repos / name]
        rev = row["commit"]
        require(
            run(*cmd, "rev-parse", rev + "^{tree}") == row["tree"],
            name + " baseline tree",
        )
        run(*cmd, "merge-base", "--is-ancestor", rev, "HEAD")
        paths = row["bindings"]
        query = "".join(rev + ":" + p + "\n" for p in paths).encode()
        raw = subprocess.check_output(
            [*cmd, "cat-file", "--batch"], input=query, env=ENV
        )
        offset = 0
        for path, h in paths.items():
            end = raw.index(b"\n", offset)
            _, kind, size = raw[offset:end].split()
            offset = end + 1
            require(
                kind == b"blob" and sha(raw[offset : offset + int(size)]) == h,
                name + "/" + path,
            )
            offset += int(size) + 1
        require(offset == len(raw), "Git byte length")


def commands():
    names = []
    for stem in ("RecoveryMargins", "StudyMargins"):
        code = (HERE / (stem + ".lean")).read_text()
        require(
            not re.search(
                r"\b(sorry|admit|sorryAx|axiom|native_decide|unsafe)\b", code
            ),
            "placeholder",
        )
        require(re.findall(r"^namespace (\w+)$", code, re.M) == [stem], "namespace")
        names.extend(stem + "." + t for t in re.findall(r"^theorem (\w+)", code, re.M))
    require(len(set(names)) == len(names) == 70, "theorem count")
    return names


def compile_all(up, cache):
    lake = up / "lean"
    specs = up / "specs/mathematical-foundations"
    require((lake / "lean-toolchain").read_text().strip() == LEAN, "toolchain")
    lean = ["elan", "run", LEAN, "lean"]
    require("version 4.37.0," in run(*lean, "--version"), "Lean version")
    with tempfile.TemporaryDirectory() as td:
        build = Path(td).resolve()
        (build / "FepSketches").mkdir()
        paths = [build]
        revs = {}
        for item in load(lake / "lake-manifest.json")["packages"]:
            d = cache / item["name"]
            head = run("git", "-C", d, "rev-parse", "HEAD")
            require(head == item["rev"], "dependency " + item["name"])
            revs[item["name"]] = head
            paths.append(d / ".lake/build/lib/lean")
        env = ENV | {"LEAN_PATH": os.pathsep.join(map(str, paths))}

        def compile_one(root, module):
            return run(
                *lean,
                "-R",
                root,
                "-DwarningAsError=true",
                "-o",
                build / (module + ".olean"),
                root / (module + ".lean"),
                env=env,
            )

        for mod in UPSTREAM:
            compile_one(lake, "FepSketches/" + mod)
        for mod in ("BinaryObservation", "JointRiskMargins"):
            compile_one(specs, mod)
        for mod in ("RecoveryMargins", "StudyMargins"):
            compile_one(HERE, mod)
        names = commands() + ["FEP.JointRiskMargins.value_eq"]
        (build / "Audit.lean").write_text(
            "import StudyMargins\n"
            + "".join("#print axioms " + t + "\n" for t in names)
        )
        log = compile_one(build, "Audit")
        audit = {
            t: sorted(s.strip() for s in a.split(",") if s.strip())
            for t, a in re.findall(r"'([\w.]+)' depends on axioms: \[([^\]]*)\]", log)
        }
        audit.update(
            {
                t: []
                for t in re.findall(r"'([\w.]+)' does not depend on any axioms", log)
            }
        )
        require(
            set(audit) == set(names) and all(set(a) <= ALLOWED for a in audit.values()),
            "axiom audit",
        )
        return dict(toolchain=LEAN, fep=REV, packages=revs, declarations=audit)


def inventory(root):
    packet = root / "gnn-research/formal/decision-check"
    require(load(packet / "upstream.json")["commit"] == REV, "upstream revision")
    sources = {
        f.name: sha(f.read_bytes())
        for f in HERE.iterdir()
        if f.is_file()
        and f.suffix in (".lean", ".py", ".json", ".md")
        and f.name != "receipt.json"
    }
    up = packet / "upstream"
    paths = ["lean/lake-manifest.json", "lean/lean-toolchain"]
    paths.extend(f"lean/FepSketches/{name}.lean" for name in UPSTREAM)
    paths.extend(
        f"specs/mathematical-foundations/{name}.lean"
        for name in ("BinaryObservation", "JointRiskMargins")
    )
    for path in paths:
        sources["upstream/" + path] = sha((up / path).read_bytes())
    return sources


def verify(root, packages):
    data = load(HERE / "baseline.json")
    require(
        set(data) == set(load(HERE / "interpretations.json")) and len(data) == 12,
        "coverage",
    )
    history(root, data)
    out = analyze(root, data)
    require(out == load(HERE / "cells.json"), "ledger or certificate mismatch")
    require(
        render(out) == (HERE / "StudyMargins.lean").read_text(),
        "study theorem mismatch",
    )
    names = commands()
    receipt = load(HERE / "receipt.json")
    require(receipt["files"] == inventory(root), "source inventory")
    proof = receipt["proof"]
    require(proof["toolchain"] == LEAN and proof["fep"] == REV, "proof pin")
    require(
        set(proof["declarations"]) == set(names) | {"FEP.JointRiskMargins.value_eq"}
        and all(set(a) <= ALLOWED for a in proof["declarations"].values()),
        "proof inventory",
    )
    if packages:
        up = root / "gnn-research/formal/decision-check/upstream"
        require(compile_all(up, packages) == proof, "proof compilation mismatch")
    return dict(
        lean_compiled=bool(packages),
        declarations=len(names),
        repositories=len(data),
        study_settings=60,
        pairs=30720,
        regimes=counts(out),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repositories", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--quick", action="store_true")
    mode.add_argument("--packages", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            verify(
                args.repositories.resolve(),
                args.packages.resolve() if args.packages else None,
            ),
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
