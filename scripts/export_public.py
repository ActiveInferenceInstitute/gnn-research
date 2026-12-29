"""Inspect or stage locked Python, Julia and Lean exports in a standalone checkout."""

from pathlib import Path
import argparse, hashlib, json, os, shutil, stat, tempfile

HUB = Path(__file__).resolve().parents[1]
LOCKFILES = (Path("methods.lock.json"), Path("round.lock.json"))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inventory(target, *, rxinfer_6_4=False):
    if target.is_symlink() or target.resolve() == HUB or not (target / "domain.json").is_file():
        raise ValueError("supply a domain checkout")
    methods_root = HUB / "protocols/2026-12-26-rxinfer-6.4" if rxinfer_6_4 else HUB
    methods_lock = methods_root / "methods.lock.json"
    methods = json.loads(methods_lock.read_bytes())
    output = {}
    old = json.loads((target / "methods.lock.json").read_bytes())
    for part, src, dest in [
        ("files", HUB / "packages/gnn_research", Path("vendor/gnn_research")),
        ("lean", HUB / "formal", Path("formal")),
    ]:
        if set(old[part]) - set(methods[part]):
            raise ValueError("review removed " + part + " sources before a migration")
        for name, h in methods[part].items():
            source = src
            if rxinfer_6_4 and part == "files" and name.startswith("rx/"):
                source = methods_root
            output[dest / name] = (source / name, h, old[part].get(name))
    output[Path("methods.lock.json")] = (methods_lock, sha(methods_lock), None)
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


def _check_unregistered(studies):
    try:
        try:
            studies.lstat()
        except FileNotFoundError:
            return
        for study in studies.iterdir():
            if not stat.S_ISDIR(study.stat().st_mode):
                continue
            for name in ("protocol.json", "freeze.json"):
                try:
                    (study / name).lstat()
                except FileNotFoundError:
                    continue
                raise ValueError("frozen protocol, introduce a new version")
    except OSError as error:
        raise ValueError(f"cannot inspect study registrations: {error}") from error


def export(target, apply=False, *, rxinfer_6_4=False):
    entries = inventory(target, rxinfer_6_4=rxinfer_6_4)
    # Check the supplied checkout for a symlink before normalizing sibling paths.
    # Keep the individual destinations unresolved so links below it are refused.
    target = target.resolve(strict=True)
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
    _check_unregistered(target / "studies")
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
            return export(target, rxinfer_6_4=rxinfer_6_4)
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
    p.add_argument("--rxinfer-6-4", action="store_true", help="Select the dated RxInfer 6.4.0 draft")
    args = p.parse_args()
    print(
        export(args.consumer, args.apply, rxinfer_6_4=args.rxinfer_6_4),
        "locked files checked",
    )
