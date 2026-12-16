"""Compatibility entry point for the checked, versioned domain exporter."""
if __package__:
    from .export_public import export as checked_export
else:
    from export_public import export as checked_export


def export(target):
    return checked_export(target.absolute(), apply=True)


if __name__ == "__main__":
    from argparse import ArgumentParser
    from pathlib import Path

    parser = ArgumentParser(description=__doc__)
    parser.add_argument("consumer", type=Path)
    print(export(parser.parse_args().consumer), "locked files checked")
