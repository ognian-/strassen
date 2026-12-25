"""Verify independent LIII runs, including the choices driven by time."""

import argparse
import json
from pathlib import Path

from ..campaign53 import ARCHIVE, PANELS

MEASURED = ("addressesrd", "display", "exchange", "metasearch", "rdic")


def stable(panel, path):
    data = json.loads((path / (panel + ".json")).read_text())
    if panel == "exchange":
        from .exchange import bill

        for case, rounds, L in data:
            assert len(L) == 2 and rounds >= 20
            for r, B in L:
                # The purchases depend on the pilot's timing. Recompute
                # from each pilot before discarding the timing fields.
                assert bill(r) == B
                for i in (1, 2, 3, 4, 12, 13, 20, 21, 22, 23, 28, 29, 30, 31):
                    assert r[i] > 0
                    r[i] = None
                for row in B:
                    del row[6:]
    elif panel in ("rdic", "addressesrd"):
        entries = data if panel == "rdic" else data["tests"]
        for row in entries:
            if "times" in row:
                t = row.pop("times")
                assert len(t) == 3 and min(t) >= 0 and t[2] > 0
                assert row["rule"] == min(row["rows"], key=lambda a: a[1] < 5)[0]
            else:
                assert not row["rows"]
    elif panel == "display":
        assert data.pop("build") > 0
        assert [x for x, y in data["orders"]] == [36, 96, 288]
        for life, jobs in data["orders"]:
            assert len(jobs) * life == 288
            for job in jobs:
                setup, log, sizes = job
                assert setup > 0 and len(log) == len(sizes) == life
                assert all(x > 0 and y > 0 for x, y in log)
                del job[:2]
    elif panel == "metasearch":
        assert len(data["runs"]) == 200
        for row in data["runs"]:
            t = row.pop()
            assert len(t) == 3 and min(t) > 0
    return data


def compare(path, measured=False):
    selected = MEASURED if measured else PANELS
    changes = [p for p in selected if stable(p, ARCHIVE) != stable(p, path)]
    if changes:
        raise ValueError("Differences in " + ", ".join(changes))
    return len(selected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument(
        "--measured", action="store_true", help="only the five archived pairs"
    )
    opt = parser.parse_args()
    print(
        compare(opt.path, opt.measured),
        "panels match after checking timing-based decisions",
    )


if __name__ == "__main__":
    main()
