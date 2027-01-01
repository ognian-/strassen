"""One advice bit, three possible release events per service date."""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from ..sixty.movement_display import MS, models, read

LABELS = [
    "intact",
    "before",
    "prepaid",
    "name0",
    "name1",
    "name2",
    "commit",
    *[""] * 3,
    *[f"date{i}" for i in range(9)],
]
NODE = ["initial", "order", "outage", "expire", "immediate", "label", "route", "stop"]


def panel(raw, source, wire, i):
    old = read(f"movement_display{i}", 60)
    assert source[:3] == old["fit"]
    v = list(map(int, wire.split()))
    actual = [[v[o : o + 2], v[o + 2 : o + 4]] for o in range(11, len(v), 28)]
    assert all(
        (i == 0 and z == 0) or observed != posted * MS
        for i, (fees, pair) in enumerate(actual)
        for z, (posted, observed) in enumerate(zip(fees, pair, strict=True))
    )
    rounded = [
        [i, z]
        for i, (fees, pair) in enumerate(actual)
        for z, (posted, observed) in enumerate(zip(fees, pair, strict=True))
        if observed and posted == (observed + MS // 2) // MS
    ]
    rows = {}
    last = []
    for line in raw.splitlines():
        p, r, *a = line.split()
        name = LABELS[int(r)]
        assert name
        values = list(map(int, a))
        if p == "last":
            last.append([name, *values])
            continue
        if p == "curve":
            reference = old["roots"][name]
            opt, best, *curve = values
            assert len(curve) == 28 and best <= curve[0] and curve == sorted(curve)
            assert reference["fit"] == opt and reference["solvent"][2] == curve[-1]
            rows[name] = {
                "opt": [opt, best],
                "deadline": curve.count(best) - 1,
                "loss": [x - best for x in curve],
                "local": reference["local"],
                "unfiltered": reference["all"],
                "solvent": reference["solvent"],
            }
            continue
        row = rows[name]
        if p == "path":
            d, *commands = values
            assert row["deadline"] == d
            assert len(commands) % 2 == 0 and commands[-1] == -1
            row["conflict"] = [
                [NODE[k], x] for k, x in zip(commands[::2], commands[1::2], strict=True)
            ]
        elif p in ("A", "B"):
            row[p] = values
        else:
            assert p == "fee"
            d, x, y = values
            row.setdefault("price", []).append(
                [d, x - row["opt"][1], y - row["opt"][0]]
            )
    assert len(rows) == 16 and len(last) == 3
    for name in ("commit", "prepaid"):
        q = rows[name]
        d = q["deadline"]
        assert q["A"] and q["B"] and set(q["A"]).isdisjoint(q["B"])
        assert [x[0] for x in q["price"]] == [99, 100, d, d + 1]
        a, b, yes, no = q["price"]
        assert yes[1:] == [0, 0] and no[1] == q["loss"][d + 1] and min(no[1:]) > 0
        assert all(0 <= x <= y for x, y in zip(a[1:], b[1:], strict=True))
    return {"fit": old["fit"], "rounded_ties": rounded, "roots": rows, "last": last}


def collect(output):
    return [
        panel(raw, q, v, i)
        for i, (raw, (q, v)) in enumerate(zip(output, models(), strict=True))
    ]


def save(output, path):
    Path(path).write_text(json.dumps(collect(output), sort_keys=True, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    arg = parser.parse_args()
    with tempfile.TemporaryDirectory() as d:
        exe = Path(d) / "display"
        subprocess.run(
            ["g++", "-std=c++20", "-O2", Path(__file__).with_suffix(".cpp"), "-o", exe],
            check=True,
        )
        save(
            [subprocess.check_output([exe], input=x, text=True) for _, x in models()],
            arg.out,
        )


if __name__ == "__main__":
    main()
