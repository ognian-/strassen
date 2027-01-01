"""Corrections of old report positions and payments to replace installed seats."""

import argparse
import json
import subprocess
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from composition.sixty.seatcode import MASKS, Board, masks


def model(b, strong):
    rows = (
        [list(masks(v)) for v in b.served]
        if strong
        else [[t for t in MASKS if b.first[t] == i] for i in range(16)]
    )
    seat = [b.allowed(r) for r in rows]
    assert all(v is not None and all(v) for v in seat)
    return seat, [len(a) if not strong else 1 for a in rows]


def cost_table(seat, weights, counts):
    mass = np.zeros(1 << 16, dtype=np.int64)
    for i, w in enumerate(weights):
        n = 1 << i
        mass[n : 2 * n] = mass[:n] + w
    t = np.arange(1 << 16)
    cost = np.zeros_like(t)
    for c, m in enumerate(counts):
        v = []
        for h in (1, 2, 4):
            reject = sum(1 << i for i in range(16) if not (seat[i][c] & h))
            v.append(mass[t & reject])
        cost += m * np.minimum.reduce(v)
    return cost


def detail(seat, weights, index, groups, cap):
    action = []
    delay = []
    send = [None] * 16
    final = [None] * 16
    free = []
    bills = [0] * 148
    for i, s in enumerate(groups):
        who = sorted(masks(s), key=lambda j: (-weights[j], j))
        for j in who:
            send[j] = i
        free.extend((i, t) for t in range(len(who), cap))
        for t, j in enumerate(who[:cap]):
            final[j] = (i, t)
        delay += who[cap:]
        look = []
        for c in range(6):
            best, w = min(
                (sum(weights[j] for j in who if not (seat[j][c] & h)), h)
                for h in (1, 2, 4)
            )
            look.append(w)
            for a, k in enumerate(index):
                if k == c:
                    bills[a] += best
        action.append(look)
    assert len(free) >= len(delay)
    for j in delay:
        final[j] = free.pop()
        assert final[j][0] != send[j]
    assert len(set(final)) == 16
    return {
        "groups": groups,
        "first": action,
        "codes": final,
        "changed": delay,
        "requests_written": sum(weights[j] for j in delay),
        "replacements": sum(bills),
        "paid": {i: n for i, n in enumerate(bills) if n},
    }


def run():
    b = Board()
    counts = [b.index.count(i) for i in range(6)]
    assert len(b.index) == 148
    raw = []
    data = {}
    for name, strong in [("all", True), ("published", False), ("row", False)]:
        seat, weights = model(b, strong)
        if name == "row":
            weights = [1] * 16
        price = cost_table(seat, weights, counts)
        prices = Counter()
        edges = {}
        for i, j in combinations(range(16), 2):
            p = int(price[(1 << i) | (1 << j)])
            prices[p] += 1
            if p:
                edges[i, j] = p
        minimum = min(edges.values())
        pairs = [[i, j] for (i, j), p in edges.items() if p == minimum]
        data[name] = {
            "seat": seat,
            "weights": weights,
            "pair_prices": dict(sorted(prices.items())),
            "first_pairs": pairs,
            "frontier": [],
        }
        raw.append(" ".join(map(str, price)))
    with TemporaryDirectory(prefix="issued_seats_") as folder:
        path = Path(folder) / "seats"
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
        s = subprocess.run(
            [str(path)],
            check=True,
            input="\n".join(raw) + "\n",
            text=True,
            stdout=subprocess.PIPE,
        )
    tables = s.stdout.strip().split("done")
    assert len(tables) == 4
    for answer, table in zip(data.values(), tables[:3], strict=True):
        for line in table.splitlines():
            if not line:
                continue
            k, cap, w, v, *groups = map(int, line.split())
            cert = detail(answer["seat"], answer["weights"], b.index, groups, cap)
            assert (
                len(cert["changed"]) == w
                and cert["replacements"] == v
                and len(groups) == k
            )
            answer["frontier"].append([k, cap, w, v, cert])
    return {"counts": counts, "models": data}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
