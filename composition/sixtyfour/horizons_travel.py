"""One more crossing. First enumerate prefix-optimal multisets exactly."""

from collections import Counter
from itertools import combinations, permutations, product

import numpy as np

from ..sixtyone import horizons_polygon as P
from ..sixtythree import horizons_travel as T
from ._write import emit


def route(w):
    p = list(range(6))
    Q = []
    for j in (-1, *w):
        if j >= 0:
            p[j], p[j + 1] = p[j + 1], p[j]
        Q.append(tuple(p[:4]))
    return Q


def norm(Q):
    out = []
    for v in Q:
        a, b = set(range(6)) - set(v)
        for q in (v + (a, b), v + (b, a)):
            ix = [q.index(i) for i in range(6)]
            out.append(tuple(sorted(tuple(ix[j] for j in x) for x in Q)))
    return min(out)


def classes(d):
    # Every shorter walk extends, even if a swap is wasted.
    raw = {}
    for w in product(range(5), repeat=d):
        if 3 in w:
            raw.setdefault(tuple(sorted(set(route(w)))), w)
    keep = {norm(Q): w for Q, w in raw.items()}
    for Q in sorted(keep, key=len, reverse=True):
        if Q in keep:
            for i in range(2, len(Q)):
                for R in combinations(Q, i):
                    keep.pop(norm(R), None)
    return list(keep.values())


def cuts(w):
    return {
        (r, j): sum(1 << i for i in v[: j + 1])
        for r, v in enumerate(route(w))
        for j in range(4)
    }


def feasible(M, target):
    # Masks retain the order of the four physical cut sizes.
    D = sorted(set(M.values()))
    cov = [
        sum(1 << j for j, (a, b) in enumerate(T.PAIRS) if (s >> a ^ s >> b) & 1)
        for s in D
    ]
    by = [sum(1 << j for j, q in enumerate(cov) if q >> i & 1) for i in range(15)]
    ordered = sorted(range(15), key=lambda i: by[i].bit_count())
    ans = []

    def visit(allowed, x, y, z, k, a):
        if not z:
            ans.append(tuple(sorted(a)))
            return
        if k < (3 if x else 2 if y else 1):
            return
        if x.bit_count() + y.bit_count() + z.bit_count() > 9 * k:
            return
        need = x if k == 3 else y if k == 2 else z if k == 1 else 0
        while need:
            bit = need & -need
            allowed &= by[bit.bit_length() - 1]
            need ^= bit
        if not allowed:
            return
        v = x or y or z
        use = next(by[i] & allowed for i in ordered if v >> i & 1)
        while use:
            bit = use & -use
            i = bit.bit_length() - 1
            q = cov[i]
            visit(allowed, x & ~q, (y & ~q) | x, (z & ~q) | y, k - 1, a + [D[i]])
            allowed ^= bit
            use ^= bit

    visit((1 << len(D)) - 1, T.F, T.F, T.F, target, [])
    return sorted(set(ans))


def trial(w, can, home, cap):
    M = cuts(w)
    G = T.laws(w, home)
    moves = {}
    for t, k in G:
        if not k or k >= 16 or k.bit_count() > cap:
            continue
        use = tuple(sorted(M[t, j] for j in range(4) if (k >> j) & 1))
        moves.setdefault(use, (t, k))
    pairs = []
    for p, want in enumerate(permutations(range(6))):
        for i, j in T.PAIRS:
            if want[i] > want[j]:
                continue
            u = list(want)
            u[i], u[j] = u[j], u[i]
            pairs.append((p, tuple(u)))
    ix = {w: j for j, w in enumerate(permutations(range(6)))}
    a, b = np.array([(p, ix[u]) for p, u in pairs]).T
    scores = {}
    for g, v in sorted(G.items(), key=lambda z: z[0][1].bit_count()):
        t, k = g
        if k >= 16 or k.bit_count() > cap:
            continue
        scores[g] = (
            np.zeros(len(a), np.uint8)
            if not k
            else (v[a] != v[b])
            * (
                1
                + np.minimum.reduce(
                    [scores[t, k ^ (1 << j)] for j in range(4) if (k >> j) & 1]
                )
            )
        )
    ct = Counter()

    def test(Q, used):
        if not Q:
            ct["all"] += 1
            if int(np.min(sum(scores[g] for g in used))) < 3:
                return
            ct["trans"] += 1
            if not P.damage(G, used):
                return used
            return
        for g, v in moves.items():
            if Q[0] not in g:
                continue
            rest = list(Q)
            for x in g:
                if x not in rest:
                    break
                rest.remove(x)
            else:
                r = test(rest, used + [v])
                if r:
                    return r

    for Q in can:
        r = test(Q, [])
        if r:
            return [w, r, dict(ct)]
    return [w, None, dict(ct)]


def run():
    old = T.old(63, "horizons_full")
    walks = sorted(classes(6))
    print(len(walks), flush=True)
    C = [(w, q) for w in walks if (q := feasible(cuts(w), 8))]
    sizes = Counter(min(map(len, q)) for _, q in C)
    cost = min(sizes)
    print(sizes, sum(len(q) for _, q in C), flush=True)
    out = {}
    for marked in (False, "blind"):
        A = P.panels(7, marked)
        X = np.array([A[0, i] for i in range(32)])
        ans = {}
        for cap in (2, 3):
            previous = old[str(marked)][str(cap)][:3]
            tests = []
            if previous[0] > cost:
                for w, c in C:
                    q = [u for u in c if len(u) == cost]
                    if not q:
                        continue
                    z = trial(w, q, X, cap)
                    tests.append(z)
                    if z[1]:
                        previous = [cost, *z[:2]]
                        break
            _, w0, r = previous
            G = T.laws(w0, X)
            assert not P.damage(G, list(map(tuple, r)))
            ans[cap] = [previous, tests]
        out[str(marked)] = ans
    return {
        "classes": len(walks),
        "cuts": sorted(sizes.items()),
        "feasible": C,
        "arms": out,
    }


if __name__ == "__main__":
    emit(run)
