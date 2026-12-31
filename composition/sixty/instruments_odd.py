"""Use triangle parity to test a conditional nine-coordinate cover obstruction."""

from __future__ import annotations

import argparse
import json
import subprocess
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path
from tempfile import TemporaryDirectory

from composition.sixty.instruments_return import CLASSES, probes, received, twoway


def proof():
    coeff = {
        (0, 31): 102,
        (0, 1, 30): 3,
        (0, 6, 16): 11,
        (0, 13, 15): 9,
        (6, 16, 21): 1,
        (13, 14, 16): 7,
        (13, 14, 29): 7,
        (13, 15, 16): 1,
    }
    S = [
        tuple(CLASSES.index((v[0], *(v[q] for q in k))) for v in CLASSES)
        for k in permutations(range(1, 5))
    ]
    weights = {}
    for row, w in coeff.items():
        for k in S:
            v = tuple(sorted(k[i] for i in row))
            weights[v] = w
    t = sum(w for row, w in weights.items() if len(row) == 3)
    p = sum(w for row, w in weights.items() if len(row) == 2)
    assert (t, p + 3 * t) == (456, 2592)
    T = probes()
    base = twoway(T)["even"]["questions"]
    out = [received(base, x) for x in CLASSES]
    E = {k: [] for k in combinations(range(9), 2)}
    for i, j in combinations(range(35), 2):
        u = out[i] ^ out[j]
        if u.bit_count() == 2:
            E[tuple(q for q in range(9) if u >> q & 1)].append((i, j))
    assert min(map(len, E.values())) > 0 and sum(map(len, E.values())) == 202
    parts = []
    totals = Counter()
    for m, h in T.items():

        def dist(i, j, m=m):
            return ((m >> i) ^ (m >> j)) & 1

        score = sum(
            w * sum(dist(i, j) for i, j in combinations(row, 2))
            for row, w in weights.items()
        )
        totals[score] += 1
        if h in base:
            assert score == 576
        else:
            assert score <= 504
        if 72 <= 576 - score <= 408:
            parts.append(
                (576 - score, tuple(dist(i, j) for K in E.values() for i, j in K))
            )
    parts.sort()
    body = " ".join(map(str, [len(parts), *map(len, E.values())])) + "\n"
    body += "".join(" ".join(map(str, [cost, *vec])) + "\n" for cost, vec in parts)
    return {
        "charges": sorted(totals.items()),
        "orbit_seeds": [[*k, w] for k, w in coeff.items()],
        "critical_blocks": list(map(len, E.values())),
    }, body


def run():
    data, body = proof()
    with TemporaryDirectory() as work:
        exe = Path(work) / "cover"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++17",
                str(Path(__file__).with_name("instruments_cover.cpp")),
                "-o",
                str(exe),
            ],
            check=True,
        )
        ans = subprocess.run(
            [str(exe)], check=False, text=True, capture_output=True, input=body
        )
        assert ans.returncode == 0, (ans.stdout, ans.stderr)
    data["totals"] = [
        list(map(int, s.split())) for s in ans.stdout.strip().splitlines()
    ]
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.parse_args().out.write_text(
        json.dumps(run(), sort_keys=True, indent=2) + "\n"
    )
