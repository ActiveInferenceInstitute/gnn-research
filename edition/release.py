"""Assemble or inspect an independently restorable, checksum-bound release."""
import argparse
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ARCHIVE = "AII-GNN-Restart.zip"
DIRECTORIES = ("Studies", "Program", "Backends", "GNN-Toolchain-Changes")
TOP = ("manifest.json", "restart.py", "README.md", "START-HERE.html")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def roster(path):
    data = read(path / "manifest.json")
    rows = {r["id"]: r for r in data["repositories"]}
    expected = {"H", "B"} | {f"{n:02d}" for n in range(1, 11)}
    require(rows.keys() == expected and len(data["repositories"]) == 12, "paper inventory")
    require(len({r["doi"] for r in rows.values()}) == 12, "duplicate DOI")
    return rows


def compare(root, previous):
    current, old = roster(root), roster(previous)
    changes = []
    for k, row in current.items():
        for field in ("repository", "main", "branch", "doi", "receipts"):
            require(row[field] == old[k][field], f"{k} drifted {field}")
        require(row["previous_commit"] == old[k]["commit"], f"wrong parent for {k}")
        changes.append(dict(id=k, previous=old[k]["commit"], current=row["commit"],
                            page_delta=row["pages"]-old[k]["pages"]))
    return changes


def payload(root):
    paths = [root / name for name in TOP]
    for folder in DIRECTORIES:
        base = root / folder
        require(base.is_dir() and not base.is_symlink(), folder)
        for path in base.rglob("*"):
            require(not path.is_symlink(), f"symlink {path}")
            if path.is_file():
                paths.append(path)
    files = {}
    for path in sorted(paths):
        name = path.relative_to(root).as_posix()
        require(path.is_file() and not path.is_symlink(), name)
        require(not {".git", ".lake", ".env", "__pycache__", ".DS_Store"}.intersection(path.parts), name)
        require(path.suffix.lower() not in {".key",".pem",".p12",".pyc",".env"}, name)
        if path.suffix not in {".bundle", ".pdf", ".png"}:
            require(all(t not in path.read_bytes() for t in
                        (b"-----BEGIN " + b"PRIVATE KEY-----", b"/Users/",
                         b"/Volumes/"+b"GitVault/",b"-----BEGIN OPENSSH "+b"PRIVATE KEY-----")),name)
        files[name] = sha(path)
    return files


def check(root, repos):
    roster(root)
    subprocess.run([sys.executable, "-B", root / "Program/check_release.py", repos], check=True)
    subprocess.run([sys.executable, "-B", "-E", "-S", root / "Backends/check.py","--check"],check=True)
    return payload(root)


def verify(root, target):
    expected = (root / "SHA256SUMS").read_text()
    listed = {line[66:]: line[:64] for line in expected.splitlines()}
    require(listed == payload(root) and len(listed)==len(expected.splitlines()),"inventory drift")
    require(sha(target) == Path(str(target)+".sha256").read_text().split()[0],"archive digest")
    with ZipFile(target) as z:
        roster = z.namelist()
        require(len(set(roster)) == len(roster) and set(roster) == set(listed)|{"SHA256SUMS"}, "members")
        require(z.testzip() is None, "CRC")
        for name in roster:
            require(z.read(name) == (root/name).read_bytes(), name)
    return dict(archive=target.name, sha256=sha(target), members=len(roster))


def build(root, repos, dest):
    target = dest/ARCHIVE
    dest.mkdir(exist_ok=True, parents=True)
    files = payload(root)
    raw = "".join(f"{v}  {k}\n" for k,v in sorted(files.items())).encode()
    index = root/"SHA256SUMS"
    if target.exists():
        require(index.read_bytes()==raw, "choose a fresh output directory")
        check(root,repos)
        return verify(root,target)
    require(not Path(str(target)+".sha256").exists(), "orphaned checksum")
    prior=index.read_bytes() if index.exists() else None
    try:
        with tempfile.TemporaryDirectory(dir=dest) as td:
            zip_path=Path(td)/ARCHIVE
            index.write_bytes(raw)
            require(check(root,repos)==files, "input changed during qualification")
            with ZipFile(zip_path,"x",ZIP_DEFLATED) as archive:
                for name in sorted([*files, "SHA256SUMS"]):
                    info=ZipInfo(name,(2026,12,15,0,0,0))
                    info.external_attr=(0o100755 if name.endswith((".sh","/router")) else 0o100644)<<16
                    archive.writestr(info,(root/name).read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=6)
            sidecar=Path(str(zip_path)+".sha256")
            sidecar.write_text(f"{sha(zip_path)}  {ARCHIVE}\n")
            result=verify(root,zip_path)
            os.link(zip_path,target)
            os.link(sidecar,Path(str(target)+".sha256"))
            return result
    except BaseException:
        if prior is None:index.unlink(missing_ok=True)
        else:index.write_bytes(prior)
        raise


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation",choices=("check","compare","build","verify"))
    parser.add_argument("--root",type=Path,default=Path.cwd())
    parser.add_argument("--repos",type=Path)
    parser.add_argument("--previous",type=Path)
    parser.add_argument("--output",type=Path)
    opts=parser.parse_args()
    root=opts.root.resolve()
    repos=opts.repos or root/"Domain-Repositories"
    dest=opts.output or root
    if opts.operation=="compare":
        if not opts.previous:parser.error("provide the previous release with --previous")
        out=compare(root,opts.previous)
    elif opts.operation=="build":out=build(root,repos,dest)
    elif opts.operation=="verify":out=verify(root,dest/ARCHIVE)
    else:out=dict(files=len(check(root,repos)))
    print(json.dumps(out,sort_keys=True))


if __name__=="__main__":main()
