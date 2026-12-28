"""Price a continuous itinerary, including paid return and intermediate witnesses."""

import json
from functools import lru_cache
from math import gcd
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from sympy import Matrix

from ..fiftyfive import oddmotion as om
from ._signed import setup, walk


def backups(columns):
    """Minimum added reads protecting one fixed basis, allowing re-reading."""
    # Pivots with no backup require repetition. For others, every admissible
    # choice must have gcd one on every coordinate after the pivot is lost.
    d = len(columns)
    vectors = {tuple(abs(v) for v in x) for x in zip(*columns, strict=True) if any(x)}
    # Unit target per coordinate is also a legal repetition. Discard any
    # action dividing no more tightly than another action on all coordinates.
    for i in range(d):
        vectors.add(tuple(int(i == j) for j in range(d)))
    choices = sorted(vectors)

    def dominates(a, b):
        return all(not y or (x and y % x == 0) for x, y in zip(a, b, strict=True))

    choices = [
        v for v in choices if not any(w != v and dominates(w, v) for w in choices)
    ]

    @lru_cache(None)
    def solve(state):
        if all(t == 1 for t in state):
            return ()
        # In a minimum solution at least one move must strictly improve this
        # coordinate. Trying the most constrained first does not price order.
        candidates = min(
            (
                [v for v in choices if gcd(t, v[i]) != t]
                for i, t in enumerate(state)
                if t != 1
            ),
            key=len,
        )
        return min(
            (
                (v, *solve(tuple(gcd(t, u) for t, u in zip(state, v, strict=True))))
                for v in candidates
            ),
            key=len,
        )

    plan = solve((0,) * d)
    assert all(gcd(*(v[i] for v in plan)) == 1 for i in range(d))
    return plan


def read(m, r, parts, closed=False):
    """A fresh order at each part. Zero-based times in the concatenated word."""
    _, _, _, X, _, _ = setup(m)
    costs = [a for a, s in om.geometric(m)]
    cols = [j for j, x in enumerate(costs) if x <= r]
    assert cols
    allrows = []
    moves = []
    cuts = []
    heights = []
    for part in parts:
        word = list(part)
        if closed:
            p = list(list(walk(m, X, word))[-1][-1])
            while p != sorted(p):
                s = next(i for i in range(2 * m - 1) if p[i] > p[i + 1])
                p[s], p[s + 1] = p[s + 1], p[s]
                word.append(s)
        cuts.append(len(moves))
        moves.extend(word)
        step = list(walk(m, X, word))
        if closed:
            assert step[-1][0] == 0
        for cost, row, _, _ in step:
            heights.append(cost)
            assert all(not x or c <= cost <= r for x, c in zip(row, costs, strict=True))
            allrows.append([row[j] for j in cols])
    assert max(heights) <= r
    H = Matrix(allrows)
    pivots = list(H.T.rref()[1])
    assert len(pivots) == len(cols)
    basis = H[pivots, :]
    inverse = basis.inv()
    assert all(x.is_Integer for x in inverse)
    rest = [j for j in range(H.rows) if j not in pivots]
    R = H[rest, :] * inverse
    C = [list(map(int, R[:, j])) for j in range(R.cols)]
    redundancy = backups(C)
    return {
        "moves": moves,
        "parts": cuts,
        "distance": heights,
        "record": pivots,
        "inverse_height": max(abs(int(x)) for x in inverse),
        "erase_gcd": [gcd(*a) for a in C],
        "extra": [
            next(
                k
                for k in range(H.rows)
                if tuple(abs(int(y)) for y in H[k, :] * inverse) == v
            )
            for v in redundancy
        ],
    }


def tree(m, r):
    """A common-start upper bound which shares every identical initial segment."""
    words = [om.arrange(t)[2] for h, t in om.geometric(m) if h <= r]
    edges = {tuple(w[:j]) for w in words for j in range(1, len(w) + 1)}
    return [sum(map(len, words)), len(edges)]


def commands(m, r, opened, closed, cover):
    # All support masks use the actual line. The price lower bound may
    # also use the extra wall transposition, which can only lower cost.
    h, selection = max(1, r - 1), -1
    if m == 7 and r in (8, 9):
        h = r - 2
    if m == 8 and r == 8:
        h, selection = 6, 6
    if m == 8 and r == 9:
        h, selection = 7, 87
    offer = [len(opened["moves"]), len(closed["moves"])]
    if (m, r) == (8, 8):
        offer = [61, 68]
    if (m, r) == (8, 9):
        offer = [48, 56]
    yield (r, 3, 0, 0, 0)
    for k, L in enumerate(offer):
        yield (r, k, h, selection, L - k - 1)
    if r <= 5:
        yield (r, 2, h, selection, len((cover or opened)["moves"]) - 1)


def requests(m):
    return [
        t[1:]
        for t in json.loads(Path(__file__).with_name("_itinerary.json").read_text())
        if t[0] == m
    ]


def play(m):
    result = []
    jobs = []
    for r, u, v, w in requests(m):
        opened = read(m, r, [u])
        closed = read(m, r, [v], True)
        cover = read(m, r, w) if w else None
        jobs.extend(commands(m, r, opened, closed, cover))
        row = {
            "cap": r,
            "open": opened,
            "closed": closed,
            "tree": tree(m, r),
            "layers": [],
            "exclusions": [],
        }
        if r <= 5:
            row["cover"] = cover or opened
        result.append(row)
    return result, jobs


def inquiry(m, exe, jobs):
    rad = [r for r, _ in om.geometric(m)]
    X = setup(m)[3]
    packets = [(m, len(rad), len(X), *rad), *((w, *v) for w, v in X.items()), *jobs]
    data = "".join(" ".join(map(str, p)) + "\n" for p in packets)
    return check_output([exe], input=data, text=True).splitlines()


def execute(m, exe):
    table, jobs = play(m)
    if m == 8:
        jobs = [j for j in jobs if j[0] < 8 or j[1] == 3]
    result = {row["cap"]: row for row in table}
    it = iter(inquiry(m, exe, jobs))
    for r, mode, h, col, price in jobs:
        case, slots, x, d, how, N = next(it).split()
        assert case == "case" and [int(slots), int(x), int(how)] == [m, r, mode]
        row = result[r]
        row["rank"] = int(d)
        row["orbit_count"] = int(N)
        if mode == 3:
            for k in range(min(r, max(t for t, _ in om.geometric(m))) + 1):
                key, q, rank, mask = next(it).split()
                assert key == "active" and int(q) == k
                row["layers"].append([k, int(rank), int(mask)])
        else:
            kind, *fields = next(it).split()
            assert kind == "projection"
            assert next(it) == "excluded", (m, r, mode, price)
            row["exclusions"].append([mode, price, *map(int, fields)])
    assert list(it) == []
    return {"m": m, "runs": table}


def solve(times):
    result = []
    with TemporaryDirectory() as root:
        exe = Path(root) / "check"
        check_call(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-march=native",
                str(Path(__file__).with_name("_itinerary.cpp")),
                "-o",
                str(exe),
            ]
        )
        for m in range(3, 9):
            start = perf_counter()
            result.append(
                execute(m, exe)
                if m != 4
                else {"m": 4, "identity_rank": len(om.sectors(m)), "runs": []}
            )
            times[str(m)] = perf_counter() - start
    return {"frontier": result}


def run(times, inputs):
    return solve(times)
