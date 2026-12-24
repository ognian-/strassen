"""Compare runs, verifying timing-dependent decisions before ignoring durations."""

import argparse
import json
from itertools import pairwise
from pathlib import Path

from ..campaign52 import ARCHIVE, PANELS


def stable(panel, path):
    data = json.loads((path / (panel + ".json")).read_text())
    if panel == "exchange":
        from .exchange import forecast

        for trials in data.values():
            for case in trials:
                rows = case[2]
                assert case[3] == [forecast(row) for row in rows]
                case.pop()
                for row in rows:
                    for index in (9, 10, 11, 13, 14, 17, 18):
                        row[index] = None
    elif panel == "rdic":
        for source, *_, row in data["training"] + data["held"]:
            assert len(row.pop("cold")) == int(source in {4387, 4243, 541, 634})
            del row["features"]
    elif panel == "slopes":
        for row in data:
            del row[10:13]
    elif panel == "display":
        assert data[0] > 0
        for _, fee, log in data[1]:
            assert fee > 0 and len(log) == 288
            assert all(x < u and y < v for (x, y), (u, v) in pairwise(log))
        return [(key, len(log)) for key, _, log in data[1]]
    elif panel == "meta":
        del data["seconds"]
        for *_, trials in data["prices"]:
            for _, row, _ in trials:
                del row[4:6]
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    opt = parser.parse_args()
    changes = [p for p in PANELS if stable(p, ARCHIVE) != stable(p, opt.path)]
    if changes:
        raise SystemExit("Differences in " + ", ".join(changes))
    print(len(PANELS), "panels match after excluding timings and their forecasts")


if __name__ == "__main__":
    main()
