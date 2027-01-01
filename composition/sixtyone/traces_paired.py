"""Use the paired divisor and marked transverse intersections of both scroll signs."""

import json
from itertools import combinations, product

from ._write import emit
from .scroll_field import K
from .traces import (
    HERE,
    counts,
    dim,
    echelon,
    finite_block,
    inverse,
    restrictions,
    scrolls,
    specialize,
)
from .traces_mixed import absolute_determinant, marked_columns

LABELS = (0, 2, 4, 6, 8)
SLOTS = [(j, k) for k in (0, 1) for j in LABELS]
V = (31, 31, 34, 31, 34)


def phase_test():
    data = json.loads((HERE / "scroll_normal.json").read_text())
    sections = json.loads((HERE / "scroll_surface.json").read_text())["sections"]
    factors = []
    for family, section in zip(data["families"], sections, strict=True):
        p = section["coefficients"]
        factors.append(K(*family["mark"]) ** 3 / (K(*p["C2"]) * K(*p["theta3"])))
    assert factors[0] == factors[1]
    gram = data["families"][0]["gram"]
    assert gram == data["families"][1]["gram"]
    cross = data["cross"]
    edges = []
    for i, u in combinations(range(len(SLOTS)), 2):
        j, k = SLOTS[i]
        t, r = SLOTS[u]
        if j != t:
            assert k <= r
            row = gram if k == r else cross
            entries = [row[(3 * (j - t) + 11 * a) % 33] for a in range(3)]
            assert sum(entries) == 0
            edges.append((i, u, entries))
    assert len(edges) == 40

    def score(p):
        return sum(entries[(p[i] - p[u]) % 3] for i, u, entries in edges)

    best, phase = max(
        (score((0, *p)), (0, *p)) for p in product(range(3), repeat=len(SLOTS) - 1)
    )
    internal = [(i, u, e) for i, u, e in edges if SLOTS[i][1] == SLOTS[u][1]]
    contacts = [(i, u, e) for i, u, e in edges if SLOTS[i][1] != SLOTS[u][1]]

    def split_score(p):
        a, b = (
            sum(e[(p[i] - p[u]) % 3] for i, u, e in terms)
            for terms in (internal, contacts)
        )
        return a + b, a - b

    control = [(0, ()), (0, ())]
    for p in product(range(3), repeat=len(SLOTS) - 1):
        q = (0, *p)
        same, flipped = split_score(q)
        control[0] = max(control[0], (flipped, q))
        control[1] = max(control[1], (min(same, flipped), q))
    assert control[1][0] == sum(max(e) for _, _, e in internal)
    columns = marked_columns()
    rows = [
        c
        for n, (j, k) in enumerate(SLOTS)
        for u, c in enumerate(columns[k][j])
        if u != phase[n]
    ]
    assert absolute_determinant(rows) == 1
    return {
        "omitted": phase,
        "orientation_controls": [
            {"omitted": p, "scores": split_score(p)}
            for p in [phase, control[0][1], control[1][1]]
        ],
        "mark_root_agreement": True,
        "determinant": absolute_determinant(rows),
        "bonus": best,
        "all_zero": score([0] * len(SLOTS)),
        "edge_caps": sum(max(e) for _, _, e in edges),
        "gains": [e[(phase[i] - phase[u]) % 3] for i, u, e in edges],
    }


def unit_rank(block, linear):
    unit, ms = block
    n = len(unit)
    matrix = [
        {k: sum(linear[t] * ms[t][j][k] for t in range(5)) for k in range(n)}
        for j in range(n)
    ]
    return len(echelon(matrix))


def transverse(orientation):
    two = [scrolls(), scrolls(1, orientation)]
    change = json.loads((HERE / "scroll_basis.json").read_text())["M"]
    b = inverse([[specialize(x) for x in r] for r in change])[
        3 if orientation == 1 else 4
    ]
    results = []
    for i, sign in SLOTS:
        mine = two[sign][0]
        blocks = [
            finite_block(mine + two[k][2 * (j - i) % 11], 9) for j, k in SLOTS if j != i
        ]
        for j in range(5):
            cut = [
                {tuple(sorted((v, k))): 1} for v in [j, (j + 2) % 5] for k in range(5)
            ]
            blocks.append(finite_block(mine + cut, 3))
        ranks = restrictions(blocks)
        assert ranks[-1] == 8 * 9 + 3 * 5
        b_ranks = [unit_rank(block, b) for block in blocks]
        assert b_ranks == [9] * 8 + [3] * 5
        results.append({"ranks": ranks, "unit_ranks": b_ranks})
    return results


def divisor_gain(d):
    kernel = dim(d - 2) + d - 1
    gain = [dim(d) - kernel, dim(d - 1) - kernel]
    assert gain == [5 * d, 2 * d - 1]
    return gain


def run():
    data = phase_test()
    d = 18
    restrictions = 10 * (dim(d) + dim(d - 1))
    mean = restrictions - 300 - 5 * sum(divisor_gain(d)) - 40 * 12
    powers = [(2 * V[i] + V[i - 1]) % 33 for i in range(5)]
    assert powers[1] != 0
    screens = [counts(d, v) for v in [(32,) * 5, V, (30, 33, 31, 34, 34)]]
    assert screens[0]["kept"] <= mean - data["bonus"] < screens[1]["kept"] <= mean
    assert screens[2]["kept"] > mean
    return {
        "slots": SLOTS,
        "calendar": data,
        "transverse": transverse(1),
        "transposed": transverse(-1),
        "ambient_residues": powers,
        "divisor_gain": divisor_gain(d),
        "raw": restrictions,
        "mean": mean,
        "marked": mean - data["bonus"],
        "screen": screens,
        "slack": screens[1]["kept"] - mean + data["bonus"],
    }


if __name__ == "__main__":
    emit(run)
