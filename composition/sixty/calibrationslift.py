"""Remaining exact scalar identities after the unit-product obstruction."""

import argparse
import json
from pathlib import Path

from ..fiftynine.sixlift import eliminate


def run():
    data = json.loads(
        (
            Path(__file__).parents[2]
            / "artifacts"
            / "campaign60"
            / "calibrationscells.json"
        ).read_text()
    )
    rows = []
    for panel in data["panels"]:
        n = panel["n"]
        for d, L in panel["classes"]:
            result = eliminate(n, d, L[0])
            rows.append([n, L[0], len(L), result])
            print(len(rows), str(result)[:180], flush=True)
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
