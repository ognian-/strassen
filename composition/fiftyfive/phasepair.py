"""Cyclic return jets at slope two with full complex velocity power."""

from collections import Counter
from itertools import product

DIGIT = dict(zip("END", (1, -1, 0)))
STEP = dict(zip("END", (1, 1j, -1 - 1j)))


def starts(w):
    return [w[i:] + w[:i] for i in range(len(w))]


def jets(w):
    a = sum(DIGIT[c] << j for j, c in enumerate(w))
    M = (1 << len(w)) - 1
    seq = []
    for c in w:
        seq.append(a)
        a = (a + M * DIGIT[c]) // 2
    assert a == seq[0]
    return tuple(seq)


def power(w):
    a = [STEP[c] for c in w]
    return tuple(sum(z.conjugate() * b for z, b in zip(a, r)) for r in starts(a))


def census(n):
    stats = [Counter(), Counter()]
    seen = [{}, {}]
    sample = [None, None]
    for v in product("END", repeat=n):
        w = "".join(v)
        if w != min(starts(w)):
            continue
        key = tuple(sorted(jets(w)))
        for i in range(1 + int(w.count("E") == w.count("N") == w.count("D"))):
            if key in seen[i]:
                prior = seen[i][key]
                for z in prior:
                    if power(z) == power(w):
                        stats[i]["joint_pairs"] += 1
                        if sample[i] is None:
                            sample[i] = [z, w]
                stats[i]["reading_pairs"] += len(prior)
            seen[i].setdefault(key, []).append(w)
            stats[i]["necklaces"] += 1
    return [
        {"n": n, "balanced": bool(i), "classes": len(t), "first": s, **dict(h)}
        for i, (t, s, h) in enumerate(zip(seen, sample, stats))
        if t
    ]


def pair(r):
    L = "E" * (1 + r) + "ND" * r
    R = "D" * (1 + r) + "NE" * r

    def spell(a, b):
        return L + a + R + b

    u, v = "EN", "ND"
    return spell(u, u) + spell(v, v), spell(u, v) + spell(v, u)


def windows(w, k):
    return Counter(t[:k] for t in starts(w))


def check(r):
    x, y = pair(r)
    p = len(x)
    assert len(set(starts(x) + starts(y))) == 2 * p
    assert power(x) == power(y)
    q = p // 4
    a, b = (tuple(zip(w, jets(w))) for w in (x, y))
    assert windows(a, q - 1) == windows(b, q - 1)
    assert windows(a, q) != windows(b, q)
    assert windows(jets(x), q) == windows(jets(y), q)
    assert windows(jets(x), q + 1) != windows(jets(y), q + 1)
    return {
        "r": r,
        "length": p,
        "first_split_joint": q,
        "first_split_jet": q + 1,
        **({"words": [x, y], "jets": [jets(x), jets(y)]} if r <= 1 else {}),
    }


def run(times, inputs):
    result = [row for i in range(1, 13) for row in census(i)]
    hits = [r for r in result if r["first"]]
    assert [min(r["n"] for r in hits if r["balanced"] == b) for b in (False, True)] == [
        10,
        12,
    ]
    return {"necklaces": result, "family": [check(r) for r in range(20)]}
