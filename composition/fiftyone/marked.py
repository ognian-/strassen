"""The observation depends on which intertwiner implements the fourth relation."""

from collections import Counter
from itertools import permutations, product

from ..campaign51_pilot import braid
from ..fortyeight.knots import commutator, inverse, magnus, reduce_word


def actions():
    from sympy.combinatorics import Permutation, PermutationGroup

    w = braid()

    def pairs(x):
        return [(i, j) for i, j in enumerate(w[x]) if i < j]

    out = Counter()
    examples = {}
    for p in permutations(pairs("z")):
        for flip in product((0, 1), repeat=4):
            t = [0] * 8
            for (a, b), z, f in zip(pairs("a"), p, flip):
                t[a], t[b] = z[f], z[1 - f]
            assert all(t[w["a"][j]] == w["z"][t[j]] for j in range(8))
            g = PermutationGroup([Permutation(v) for v in [w["a"], w["u"], w["v"], t]])
            n = g.order()
            out[n] += 1
            examples.setdefault(n, t)
    g = PermutationGroup([Permutation(w[j]) for j in "abuvt"])
    H = [tuple(q.array_form) for q in g.generate_schreier_sims()]
    assert len(H) == 20160
    K = [q for q in H if all(i != j and q[j] == i for i, j in enumerate(q))]

    def price(F):
        return [len({q[:k] for q in F}) for k in range(9)]

    return {
        "sizes": sorted(out.items()),
        "first": examples,
        "images": list(map(price, [H, K])),
        "a": w["a"],
        "z": w["z"],
    }


def quadratic(x, n):
    L = magnus(reduce_word(x), n - 2)
    L = {w: v for w, v in L.items() if w and v and len(w) <= n - 2}
    out = Counter()
    for u, a in L.items():
        for v, b in L.items():
            w = u + v
            if len(w) <= n:
                out[min(w[j:] + w[:j] for j in range(len(w)))] += a * b
    return {w: z for w, z in out.items() if z}


def returns():
    hist = Counter()
    for n in range(2, 9):
        for p in permutations(range(n)):
            i = next((k for k in range(n) if p[k] != k), None)
            if i is None:
                continue
            j = i + 1
            assert int(p.index(i) < j) - 1 - int(p.index(j) < i) == -1
            hist[n] += 1
    # Change common base independently. Then change just one stem.
    log = []
    for move in [False, True]:

        def stem(i, k, move=move):
            u = (10 + int(move and i == 0),)
            return u + commutator((1 + k,), (5 + k,)) + inverse(u)

        a = [stem(i, i) for i in range(2)]
        b = [stem(i, 1 - i) for i in range(2)]
        x = inverse(sum(a, ())) + sum(b, ())
        y = sum((inverse(l) + r for l, r in zip(a, b)), ())
        n = 8 - int(move)
        u, v = (quadratic(z, n) for z in (x, y))
        # A cyclic shift is an explicit conjugation, also test an outside generator.
        assert u == quadratic(x[2:] + x[:2], n) == quadratic((-13,) + x + (13,), n)
        assert v == quadratic(y[1:] + y[:1], n)
        first = min(
            (len(w), w, u.get(w, 0) - v.get(w, 0))
            for w in u.keys() | v.keys()
            if u.get(w) != v.get(w)
        )
        assert first[0] == n
        log.append(first)
    return [hist, log]


def run(times, inputs):
    return {"actions": actions(), "returns": returns()}
