"""Disclosure after first seating in the 148 games, using all requests."""

import json
from functools import reduce
from itertools import combinations, product
from operator import and_
from pathlib import Path
from subprocess import check_output
from subprocess import run as compile_cpp
from tempfile import TemporaryDirectory

from ..fiftynine._retirement_union import decode, source


def stocks():
    path = Path(__file__).resolve().parents[2] / "artifacts/campaign59/retirement.json"
    return json.loads(path.read_text())["stocks"]


def fresh():
    # Two shortest active calendars. Extend longer prefixes by monotonicity below.
    games = stocks()
    active = [
        (i, r)
        for i, r in enumerate(games)
        if any(not g["seat_full"] for k in ("hidden", "told") for g in r[k])
    ]
    assert [i for i, _ in active] == list(range(6))
    with TemporaryDirectory() as d:
        path = Path(d) / "new"
        compile_cpp(
            ["g++", "-std=c++20", "-O0", "-x", "c++", "-", "-o", str(path)],
            input=source(),
            text=True,
            check=True,
        )
        args = "".join(" ".join(map(str, row["case"])) + "\n" for i, row in active[:2])
        outputs = iter(check_output([str(path)], input=args, text=True).splitlines())
    for i, r in active[:2]:
        for index, k in enumerate(("hidden", "told"), 2):
            seats = []
            while True:
                label, rows = decode(next(outputs))
                if label < 0:
                    assert label == -index
                    break
                seats.append((label, rows))
            for j, (price, bits) in enumerate(rows):
                old = r[k][j]
                assert price == old["price"] and bits.bit_count() == old["count"]
                table = {s: o[j][1] for s, o in seats if o[j][0] == price}
                assert {s: t.bit_count() for s, t in table.items()} == {
                    s: t for s, t, _ in old["seats"]
                }
                assert len(table) == 3 and set(table) == {0, 8, 64}
                assert table[0] & table[8] & table[64] == bits
                yield [i, index - 2, j], bits, [table[t] for t in (0, 8, 64)]
    assert next(outputs, None) is None


def signatures(bits, tables):
    out = {}
    for v in range(2048):
        mask = (
            7
            if bits >> v & 1
            else sum(1 << j for j, t in enumerate(tables) if not t >> v & 1)
        )
        assert mask
        out.setdefault(mask, []).append(v)
    return out


SEATS = (0, 8, 64)
AXES = range(0, 2048, 8)


def meet(bits):
    return reduce(and_, bits, 7)


def image(table, kernel):
    # Rows of a linear observer, indexed by least coset member.
    return {
        t: meet(table[s ^ t] for s in kernel)
        for t in AXES
        if min(t ^ s for s in kernel) == t
    }


def classify(table):
    for t in range(2048):
        assert table[t] == table[t & ~7]
    assert set(table) <= set(range(2, 8))
    # No readout using only these digits needs more than seat 8 or seat 64,
    # for singletons of the observation or arbitrary disclosed requests.

    def test(D):
        return all(image(table, [t for t in AXES if not t & D]).values())

    minimal = []
    for D in AXES:
        if not any(d & D == d for d in minimal) and test(D):
            minimal.append(D)
    pairs = []
    for b in (2, 4):
        pairs.append(table.index(b))
    projections = []
    allowed = {t for t in AXES if all(table[n] & table[n ^ t] for n in AXES)}
    for D in AXES:
        if any(D & d == d for d in minimal):
            continue
        assert any(t not in allowed and not t & D for t in AXES)
    triangle = [table.index(v) for v in (3, 5, 6)] if 5 in table else []
    # Detector for pairs that fails on a whole affine fiber.
    U = [[t for t in AXES if table[t] == v] for v in (3, 5, 6)]
    for a, b, c in product(*U):
        H = sorted([0, a ^ b, a ^ c, b ^ c])
        if allowed.issuperset(H):
            projections.append([H, [a, b, c, a ^ b ^ c]])
    return {
        "separate": pairs,
        "coordinate_masks": minimal,
        "triangle": triangle,
        "affine_exceptions": projections,
        "allowed": sorted(allowed),
        "compressed": [table[t] for t in AXES],
    }


