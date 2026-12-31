"""An anonymous chamber moved by controlled right multiplication."""

import argparse
import json
from functools import cache
from itertools import combinations, product
from pathlib import Path

from .renewgalleries import (
    demand,
    gallery,
    mul,
    norm,
    positive,
    probe,
    product_matrix,
    spectral,
    sub,
    vectors,
)

# A measured pilot. The first vector is a row of A, the second a column of B.
BANK = [
    ((1, 1), (1, -1)),
    ((4, 3), (3, -4)),
    ((3, 4), (4, -3)),
    ((0, 1), (1, 0)),
]


def solve(m, t):
    H = gallery(m)
    base = list(product(range(2 * m), (-1, 1)))
    outputs = [
        [demand(m, product_matrix(m, H[j], h), s * t) for j, s in base] for h in H
    ]
    assert all(
        product_matrix(m, H[j], H[k]) == H[(j + (-1) ** j * k) % (2 * m)]
        for k in range(2 * m)
        for j in range(2 * m)
    )
    # Coverage by an unrestricted collection of normalized probes.
    rivals = [(i, j) for i in range(0, len(base), 2) for j in range(1, len(base), 2)]

    def easy(D, i, j):
        return spectral(m, tuple(sub(x, y) for x, y in zip(D[i], D[j], strict=True)))

    valid = [[easy(D, i, j) for i, j in rivals] for D in outputs]
    # The first visit is mandatory. The rest can be arbitrary group elements.
    fixed = min(
        k + 1
        for k in range(3)
        if any(
            all(any(valid[o][r] for o in (0, *S)) for r in range(len(rivals)))
            for S in combinations(range(1, 2 * m), k)
        )
    )
    if fixed == 3:
        # Even positions provide all five powers. Four possible histories
        # remain in one common transcript after any first-chamber observations.
        def place(i, s):
            return base.index((next(j for j in range(0, 10, 2) if j % 5 == i), s))

        W = [place(i, s) for i, s in [(1, 1), (3, -1), (2, 1), (4, -1)]]
        assert all(not easy(outputs[0], i, j) for i, j in combinations(W, 2))
        collision = []
        for D in outputs:
            failed = next((k for k in (0, 2) if not easy(D, W[k], W[k + 1])), None)
            assert failed is not None
            collision.append([W[failed], W[failed + 1]])
    else:
        W = collision = None

    @cache
    def record(k, p):
        u, v = BANK[p]
        return tuple(probe(Y, u, v) for Y in outputs[k]), 400 * norm(u) * norm(v)

    def difference(k, p, i, j):
        paid, width = record(k, p)
        w = sub(paid[i], paid[j])
        return positive(m, sub(mul(m, w, w), (width, 0)))

    def check(visits):
        return all(any(difference(k, p, i, j) for k, p in visits) for i, j in rivals)

    special = (m, t) == (5, 11)
    remaining = []
    if special:
        # The same two broad observations separate every noncritical pair,
        # including all pairs with the same sign.
        for i, j in combinations(range(len(base)), 2):
            a, x = base[i]
            b, y = base[j]
            survives = not any(difference(loc, 0, i, j) for loc in (0, 9))
            assert survives == (x != y and (a - b) % 10 in (2, 8))
            if survives:
                loc, p = next(
                    (k, q)
                    for k, q in product((8, 9, 0), (1, 2))
                    if difference(k, q, i, j)
                )
                remaining.append([i, j, loc, p])
        assert len(remaining) == 20
    plans = (
        [[(j, k) for j in range(3) for k in (1, 2)], [(j, 1) for j in range(5)]]
        if special
        else [[(0, 3)]]
        if fixed == 1
        else [[(0, 0), (1, 0)]]
    )
    assert all(check(V) for V in plans)

    # Every feasible interval response is contained in the response to the
    # right endpoint of an interval having smallest centre among survivors.
    @cache
    def possible(k, p):
        U, _ = record(k, p)
        return tuple(
            sum(
                1 << j
                for j in range(len(U))
                if not positive(m, sub(x, U[j])) and not difference(k, p, i, j)
            )
            for i, x in enumerate(U)
        )

    @cache
    def choose(active, k, current, route, remaining):
        group = [i for i in range(len(base)) if (active >> i) & 1]
        if len({base[i][1] for i in group}) == 1:
            return base[group[0]][1]
        if k == fixed:
            return None
        if not k or route == "forced":
            positions = [k]
        elif route == "walk":
            positions = [(current + d) % (2 * m) for d in (1, -1)]
        elif route == "travel":
            positions = [
                (current + d) % (2 * m) for d in range(-remaining, remaining + 1)
            ]
        else:
            positions = range(2 * m)
        for loc, p in product(positions, range(len(BANK))):
            children = sorted({active & possible(loc, p)[i] for i in group})
            maximal = [
                z for z in children if not any(z != a and z & a == z for a in children)
            ]
            node = []
            for z in maximal:
                distance = (
                    min((loc - current) % (2 * m), (current - loc) % (2 * m))
                    if route == "travel"
                    else 0
                )
                policy = choose(z, k + 1, loc, route, remaining - distance)
                if policy is None:
                    break
                node.append([z, policy])
            else:
                return [loc, p, node]
        return None

    tree = {
        route: choose((1 << len(base)) - 1, 0, 0, route, 0)
        for route in ("forced", "walk", "jump")
    }
    if special:
        assert tree["walk"] is None
        for cost in range(2, 7):
            trial = choose((1 << len(base)) - 1, 0, 0, "travel", cost)
            tree[str(cost)] = trial
            if trial:
                break
        assert tree["2"] is not None
    return {
        "m": m,
        "t": t,
        "visits": fixed,
        "survivors": W,
        "blocked_after": collision,
        "fixed": plans,
        "after_two": remaining,
        "feedback": tree,
    }


def small_height():
    m = 5
    H = gallery(m)
    Y = [demand(m, h, 11) for h in H]
    Z = [demand(m, h, -11) for h in H]
    # Index pair 0,2 is the perturbation difference (x-1)*P E.
    out = []
    for h in range(1, 5):
        S = vectors(h)
        count = 0
        for u, v in product(S, repeat=2):
            D = sub(probe(Y[0], u, v), probe(Z[2], u, v))
            count += positive(m, sub(mul(m, D, D), (400 * norm(u) * norm(v), 0)))
        out.append([h, len(S) ** 2, count])
    return out


def run():
    return {
        "inputs": BANK,
        "panels": [solve(m, t) for m, t in product((5, 6), (11, 31))],
        "height": small_height(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    file = parser.parse_args().out
    file.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
