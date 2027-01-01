"""Six late bits in ordered Jones roles, before testing actual losses."""

from functools import reduce
from itertools import combinations
from operator import xor
from random import Random

from ._write import emit
from .fresh import PAIRS, WORDS, face, gates, solve, span
from .fresh_moves import SUPPORTS, literal, row, trade


def centers():
    out = {}
    for i in range(7):
        name = str(i + 1)
        for t in (1, 2, 3):
            u, v = [str(1 + (i + d) % 7) for d in (t, -t)]
            s = "".join(sorted("0" + name + u + v))
            assert s not in out
            out[s] = (i, literal(u, v, s), literal(v, u, s))
    return out


def price():
    # Simultaneous first roles require the same pair matrix modulo the all-pairs row.
    two = {
        (a, b): 1 << PAIRS.index("".join(sorted(a + b)))
        for a, b in combinations("01234567", 2)
    }

    def edge(a, b):
        return two[tuple(sorted(a + b))]

    yes = []
    for choice in range(1, 128):
        base = (1 << 28) - 1
        cols = [base]
        delta = 0
        for i, w, _ in centers().values():
            if choice >> i & 1:
                u, v = w[:2]
                z = edge("0", u) ^ edge("0", v)
                delta ^= z
                cols.append(z ^ edge(str(i + 1), u) ^ edge(str(i + 1), v))
        if solve(cols, delta) is not None:
            yes.append(choice)
    return yes


def check(W):
    rows = [row(w) for w in W]
    assert len(set(W)) == 78 and list(map(face, W)) == SUPPORTS
    assert reduce(xor, rows) == 0
    ker = solve(rows)[1]
    if len(ker) != 8:
        return None
    d = sum(w[0] == "o" for w in W)
    shortest = min(q.bit_count() for q in span(ker)[1:])
    if not (4 <= d <= 54 and shortest >= 14):
        return None
    cols = [sum((q >> j & 1) << i for i, q in enumerate(ker)) for j in range(78)]
    i, j = next((i, j) for i, j in combinations(range(78), 2) if cols[i] == cols[j])
    kept = [w for k, w in enumerate(rows) if k not in (i, j)]
    assert len(kept) - len(solve(kept)[1]) == 69
    return {"shortest": shortest, "distinct": len(set(cols)), "pair": [i, j]}


def run():
    rng = Random(5)
    moved = {s: z for s, z in centers().items() if z[0] < 6}
    group = {s: [] for s in SUPPORTS}
    for w in WORDS:
        s = face(w)
        if s not in moved or w not in moved[s][1:]:
            group[s].append(w)
    for it in range(45):
        bags = {
            s: rng.sample(g, 2 * (SUPPORTS.count(s) - int(s in moved)))
            for s, g in group.items()
        }
        opts = [
            [moved[s][1]] * 2
            if j < 70 and s in moved
            else [bags[s].pop(), bags[s].pop()]
            for j, s in enumerate(SUPPORTS)
        ]
        W = trade(opts, rng)
        if not W:
            continue
        tests = []
        for m in range(64):
            W1 = [
                moved[s][2] if j < 70 and s in moved and m >> moved[s][0] & 1 else w
                for j, (s, w) in enumerate(zip(SUPPORTS, W, strict=True))
            ]
            d = check(W1)
            if not d:
                break
            tests.append(d)
        if len(tests) == 64:
            return {
                "trial": it,
                "centers": moved,
                "base": W,
                "dimensions": sum(w[0] == "o" for w in W),
                "candidates": price(),
                "tests": tests,
                "gates": gates(SUPPORTS),
            }
    raise AssertionError("exhausted")


if __name__ == "__main__":
    emit(run)
