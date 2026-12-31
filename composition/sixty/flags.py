"""Signs after identifying labels in a finite graded order."""

import argparse
import json
from collections import Counter
from itertools import combinations, permutations, product
from math import comb, factorial, prod
from pathlib import Path

from ..fiftynine._supports import OUT, graft, load


def inv(word):
    return sum(a > b for a, b in combinations(word, 2))


def extension(n, arrows):
    return [
        w
        for w in permutations(range(n))
        if all(w.index(i) < w.index(j) for i, j in arrows)
    ]


def binding(n, arrows):
    orders = extension(n, arrows)
    assert orders
    panels = {}
    for word in orders:
        for i in range(n - 1):
            u, v = word[i : i + 2]
            short = word[:i] + ((min(u, v), max(u, v)),) + word[i + 2 :]
            sign = (-1) ** (inv(word) + i)
            panels.setdefault(short, []).append((u, v, sign))
    blocked = Counter()
    for flag in panels.values():
        if len(flag) == 1:
            a, b, _ = flag[0]
            blocked[a, b] += 1
        else:
            assert len(flag) == 2 and sum(j for _, _, j in flag) == 0
    assert set(blocked) <= set(arrows)
    # Price marking an occurrence for every compulsory merge.
    for size in range(n + 1):
        choice = [
            s
            for s in combinations(range(n), size)
            if all(i in s or j in s for i, j in blocked)
        ]
        if choice:
            break
    return {
        "orders": len(orders),
        "locked": [[i, j, k] for (i, j), k in sorted(blocked.items())],
        "menus": choice,
    }


def clients():
    old = load(OUT / "supports.json")
    assert set(old["edit_removed"]) == {
        graft.STEP,
        "SolubleTowers.algebraicTwistSeparation_holds",
    }
    assert old["edit_added"] == [graft.REDUCED]
    a, b, c = graft.USE, "SolubleTowers.M.tpt", graft.ROOT
    assert a in old["direct"][b] and {a, b} <= set(old["direct"][c])
    tail = [(0, 1), (1, 2), (0, 2)]
    return [binding(5, tail + [(3, 0), (4, 0)]), binding(4, tail + [(3, 0)])]


def multi(n):
    if n == 0:
        yield ()
    for k in range(1, n + 1):
        for v in multi(n - k):
            if not v or k <= v[0]:
                yield (k, *v)


def cost(n, p):
    k = 0
    for j in range(1, n + 1):
        if p == 2:
            k -= 1
        elif j % 2:
            continue
        d = 1
        while j % p == 0:
            j //= p
            d *= p
        k += d
    return k


