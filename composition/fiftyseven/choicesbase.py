"""LVII. Ten replayable experiments on decisions before disclosure.

Run an individual module with -m. The default compares to the archive.
Use --write only to regenerate the corresponding standalone JSON file.
"""

import argparse
import json
from pathlib import Path

from ..fiftysix._output import render

ROOT = Path(__file__).resolve().parents[2]


def past(n, name, inputs=None):
    if n == 57 and inputs is not None:
        return json.loads((inputs / f"{name}.json").read_text())
    return json.loads((ROOT / f"artifacts/campaign{n}/{name}.json").read_text())


def normalized(value):
    """Canonical JSON keys, including integer keys of the answer trees."""
    return json.loads(json.dumps(value, sort_keys=True, allow_nan=False))


def archive(name, make):
    ap = argparse.ArgumentParser(description=make.__doc__)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    file = ROOT / f"artifacts/campaign57/choices{name}.json"
    data = make()
    value = render(data)
    if args.write:
        file.write_text(value + "\n")
    else:
        assert file.read_text() == value + "\n"
    print(file.name, len(value))
