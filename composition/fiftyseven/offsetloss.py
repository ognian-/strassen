"""First displacement shift, with and without a fixed stopping value."""

from collections import defaultdict
from itertools import permutations

from ..fiftysix.fourlost import profile, residue, shift, trail


def partitions(n, k, m=1):
    if k == 1:
        if n >= m:
            yield (n,)
        return
    for a in range(m, n // k + 1):
        for P in partitions(n - a, k - 1, a):
            yield (a, *P)


def remnants(x):
    count = 0
    pairs = []
    for k in range(1, x + 1):
        for A in partitions(x, k):
            for h in range(1, x + 1):
                v = sum(a * (a - h) for a in A)
                c = 1
                while True:
                    y = x + h * c
                    if y * y + k * h * y > k * v:
                        break
                    for B in partitions(y, k):
                        count += 1
                        if sum(b * (b + h) for b in B) != v:
                            continue
                        if any(a - h in B for a in A):
                            continue
                        pairs.append((A, B, h, c))
                    c += 1
    return count, pairs


def positive(n, X, Y):
    obj = residue(X)
    assert obj == residue(Y)
    m = 3 ** len(X)
    end = obj * pow(2**n, -1, m) % m
    runs = [trail(n, Z, end) for Z in [X, Y]]
    assert all(v[-1] == end for v in runs)
    g, u = profile(n, X)
    f, v = profile(n, Y)
    h, r = divmod(sum(g) - sum(f), 2 * n)
    assert h and not r
    shared = [j for j in range(n) if u[j] == v[j]]
    assert shared and all(g[j] - f[j] == h for j in shared)
    return {
        "n": n,
        "sites": [X, Y],
        "end": end,
        "trails": runs,
        "shared": shared,
        "loss": n - len(shared),
        "shift": h,
    }


def orders(arcs):
    N = sum(arcs)
    out = {}
    for w in sorted(set(permutations(arcs))):
        for t in range(N):
            p = tuple(sorted((t + sum(w[:k])) % N for k in range(len(arcs))))
            if p not in out:
                out[p] = residue(p), profile(N, p)[1]
    return out


def compare(A, B):
    L = orders(A)
    R = orders(B)
    n = sum(A)
    assert n == sum(B)
    responses = defaultdict(list)
    for Y, (e, r) in R.items():
        for j, t in enumerate(r):
            responses[j, t].append((Y, e))
    contacts = defaultdict(int)
    for X, (e, g) in L.items():
        for j, t in enumerate(g):
            for Y, f in responses[j, t]:
                contacts[X, Y, e == f] += 1
    classes = []
    for known in (False, True):
        counts = [
            (n - k, X, Y) for (X, Y, same), k in contacts.items() if not known or same
        ]
        best = min(counts, default=None)
        classes.append(
            {
                "pairs": len(counts),
                "minimum": best,
                "optima": sum(q[0] == best[0] for q in counts) if counts else 0,
            }
        )
    return {"arcs": [A, B], "n": n, "counts": [len(L), len(R)], "cases": classes}


def uniform(y):
    out = positive(y + 11, (y, y + 9, y + 10), (y - 1, y + 5, y + 10))
    assert out["end"] == 26 and out["shared"][:y] == list(range(y))
    return out


def run(times, inputs):
    logs = [remnants(i) for i in range(1, 11)]
    assert all(not q for _, q in logs[:-1])
    assert len(logs[-1][1]) == 3
    table = []
    for A, B, h, c in logs[-1][1]:
        assert c == h == 1
        for t in sorted(set(B)):
            table.append(compare(A + (t + 1,), B + (t,)))
    actual = {}
    sizes = []
    for row in table:
        n = row["n"]
        bare, pinned = row["cases"]
        if bare["minimum"][0] == 10:
            sizes.append(n)
        if pinned["minimum"] and pinned["minimum"][0] == 10:
            z = positive(n, *pinned["minimum"][1:])
            assert z["loss"] == 10
            actual[str(n)] = z
    assert sorted(set(sizes)) == list(range(13, 18))
    assert sorted(actual) == ["15", "16", "17"]
    return {
        "controls": [shift(n) for n in range(5, 11)],
        "tasks": logs,
        "lengths": table,
        "witnesses": actual,
        "end26": [uniform(y) for y in (1, 2, 3, 7, 18)],
    }