def solutions(columns, kernel):
    T = [image(t, kernel) for t in columns]
    rows = {t: tuple(z[t] for z in T) for t in T[0]}
    assert all(all(v) for v in rows.values())
    chosen = sorted(
        {
            v: min(t for t, x in rows.items() if x == v)
            for v in set(rows.values())
            if not any(
                w != v and all(a & b == a for a, b in zip(w, v)) for w in rows.values()
            )
        }.values()
    )
    labels = {}
    for t in product((4, 2, 1), repeat=len(T)):
        mask = sum(
            1 << j
            for j, z in enumerate(chosen)
            if all(a & b for a, b in zip(t, rows[z]))
        )
        labels.setdefault(mask, [SEATS[a.bit_length() - 1] for a in t])
    full = (1 << len(chosen)) - 1
    for length in range(1, len(chosen) + 1):
        win = next(
            (
                g
                for g in combinations(sorted(labels), length)
                if reduce(int.__or__, g) == full
            ),
            None,
        )
        if win:
            break
    clique = next(
        g
        for g in combinations(chosen, length)
        if all(
            any(not a & b for a, b in zip(rows[u], rows[v]))
            for u, v in combinations(g, 2)
        )
    )
    return {
        "kernel": kernel,
        "minima": [[t, rows[t]] for t in chosen],
        "clique": list(clique),
        "responses": [labels[x] for x in win],
    }


def run(rows=None):
    games = stocks()
    assert len(games) == 37
    only = 0
    for r in games:
        for group in ("told", "hidden"):
            for g in r[group]:
                assert g["seat_pair"] and not g["blind_pair"]
                if g["seat_full"]:
                    only += 1
    assert only == 124
    assert any(
        g["hidden"][0]["minimal"] == [1888] and g["hidden"][0]["seat_full"]
        for g in games
    )
    # A shorter release calendar is a prefix and permits every shorter
    # attack. Equal base costs and equal numbers of costly sets thus
    # certify equality of each specific seat table.
    for i in range(2, 6):
        w, *care = games[i]["case"]
        assert w.startswith(games[1]["case"][0]) and care == games[1]["case"][1:]
        assert all(games[1][k] == games[i][k] for k in ("hidden", "told"))
    indices = []
    columns = []
    for key, b, T in fresh() if rows is None else rows:
        s = signatures(b, T)
        lookup = {v: k for k, vals in s.items() for v in vals}
        table = [lookup[v] for v in range(2048)]
        if table not in columns:
            columns.append(table)
        indices.append([key, columns.index(table)])
    info = [classify(t) for t in columns]
    # Simultaneous parity surfaces on the eight relevant axes.
    D = set.intersection(*(set(c["allowed"]) for c in info))
    systems = {frozenset([0])}
    sizes = []
    while systems:
        last = systems
        systems = {
            S | {t ^ k for k in S}
            for S in last
            for t in D - S
            if all(t ^ k in D for k in S)
        }
        sizes.append(len(systems))
    kernels = [sorted(s) for s in last]
    # Additional inclusion-minimal coordinate panels of possibly higher rank.
    minimal = []
    for mask in AXES:
        if all(
            any(mask & d == d for d in t["coordinate_masks"]) for t in info
        ) and not any(m & mask == m for m in minimal):
            minimal.append(mask)
            K = [t for t in AXES if not t & mask]
            if K not in kernels:
                kernels.append(K)
    return {
        "timings": ["hidden", "told"],
        "tariffs": ["moves", "names"],
        "universal_seat_games": only,
        "records": indices,
        "tables": info,
        "minimum_coordinate_masks": minimal,
        "direction_counts": sizes,
        "joint": [solutions(columns, K) for K in sorted([[0]] + kernels)],
    }


if __name__ == "__main__":
    from .walkcells import save

    save(run())
