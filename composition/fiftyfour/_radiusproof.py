"""Integer boxes and algebraic rays for choosing any reset-distance word."""

from ctypes import CDLL, c_int
from hashlib import sha256
from itertools import product

import numpy as np
import sympy as sp
from numpy.ctypeslib import ndpointer

from ._pathfront import matrices
from ._prioritysets import build

# Candidate words. Their optimality is tested against all orders, by invariance.
WORDS = {
    "square": ((2,), (2, 2), (3, 2, 4)),
    "prime1": ((4,), (4, 4), (4, 3, 5)),
    "prime2": ((4,), (4, 4), (5, 2, 4, 4, 4, 7)),
    "reverse": ((2,), (2, 2), (3, 4, 2)),
    "mirror": ((2,), (2, 2), (2, 2, 3)),
    "hex": ((3,), (3, 3), (3, 2, 4)),
    "triangle": ((3,), (4, 4), (4, 2, 3)),
}
Q = 10**8
G = 10**6
D = 10**96


def alphabet(name, b):
    T, A = matrices(name)
    T = np.concatenate([A[:1], T])
    return np.array([A] + [T] * (b - 1))


def cycle(Z, word):
    # Apply the last distance matrix to a column first.
    H = np.eye(32, dtype=np.int64)
    assert len(word) % len(Z) == 0
    assert 32 ** len(word) < 1 << 62
    for i, r in enumerate(word):
        H = H @ Z[i % len(Z), r]
    return H


def root(H):
    p = sp.Poly(sp.Matrix(H).charpoly())
    isolations = [
        (u, v, e, q)
        for q, e in p.factor_list()[1]
        for (u, v), m in q.intervals(eps=sp.Rational(1, 1000 * D))
        if m
    ]
    a, b, e, q = max(isolations, key=lambda t: t[1])
    assert e == 1 and a > 1 and all(v < a or u == a for u, v, _, _ in isolations)
    lo = int(a * D) - 1
    hi = int(b * D) + 1
    assert q.eval(sp.Rational(lo, D)) * q.eval(sp.Rational(hi, D)) < 0
    assert hi - lo <= 3
    return lo, hi, list(map(int, q.all_coeffs())), list(map(int, p.all_coeffs()))


