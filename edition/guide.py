"""Render the shared methods companion offline using Pandoc and XeLaTeX."""

import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="path to Program/Methods.md")
    args = parser.parse_args()
    source = args.source.resolve()
    destination = source.with_suffix(".pdf")
    with TemporaryDirectory(prefix=".methods-", dir=source.parent) as scratch:
        temporary = Path(scratch) / destination.name
        subprocess.run(
            ["pandoc", "--from=markdown+raw_tex", "--pdf-engine=xelatex",
             "--output", str(temporary), source.name],
            cwd=source.parent,
            check=True,
        )
        temporary.replace(destination)
    print(destination)


if __name__ == "__main__":
    main()
