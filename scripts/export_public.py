"""Inspect or stage locked Python, Julia and Lean exports in a standalone checkout."""

from pathlib import Path
import argparse, hashlib, json, os, shutil, tempfile

HUB = Path(__file__).resolve().parents[1]
LOCKFILES = (Path("methods.lock.json"), Path("round.lock.json"))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inventory(target):
    if target == HUB or target.is_symlink() or not (target / "domain.json").is_file():
        raise ValueError("supply a domain checkout")
    methods = json.loads((HUB / "methods.lock.json").read_bytes())
    output = {}
    old = json.loads((target / "methods.lock.json").read_bytes())
    for part, src, dest in [
        ("files", HUB / "packages/gnn_research", Path("vendor/gnn_research")),
        ("lean", HUB / "formal", Path("formal")),
    ]:
        if set(old[part]) - set(methods[part]):
            raise ValueError("review removed " + part + " sources before a migration")
        for name, h in methods[part].items():
            output[dest / name] = (src / name, h, old[part].get(name))
    output[Path("methods.lock.json")] = (
        HUB / "methods.lock.json",
        sha(HUB / "methods.lock.json"),
        None,
    )
    current = json.loads((HUB / "public-runner.lock.json").read_bytes())
    legacy = json.loads((target / "round.lock.json").read_bytes())
    if set(legacy["files"]) - set(current["files"]):
        raise ValueError("removed runner source")
    for name, h in current["files"].items():
        output[Path(name)] = (
            HUB / "packages" / Path(name).relative_to("public_core"),
            h,
            legacy["files"].get(name),
        )
    output[Path("round.lock.json")] = (
        HUB / "public-runner.lock.json",
        sha(HUB / "public-runner.lock.json"),
        None,
    )
    output[Path("run.sh")] = (
        HUB / "scripts/domain.sh",
        sha(HUB / "scripts/domain.sh"),
        None,
    )
    return output


def export(target, apply=False):
    entries = inventory(target)
    changes = []
    for path, (src, h, prior) in entries.items():
        f = target / path
        if src.is_symlink() or not src.resolve().is_relative_to(HUB) or sha(src) != h:
            raise ValueError("source drift " + str(path))
        if f.resolve() != f or not f.is_relative_to(target) or ".." in path.parts:
            raise ValueError("unsafe destination")
        if f.exists():
            actual = sha(f)
            if actual == h:
                continue
            if actual != prior and path not in LOCKFILES:
                raise ValueError("local edits " + str(path))
        changes.append(path)
    if not changes:
        return len(entries)
    if not apply:
        raise ValueError("export drift " + str(changes[0]))
    if any((target / "studies").glob("*/protocol.json")):
        raise ValueError("frozen protocol, introduce a new version")
    with tempfile.TemporaryDirectory(dir=target) as tmp:
        scratch = Path(tmp)
        done = []
        for rel in changes:
            tmpfile = scratch / "next" / rel
            tmpfile.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(entries[rel][0], tmpfile)
            if rel.name == "run.sh":
                tmpfile.chmod(0o755)
            if sha(tmpfile) != entries[rel][1]:
                raise ValueError("copy failed")
        try:
            for rel in changes:
                f = target / rel
                backup = scratch / "old" / rel
                if f.exists():
                    backup.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, backup)
                f.parent.mkdir(parents=True, exist_ok=True)
                os.replace(scratch / "next" / rel, f)
                done.append(rel)
            return export(target)
        except BaseException:
            for rel in reversed(done):
                backup = scratch / "old" / rel
                if backup.exists():
                    os.replace(backup, target / rel)
                else:
                    (target / rel).unlink()
            raise


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("consumer", type=Path)
    p.add_argument("--apply", action="store_true", help="Only for unregistered studies")
    args = p.parse_args()
    print(export(args.consumer.absolute(), args.apply), "locked files checked")
