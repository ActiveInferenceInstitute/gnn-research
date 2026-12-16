"""Export a reviewed release to an explicitly named local consumer."""

import argparse
from pathlib import Path
import json, shutil, sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "packages"))
from gnn_research.evidence import verify_package, fingerprint


def export(target):
    verify_package(root)
    target = target.resolve()
    if target == root or not (target / "scripts/generative.py").is_file():
        raise ValueError("expected a consumer study")
    old = target / "methods.lock.json"
    new = json.loads((root / old.name).read_bytes())
    previous = json.loads(old.read_bytes()) if old.exists() else {"files": {}, "lean": {}}
    if not set(previous["files"]) <= set(new["files"]):
        raise ValueError("review removed files before migration")
    for kind, source, dest in [
        ("files", root / "packages/gnn_research", target / "vendor/gnn_research"),
        ("lean", root / "formal", target / "formal"),
    ]:
        for name in new[kind]:
            current = dest / name
            if current.exists() and fingerprint(current) not in (
                previous[kind].get(name),
                new[kind][name],
            ):
                raise ValueError("unreviewed local changes in " + name)
    for kind, source, dest in [
        ("files", root / "packages/gnn_research", target / "vendor/gnn_research"),
        ("lean", root / "formal", target / "formal"),
    ]:
        for name in new[kind]:
            (dest / name).parent.mkdir(parents=True, exist_ok=True)
            (dest / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, dest / name)
    shutil.copyfile(root / old.name, old)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("consumer", type=Path)
    export(parser.parse_args().consumer)
