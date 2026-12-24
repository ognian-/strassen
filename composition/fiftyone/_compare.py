"""Compare a fresh Campaign LI run, excluding only the measured durations."""

import argparse
import json
from pathlib import Path

from ..campaign51 import ARCHIVE, PANELS


def stable(panel, path):
    data = json.loads((path / (panel + ".json")).read_text())
    if panel == "exchange":
        for _, rows in data:
            for row in rows:
                for index in (9, 10, 11, 13, 14):
                    row[index] = None
    elif panel == "rdic":
        for _, record in data:
            del record["features"], record["cold"]
    elif panel == "slopes":
        for row in data:
            row[7] = None
    elif panel == "display":
        return [row[0] for row in data[1]]
    elif panel == "meta":
        data[4] = None
        for row in data[-1]:
            row[6] = None
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    opt = parser.parse_args()
    changes = []
    for panel in PANELS:
        if stable(panel, ARCHIVE) != stable(panel, opt.path):
            changes.append(panel)
    if changes:
        raise SystemExit("Differences in " + ", ".join(changes))
    print(len(PANELS), "panels match after excluding timings")


if __name__ == "__main__":
    main()
