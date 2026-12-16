"""Return a local study path from an ID, case, historical slug or current slug."""

from pathlib import Path
import argparse, sys

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base / "packages"))
from gnn_research.registry import resolve, load

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("alias")
p.add_argument("study", nargs="?")
args = p.parse_args()
print(base.parent / resolve(load(base / "registry-v2.json"), args.alias, args.study))