def interval(C, l, h):
    # Directed integer rounding in units of 1/D. The argument is positive.
    lo = hi = 0
    for x in C:
        lo = lo * (l if lo >= 0 else h) // D + x * D
        hi = -((-hi) * (h if hi >= 0 else l) // D) + x * D
    return lo, hi


def mod(C, q):
    C = list(C)
    assert q[0] == 1
    for j in range(len(C) + 1 - len(q)):
        t = C[j]
        for i, v in enumerate(q, j):
            C[i] -= t * v
    return C[1 - len(q) :]


def rays(Z, word, H, proof):
    # adj(lambda I-H) 1 at the isolated root, via polynomial division.
    l, h, q, p = proof
    U = H.astype(object)
    a = np.ones(32, dtype=object)
    terms = []
    for c in p[1:]:
        terms.append(a)
        a = U @ a + c
    assert not any(a)
    coef = [mod(x, q) for x in zip(*terms)]
    box = [interval(x, l, h) for x in coef]
    lower, upper = map(max, zip(*box))
    assert lower > 0 and all(t >= 0 for t, _ in box)
    lo = np.array([a for a, _ in box], dtype=object)
    hi = np.array([b for _, b in box], dtype=object)
    n = len(word)
    ml = int(sp.integer_nthroot(l * D ** (n - 1), n)[0])
    mh = 1 + int(sp.integer_nthroot(h * D ** (n - 1), n)[0])
    assert ml**n <= l * D ** (n - 1) < h * D ** (n - 1) <= mh**n
    cert = []
    for i, r in enumerate(word[::-1]):
        # Divide by the common maximum at phase zero and by mu^i.
        low = np.array([Q * v * D**i // (upper * mh**i) for v in lo], dtype=np.int64)
        high = np.array(
            [-((-Q * v * D**i) // (lower * ml**i)) for v in hi], dtype=np.int64
        )
        assert np.all(low <= high) and np.all(high - low <= 2)
        cert.append((low, high))
        A = Z[-1 - i % len(Z), r].astype(object)
        lo = A @ lo
        hi = A @ hi
    return ml * G // D, np.array(cert)


def compiler():
    return build("radiusorder", flags=("-fPIC", "-shared"))


class Order:
    def __init__(self, lib):
        h = CDLL(str(lib))
        a = ndpointer(dtype=np.int64, flags="C_CONTIGUOUS")
        self.filter = h.frontier
        self.filter.argtypes = [
            c_int,
            a,
            ndpointer(dtype=np.int32, flags="C_CONTIGUOUS"),
        ]
        self.filter.restype = c_int
        self.miss = h.uncovered
        self.miss.argtypes = [c_int, a, c_int, a]
        self.miss.restype = c_int

    def pareto(self, H):
        assert len(H) < (1 << 31) and H.shape[1] == 32
        assert not H.size or (0 <= int(H.min()) and int(H.max()) < 10**13)
        ids = np.empty(len(H), dtype=np.int32)
        m = self.filter(len(H), np.ascontiguousarray(H), ids)
        return ids[:m]

    def check(self, H, X):
        assert H.shape[1] == X.shape[1] == 32 and max(len(H), len(X)) < 1 << 31
        assert 0 <= int(H.min()) and int(H.max()) < 10**13
        assert not X.size or (0 <= int(X.min()) and int(X.max()) < 10**13)
        h = np.ascontiguousarray(H)
        x = np.ascontiguousarray(X)
        assert self.miss(len(h), h, len(x), x) == -1


def construct(lib, Z, word, H, proof):
    mu, star = rays(Z, word, H, proof)
    assert G < mu < 32 * G
    Qry = Order(lib)
    b = len(Z)
    E = Z[::-1].copy()
    main = word[::-1]

    # Boxes are rational multiples of 1/Q. The algebraic ray at
    # position j maps to the next ray on exactly its main edge.
    def offspring(k, Y):
        assert not Y.size or (0 <= int(Y.min()) and int(Y.max()) < 10**11)
        # 32 * 10^11 * 10^6 + 32*10^6 < 2^63.
        A = (E[k - 1] @ Y.T).transpose((0, 2, 1)).reshape(-1, 32)
        return (G * A + mu - 1) // mu

    def sides(k):
        a = []
        for j, r in enumerate(main):
            if (j + 1) % b == k:
                x = star[j, 1][None, :]
                a.append(np.delete(offspring(k, x), r, axis=0))
        return np.concatenate(a)

    lower = [star[j::b, 0] for j in range(b)]
    H = [np.empty((0, 32), dtype=np.int64) for _ in range(b)]
    G0 = [sides(k) for k in range(b)]
    W = G0
    passes = []
    # Expand only new undominated rows. The final check below re-evaluates
    # all transitions, independently of this staging order.
    while any(len(x) for x in W):
        assert len(passes) < 80
        new = []
        todo = []
        for k in range(b):
            x = W[k]
            for a in lower[k]:
                x = x[np.any(x > a, axis=1)]
            y = np.concatenate((H[k], x))
            J = Qry.pareto(y)
            new.append(y[J])
            todo.append(y[J[J >= len(H[k])]])
        H = new
        W = [offspring(k, todo[k - 1]) for k in range(b)]
        passes.append([len(t) for t in H])
    count = 0
    cover = []
    for k in range(b):
        upper = np.concatenate((lower[k], H[k]))
        assert np.all(upper.max(axis=0) > 0)
        images = np.concatenate((G0[k], offspring(k, H[k - 1])))
        count += len(images)
        # Split the queries to cap transient space.
        for j in range(0, len(images), 60000):
            Qry.check(upper, images[j : j + 60000])
        cover.append(sha256(H[k].astype("<i8").tobytes()).hexdigest())
    return {
        "rate_floor": mu,
        "rounds": passes,
        "image_tests": count,
        "exact_edges": len(word),
        "box_digest": cover,
        "rays": star.tolist(),
    }


def block_control():
    Z = alphabet("prime2", 3)
    # Certify a strict gap by bounding every other constant block by 34.
    chosen = (4, 3, 7)
    proof = root(cycle(Z, chosen))
    assert proof[0] > 34 * D and proof[1] < 35 * D
    tests = {}
    for word in product(range(len(Z[0])), repeat=3):
        if word == chosen:
            continue
        M = cycle(Z, word).astype(object)
        v = np.ones(32, dtype=object)
        for k in range(1, 1025):
            v = M @ v
            if max(v) < 34**k:
                tests[k] = tests.get(k, 0) + 1
                break
        else:
            raise AssertionError(word)
    assert sum(tests.values()) == len(Z[0]) ** 3 - 1
    return {"pattern": chosen, "powers": sorted(tests.items()), **describe(proof, 1)}


def describe(proof, e):
    l, h, p, _ = proof
    s = 10**16
    lo = int(sp.integer_nthroot(l * s**e // D, e)[0])
    hi = 1 + int(sp.integer_nthroot(h * s**e // D, e)[0])
    assert lo**e * D <= l * s**e < h * s**e <= hi**e * D
    return {"factor": p, "period": e, "block_rate_units_1e16": [lo, hi]}
