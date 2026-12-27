"""Memory for a post-edit choice of coordinate on the two physical receipt graphs."""

from pysat.solvers import Cadical195, Glucose4

from ..fiftyfour._receivers import PAIRS
from ..fiftythree.receipts import frequencies
from .selectorbank import JOINT, ORDER, edits

STAGES = ("none", "set", "alias", "splice")


def bits(x):
    while x:
        t = x & -x
        yield t.bit_length() - 1
        x ^= t


def instance(seq, stage, legal):
    f = {v: d for v, d, _ in frequencies(seq)}
    (q,) = [p for p in PAIRS if all(not d or p & d for d in f.values())]
    rules = []
    g = [0] * 512
    for how, t in edits():
        if STAGES.index(how[0]) > stage:
            continue
        L = R = 0
        for i, z in enumerate(t):
            if legal and i not in f:
                continue
            d = f.get(z, 0) & q
            if d == q & -q:
                L |= 1 << i
            if d == q ^ (q & -q):
                R |= 1 << i
        for j in bits(L):
            g[j] |= R
        for j in bits(R):
            g[j] |= L
        rules.append((how, L, R))
    return q, g, rules


def clique(g):
    res = []
    for root, X in enumerate(g):
        C = [root]
        while X:
            i = max(bits(X), key=lambda j: (X & g[j]).bit_count())
            C.append(i)
            X &= g[i]
        if len(C) > len(res):
            res = C
    return res


def colouring(g, C, m, engine):
    with engine() as s:
        for i in range(512):
            s.add_clause([m * i + k + 1 for k in range(m)])
            for j in bits(g[i]):
                if i < j:
                    for k in range(m):
                        s.add_clause([-m * i - k - 1, -m * j - k - 1])
        for k, i in enumerate(C):
            s.add_clause([m * i + k + 1])
        if not s.solve():
            return None
        values = {x for x in s.get_model() if x > 0}
        classes = [
            next(k for k in range(m) if m * i + k + 1 in values) for i in range(512)
        ]
        assert all(classes[i] != classes[j] for i, u in enumerate(g) for j in bits(u))
        return classes


def kernel(D):
    def search(A, r):
        if not r:
            return []
        if len(A) < (1 << r) - 1:
            return None
        for x in sorted(A):
            a = x.bit_length()
            if a > 10 - r:
                break
            b = 1 << (a - 1)
            P = {j for j in A if j >= 2 * b and not (j & b) and (x ^ j) in A}
            y = search(P, r - 1)
            if y is not None:
                return [x, *y]
        return None

    allowed = set(range(512)) - D
    for r in reversed(range(len(allowed).bit_length())):
        y = search(allowed - {0}, r)
        if y is not None:
            span = {0}
            for x in y:
                span |= {x ^ j for j in span}
            assert len(span) == 2**r and span.isdisjoint(D)
            return y
    raise AssertionError


def solve(seq, stage, legal):
    q, g, rules = instance(seq, stage, legal)
    C = clique(g)
    assert all(g[i] >> j & 1 for i in C for j in C if i != j)
    D = {i ^ j for i, x in enumerate(g) for j in bits(x)}
    K = min((m for m in range(512) if all(m & d for d in D)), key=int.bit_count)
    B = kernel(D)
    for r in range(len(C), 513):
        R = colouring(g, C, r, Cadical195)
        if R is not None:
            break
        assert colouring(g, C, r, Glucose4) is None
    else:
        raise AssertionError
    P = []
    for how, L, H in rules:
        hi = {R[x] for x in bits(H)}
        assert hi.isdisjoint({R[x] for x in bits(L)})
        P.append([how, sum(1 << x for x in hi)])
    return {
        "size": [q, sum(x.bit_count() for x in g) // 2, len(D)],
        "projection": K,
        "kernel": B,
        "clique": C,
        "classes": r,
        "colours": R,
        "policy": P,
    }


def run(times, inputs):
    return {
        s: {
            key: [solve(s, i, legal) for i in range(4)]
            for legal, key in enumerate(("all", "physical"))
        }
        for s in (JOINT, ORDER)
    }
