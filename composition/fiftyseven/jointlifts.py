"""Common integral slot maps for several fourth-root CM lifts."""

from collections import Counter
from itertools import permutations, product

from ..fiftysix.quarter import basis, move, pairing, probe


def span(gens):
    H = {0}
    for v in gens:
        H |= {u ^ v for u in H}
    return H


def rank(H):
    assert len(H).bit_count() == 1
    return len(H).bit_length() - 1


def pair(mask, neg):
    return sum(
        (((mask >> (2 * i)) ^ (mask >> (2 * j + 1))) & 1) << i
        for i, j in enumerate(neg)
    )


def matching(p, T):
    """Exchange partners until the paired parity map is injective modulo constants."""
    full = (1 << (2 * p)) - 1
    assert {0, full} <= T and rank(T) <= p + 1
    neg = list(range(p))
    increases = []
    while True:
        bad = [x for x in sorted(T - {0, full}) if not pair(x, neg)]
        if not bad:
            return neg, increases
        span_size = len(T) // (1 + len(bad) // 2) // 2
        # A nonconstant element of the kernel is equal on each matched
        # pair. Seek two unequal values separated by a dependency.
        x = bad[0]
        for i, j in product(range(p), repeat=2):
            if (x >> (2 * i) ^ x >> (2 * j)) & 1:
                neg[i], neg[j] = neg[j], neg[i]
                if len({pair(t, neg) for t in T}) > span_size:
                    increases.append([x, i, j])
                    break
                neg[i], neg[j] = neg[j], neg[i]
        else:
            raise AssertionError("matching failed")


def bits(w):
    return sum((x & 1) << i for i, x in enumerate(w))


def angle(w):
    return (sum(w[::2]) - sum(w[1::2])) % 4


def seed(p, lifts):
    original = lifts[0]
    chi = tuple(map(angle, original))
    assert all(c & 1 for c in chi) and 1 <= len(chi) <= p
    assert all(tuple(map(angle, L)) == chi for L in lifts)
    assert all(len(w) == 2 * p for L in lifts for w in L)
    H = span(
        [bits(u) ^ bits(v) for L in lifts for u, v in zip(L, original, strict=True)]
        + [(1 << (2 * p)) - 1]
    )
    T = span([*H, *map(bits, original)])
    neg, increases = matching(p, T)
    code = {pair(t, neg) for t in T}
    K = {pair(t, neg) for t in H}
    r = rank(T) - rank(H)
    assert len(code) == 2**r * len(K) and len(code) * 2 == len(T)
    E = {u for u in code if not u.bit_count() & 1}
    assert K <= E
    terms = []
    for a in range(1 << p):
        if not a.bit_count() & 1 and min(a ^ z for z in E) == a:
            terms.extend(sorted(a ^ z for z in K))
    assert len(terms) == 2 ** (p - r)
    W = {}
    for v in terms:
        for u in range(1 << p):
            i = sum(
                ((u >> j) & 1) << (2 * j) | (((u ^ v) >> j) & 1) << (2 * s + 1)
                for j, s in enumerate(neg)
            )
            assert i not in W
            W[i] = (-1) ** (v.bit_count() // 2 + (u & v).bit_count())
    U = basis(p)[0]
    assert all(U[i] == a for i, a in W.items())
    data = {
        "chi": chi,
        "legs": neg,
        "exchanges": increases,
        "H": sorted(H),
        "T": sorted(T),
        "relative": r,
        "summands": terms,
    }
    return W, data


def verify(p, lifts):
    W, data = seed(p, lifts)
    U, V = basis(p)
    M = 2**p
    k = len(lifts[0])
    R = probe(p, set())
    axes = range(2 * p)
    total = [[Counter(), Counter()] for _ in range(2)]
    for h in product(range(4), repeat=k):
        angle0 = sum(a * b for a, b in zip(h, data["chi"], strict=True)) % 4
        compare = None
        for L in lifts:
            turns = [
                sum(a * b for a, b in zip(h, col, strict=True)) % 4
                for col in zip(*L, strict=True)
            ]
            read = move(R, axes, turns)
            row = [(-1) ** p * pairing(p, read, Y) for Y in (U, V)]
            assert row == [[M, 0], [0, M], [-M, 0], [0, -M]][angle0]
            pair0 = [move(Z, axes, turns) for Z in (W, U)]
            if compare is None:
                compare = pair0
            assert compare == pair0
        for i, Z in enumerate(compare):
            for j, g in enumerate(row):
                if g:
                    for mask, a in Z.items():
                        total[i][j][mask] += a * g
    costs = [M << (2 * k - data["relative"]), M << (2 * k - 1)]
    for v, q in zip(total, costs, strict=True):
        for a, b in zip(v, (U, V), strict=True):
            assert {k: u for k, u in a.items() if u} == {k: q * w for k, w in b.items()}
    return {**data, "lifts": lifts, "prices": costs, "slots": 4**k}


def assignment(p, axes):
    return [tuple(int(k == 2 * x) for k in range(2 * p)) for x in axes]


def exhaustive(p, k):
    odd = [x for x in range(1 << (2 * p)) if x.bit_count() & 1]
    obs = Counter()
    for words in product(odd, repeat=k):
        T = span([(1 << (2 * p)) - 1, *words])
        neg, steps = matching(p, T)
        assert len({pair(t, neg) for t in T}) * 2 == len(T)
        obs[rank(T) - 1, len(steps)] += 1
    return {
        "p": p,
        "k": k,
        "tests": sum(obs.values()),
        "ranks": [[*x, y] for x, y in sorted(obs.items())],
    }


def run(times, inputs):
    logs = {}
    for p in (2, 3, 4):
        lifts = [assignment(p, list(range(k))) for k in range(1, p + 1)]
        for k, r in enumerate(lifts, 1):
            logs[f"independent_{p}_{k}"] = verify(p, [r])
        logs[f"unknown_{p}"] = verify(
            p, [assignment(p, u) for u in permutations(range(p))]
        )
        logs[f"single_leg_{p}"] = verify(p, [assignment(p, [0] * p)])
    a = assignment(3, [0, 1])
    logs["swapped"] = verify(3, [a, assignment(3, [1, 0])])
    logs["new_partner"] = verify(3, [a, assignment(3, [0, 2])])
    logs["diagonal"] = verify(2, [[(1, 0, 0, 0), (2, 1, 1, 1)]])
    logs["signed"] = verify(
        3,
        [
            [(3, 0, 0, 0, 0, 0), (0, 1, 2, 0, 0, 0)],
            [(1, 0, 2, 0, 0, 0), (0, 1, 0, 0, 2, 0)],
        ],
    )
    return {
        "records": logs,
        "matrices": [exhaustive(p, k) for p in (2, 3) for k in range(1, p + 1)],
    }
