"""Reassemble completed pre-reboot fixed-unit results without running closures."""

import argparse
import json
from ast import literal_eval
from pathlib import Path

from . import stable as st
from .anchors import ARCHIVE


def recover(root):
    records = (root / "sdepth1.log").read_text().splitlines()

    def evaluate(p, t, h):
        def read(tag):
            match = [v for v in records if v.startswith(f"{tag} {p} {t} ")]
            assert len(match) == 1
            return match[0].split(" ", 3)[3].rsplit(" ", 1)[0]

        initial = literal_eval(read("initial"))
        budget = json.loads(read("budget"))
        if t < 0:
            row = read("optimal")
            split = row.index("}") + 1
            profile, check = (
                literal_eval(row[:split]),
                literal_eval(row[split:].strip()),
            )
            return st.brief(initial, h, budget, profile, check)
        raw = json.loads((root / f"primal{p}.json").read_text())
        result = st.finish(raw, initial, h)
        assert result["least_depth"] == budget["minimum"]
        return result

    return st.build(evaluate)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("--write", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("checks require assertions")
    data = json.dumps(recover(args.checkpoint), indent=2, sort_keys=True) + "\n"
    if args.write:
        args.write.write_text(data)
    else:
        assert data == (ARCHIVE / "gln_stable.json").read_text()


if __name__ == "__main__":
    main()
