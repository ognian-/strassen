"""Minimum support releases in the two-block rational scalar header."""

import argparse
import json
from itertools import product
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from ..fiftynine.pentagon import H, R, S, pairs


def type_at(i, k):
    return min((i - k) % 5, (k - i) % 5)  # 0 sum, 1 difference, 2 nonsingular


def sign_tables():
    left = [pairs(R)[(3 * (i - 1)) % 5] for i in range(5)]
    right = pairs(S)
    expected = [[1, 1, 1, 1], [1, -1, -1, 1], [-1, 1, -1, -1]]
    for i, k in product(range(5), repeat=2):
        assert [H(x, y) for x, y in product(left[i], right[k])] == expected[
            type_at(i, k)
        ]
    return left, right


def census():
    source = Path(__file__).with_suffix(".cpp")
    with TemporaryDirectory() as d:
        path = Path(d) / "pairs"
        run(["g++", "-std=c++17", "-O2", str(source), "-o", str(path)], check=True)
        lines = check_output([path], text=True).splitlines()
    masks, stats = [], []
    for line in lines:
        if line.startswith("stats"):
            stats.append(list(map(int, line.split()[1:])))
        else:
            c = list(map(int, line.split()))
            masks.append((c[5:], c[:5]))
    assert (
        len({tuple(a + b) for a, b in masks}) == len(masks) == sum(r[-1] for r in stats)
    )
    return masks, stats


def retained(released):
    return [(i, j) for i, j in product(range(5), repeat=2) if not released[i] >> j & 1]


def obstruction(Rmask, Cmask):
    """The graph vertices are ratios of two nonzero component values.

    A singleton numerator outside all direct cells may also vanish. In that
    case the column version of a ratio is viewed on the projective line.
    """
    parent = {}

    def component(x):
        if x not in parent:
            parent[x] = x
        while parent[x] != x:
            x = parent[x]
        return x

    requests = []
    for (i, j), (k, l) in product(retained(Rmask), retained(Cmask)):
        modes = (type_at(i, k), type_at(j, l))
        if max(modes) < 2:
            a, b = (0, i, j, *modes), (1, k, l, *modes)
            parent[component(b)] = component(a)
        elif min(modes) < 2:
            requests.append((i, j, k, l, modes))
    # With a common denominator component the Z equation becomes v=G(u).
    edges = {}

    def term(i, j, k, l, modes, choice):
        m = tuple(choice if s == 2 else s for s in modes)
        return component((0, i, j, *m)), component((1, k, l, *m))

    for i, j, k, l, modes in requests:
        x, y = term(i, j, k, l, modes, 1)
        if x != y:
            continue
        u, v = term(i, j, k, l, modes, 0)
        # Both directions give a fixed point of G squared.
        here = (i, j, k, l)
        if (v, u, x) in edges:
            return [edges[v, u, x], here]
        edges[u, v, x] = here
    return None


def contraction(P, Q):
    def disjoint(items):
        assert len(set().union(*items)) == sum(map(len, items))

    disjoint(P)
    disjoint(Q)
    values = [
        sum(u * v * H(x, y) for x, u in p.items() for y, v in q.items())
        for p, q in product(P, Q)
    ]
    assert len(set(values)) == 1 and values[0]
    return values[0]


def double(P):
    return [
        {16 * x + y: u * v for x, u in a.items() for y, v in b.items()}
        for a, b in product(P, P)
    ]


def maps():
    left, right = sign_tables()
    # List in the shifted label i=2i_original+1.
    P = [
        {10: -10, 3: -40},
        {1: 120, 5: 135, 6: -45},
        {7: 45, 2: 15},
        {14: 45, 8: 15},
        {0: -182, 4: -198, 9: -176, 13: -198},
    ]
    Q = [
        {15: -32, 11: -4},
        {14: -120, 12: -180},
        {13: 45, 5: -15},
        {6: 45, 1: -15},
        {10: -120, 3: -180},
    ]

    def keep(U, V):
        return [
            i for i, (p, X) in enumerate(zip(U, V, strict=True)) if set(p) <= set(X)
        ]

    assert keep(P, left) == [0, 2, 3] and keep(Q, right) == list(range(5))
    a = contraction(P, Q)
    b = contraction(double(P), double(Q))
    assert a == 1800 and b == a * a

    # Delete the same label 0 at either end. Allow zero address weights.
    def special(k, other):
        s = -1 if k in (1, 2) else 1
        d = (-1) ** (k + 1 + other)
        return {(left, right)[other][k][int(s != d)]: s}

    small = [[special(k, side) for k in range(1, 5)] for side in range(2)]
    assert contraction(*small) == 1
    # Freeze a nonsingular second cell, at row 0 and column 2.
    # Row weights are the two golden coordinates. Column weights use twice
    # the inverse sign cell to take their ordinary dot product.
    A = [
        dict(
            zip(
                (16 * x + y for x, y in product(r, left[0])), (-1, 2, 2, 1), strict=True
            )
        )
        for r in left
    ]
    B = [
        dict(
            zip(
                (16 * x + y for x, y in product(c, right[2])),
                (2, -4, -1, -3),
                strict=True,
            )
        )
        for c in right
    ]
    assert contraction(A, B) == 10
    return {
        "P": P,
        "Q": Q,
        "common_deletion": small,
        "multipliers": [a, b],
        "rank_two": [A, B],
    }


def result():
    masks, stats = census()
    certificates = []
    for a, b in masks:
        route = obstruction(a, b)
        assert route and len(retained(a)) + len(retained(b)) == 35
        certificates.append([a, b, route])
    return {"maps": maps(), "fifteen": stats, "cycles": certificates}


def publish(payload):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    opt = parser.parse_args()
    opt.out.write_text(json.dumps(payload(), sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    publish(result)