def blocks(part):
    labels = [i for i, k in enumerate(part) for j in range(k)]
    n = len(labels)
    edges = [(i, i + 1) for i in range(n - 1) if labels[i] == labels[i + 1]]
    test = binding(n, edges)
    assert len(test["menus"][0]) == sum(k // 2 for k in part)
    assert {(i, j) for i, j, _ in test["locked"]} == set(edges)
    fibres = {}
    for w in permutations(range(n)):
        b = tuple(labels[j] for j in w)
        fibres.setdefault(b, Counter())[inv(w)] += 1
    assert len(fibres) == test["orders"]
    p = sum(k // 2 for k in part)
    first = prod(factorial(k // 2) for k in part)
    exponents = {str(q): sum(cost(k, q) for k in part) for q in (2, 3, 5)}
    for b, f in fibres.items():
        terms = [
            sum(c * comb(r, j) * (-1) ** (r - j) for r, c in f.items() if r >= j)
            for j in range(max(f) + 1)
        ]
        assert all(t == 0 for t in terms[:p])
        assert terms[p] == (-1) ** inv(b) * first
        for q, j in exponents.items():
            assert next(i for i, t in enumerate(terms) if t % int(q)) == j
    cross = Counter(inv(b) for b in fibres)
    split = [
        sum(c * comb(r, j) * (-1) ** (r - j) for r, c in cross.items() if r >= j)
        for j in range(max(cross) + 1)
    ]
    rest = n // 2 - p
    assert not any(split[:rest]) and split[rest] * first == factorial(n // 2)
    for q, j in exponents.items():
        assert next(i for i, t in enumerate(split) if t % int(q)) + j == cost(n, int(q))
    return {
        "sizes": part,
        "degree": p,
        "leading": first,
        "local": exponents,
        "interleave": [rest, split[rest]],
        "chains": test["orders"],
        "minimum_marks": p,
        "optimal": len(test["menus"]),
    }


def operators():
    import numpy as np

    from .pencil import table

    e = table()

    def evaluate(w):
        A = np.eye(8, dtype=int)
        for j in w:
            A = A @ e[j]
        return A

    w = (1, 1, 2, 3, 4)
    a = evaluate(w)
    assert np.array_equal(a, -evaluate((2, 3, 4)))
    assert np.array_equal(a.T @ a, np.eye(8, dtype=int))
    out = sum((-1) ** inv(z) * evaluate(z) for z in set(permutations(w)))
    assert np.array_equal(out, 60 * a)
    for p in (2, 3, 5):
        assert not (out % p).any() and (a % p).any()
    return out.tolist()


def run():
    return {
        "signed_interleaving": operators(),
        "clients": clients(),
        "partitions": [blocks(v) for n in range(2, 7) for v in multi(n)],
    }


def geometric(n, step=1):
    return [int(j % step == 0) for j in range((n - 1) * step + 1)]


def mul(p, q):
    out = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if not a:
            continue
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out


def remainder(p, k):
    total = [sum(p[i::k]) for i in range(k)]
    return [v - total[-1] for v in total[:-1]]


def divides(p, k):
    out = p[:]
    for i in range(len(out) - k + 1):
        for j in range(i + 1, i + k):
            out[j] -= out[i]
        if out[i] < 0:
            return False
    return not any(out[len(out) - k + 1 :])


def positive():
    from itertools import combinations_with_replacement
    from math import gcd

    cases = []
    for k in range(2, 7):
        for n in range(2, 4 * k + 4):
            if gcd(k, n) > 1:
                continue
            A, B = geometric(k), geometric(k, n)
            Q, R = geometric(n), geometric(n, k)
            assert mul(A, R) == mul(B, Q) and any(remainder(Q, k))
            assert not divides(B, k) and not divides(Q, k)
            if n <= k:
                continue
            seen = set()
            for a, b, r, s in product(range(1, k), repeat=4):
                if a + b > k or r + s > k:
                    continue
                h = r * n
                W = [0] * ((r + s) * n + 1)
                W[0] = W[-1] = W[h - a] = W[h + b] = 1
                W[h] = -1
                q = mul(A, W)
                y = mul(B, W)
                assert min(q + y) >= 0 and not divides(q, k)
                assert sum(q) == 3 * k and not any(remainder(q, k))
                assert any(remainder(W, k))
                seen.add(tuple(q))
            assert len(seen) == comb(k, 2) ** 2
            cases.append([k, n, len(seen)])
    probes = []
    for k, n, bound in [(2, 3, 7), (2, 5, 8), (3, 4, 8), (3, 5, 8), (4, 5, 8)]:
        B = geometric(k, n)
        for mass in range(1, n + 1):
            hits = []
            for pos in combinations_with_replacement(range(bound), mass - 1):
                q = [0] * bound
                q[0] = 1
                for j in pos:
                    q[j] += 1
                if not divides(q, k) and divides(mul(B, q), k):
                    hits.append(pos)
            if hits:
                break
        assert hits and mass == n
        probes.append([k, n, bound, mass, len(hits)])
    return {"families": cases, "small": probes}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    args.out.write_text(
        json.dumps({**run(), "positive": positive()}, sort_keys=True, indent=2) + "\n"
    )
