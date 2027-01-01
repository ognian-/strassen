"""Integer peak of the full 70-count decoder after an arbitrary second loss."""

import argparse
import json
import subprocess
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from composition.sixty.joint import STATES, dimensions, jones, section
from composition.sixty.upgrade import PANELS, reserve

DATA = Path(__file__).parents[2] / "artifacts/campaign60/upgrade.json"


def rows(name):
    old = json.loads(DATA.read_text())[name]
    words, extra = PANELS[name]
    b = jones([w[1:] for w in words])
    o = dimensions()
    a = b.col_join(o[[0, -1], :])
    for x in extra.split():
        a = a.col_join(o[STATES.index(x[1:]), :] if x[0] == "o" else jones([x]))
    linear, _, _, _ = section(b, o[0, :])
    table = [[int(v) for v in r] for r in a.tolist()]
    return old["rows"], [list(map(int, row)) + [0] * 7 for row in linear], table


def one_input(name, label):
    h, base, a = rows(name)
    masks = reserve(h)["served_masks"]
    assert masks == json.loads(DATA.read_text())[name]["reserve"]["served_masks"]
    text = [str(label)]
    text.extend(" ".join(str(x) for x in row) for row in h + base)
    for m, served in enumerate(masks):
        if served:
            text.append(
                str(m)
                + " "
                + " ".join(str(i) for i in range(72) if served >> i & 1)
                + " -1"
            )
    text.append("-1")
    return text, a, masks


def command(path):
    subprocess.run(
        [
            "g++",
            "-std=c++17",
            "-O3",
            "-o",
            str(path),
            str(Path(__file__).with_suffix(".cpp")),
        ],
        check=True,
    )


def solve(path):
    import numpy as np

    raw = []
    tables = {}
    targets = set()
    names = ("advanced", "first")
    for a, name in enumerate(names):
        text, table, masks = one_input(name, a)
        raw += text
        tables[name] = np.array(table, dtype=np.int64)
        targets.update(
            (name, m, i, h)
            for m, s in enumerate(masks)
            for i in range(72)
            for h in range(2)
            if s >> i & 1
        )
    result = subprocess.run(
        [str(path)],
        check=True,
        input="\n".join(raw) + "\n",
        text=True,
        capture_output=False,
        stdout=subprocess.PIPE,
    )
    panels = {name: defaultdict(dict) for name in names}
    worst = {}
    for line in result.stdout.splitlines():
        a, m, i, h, height, j, t, *r = map(int, line.split())
        name = names[a]
        targets.remove((name, m, i, h))
        assert (
            max(map(abs, r)) == height
            and r[i] == r[j] == 0
            and (j >= 72) == h
            and i != j
        )
        assert height < 2**45 and not any(
            x and not (m >> p & 1) for p, x in enumerate(r[72:])
        )
        assert (np.array(r) @ tables[name]).tolist() == [int(k == t) for k in range(70)]
        panels[name][m].setdefault(i, []).append([height, j, t])
        key = f"{name}-{m}-{h}"
        if key not in worst or height > worst[key][0]:
            worst[key] = [height, i, j, t, r]
    assert not targets
    return {"by_address": panels, "maxima": worst}


def run():
    with TemporaryDirectory(prefix="issued_peak_") as folder:
        path = Path(folder) / "issued_peak"
        command(path)
        return solve(path)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", required=True, type=Path)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
