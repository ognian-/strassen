"""Simultaneous arithmetic control by signed shear loops, with physical witnesses."""

from collections import deque
from itertools import product

from ..fortyfive.exchange import e
from .separations import axis, opposite
from .shearphase import append, observe
from .silence import SIG

I = tuple(range(1, 9))
P = tuple(i for i in I if i < opposite(i))
ZERO = (0,) * 6
U = (ZERO,) * 8


def mat(r, t):
    return tuple(axis(i, t)[1] for i in r)


def frames():
    Q = deque([I])
    W = {I: ()}
    while Q:
        v = Q.popleft()
        for t in SIG:
            z = mat(v, t)
            if z not in W:
                Q.append(z)
                W[z] = (*W[v], t)
    assert len(W) == 24
    return W


def legal(r):
    for i in P:
        f, x, y, z, _, _ = r[i - 1]
        g, a, b, d, _, _ = r[opposite(i) - 1]
        assert f % 2 == g % 2 and x == b and a == y and (d + z - x * y) % 7 == 0


def step(r, s):
    f, x, y, z, u, v = r
    a, b, c, d, h, k = s
    return (
        (f + a) % 6,
        (x + b) % 7,
        (y + c) % 7,
        (z + d + y * b) % 7,
        (pow(2, a, 7) * u + h) % 7,
        (pow(4, a, 7) * v + k) % 7,
    )


def mul(r, s):
    return tuple(map(step, r, s))


def letter(j, i):
    a, b = divmod(i, 3)
    x, y = divmod(j, 3)
    return (a * x + b * y) % 3


def frameword(k, t):
    # k letters in one axis. Their signed sum gives the required transport.
    for h in range(k + 1):
        if (k - 2 * h - t) % 3 == 0:
            return (1,) * (k - h) + (-1,) * h
    raise AssertionError


def once(v, k):
    return tuple(
        abs(v) * i for i in frameword(k, 0 if k != 42 else (1 if v > 0 else -1))
    )


def prepare():
    # Physical +/-1 reads coordinate y. +/-2 reads x. Conjugate pure
    # axis loops by a label-only frame of determinant one.
    seen = {}
    for F, w in frames().items():
        for axis_id in (1, 2):
            c = tuple(axis(i, axis_id)[0] for i in F)
            j = c[0] + 3 * c[2]
            assert tuple(letter(j, i) for i in I) == c
            seen.setdefault(j, (w, axis_id))
    base = {}
    for j in I:
        w, d = seen[j]
        pre = sum((once(v, 42) for v in w), ())
        post = sum((once(-v, 42) for v in reversed(w)), ())
        z = U
        for k in range(42):
            word = pre + once(d, k if k != 1 else 43) + post if k else ()
            base[j, k] = (word, z)
            z = tuple(append(s, letter(j, i)) for s, i in zip(z, I))
        assert z == U
    return base


def evaluate(tape, base):
    r = U
    W = []
    for j, k in tape:
        w, s = base[j, k % 42]
        r = mul(r, s)
        W.extend(w)
    legal(r)
    return r, W


def inv(X):
    return tuple((j, -k) for j, k in reversed(X))


def comm(X, Y):
    return X + Y + inv(X) + inv(Y)


def select(vecs, p, obj=None):
    rows = {}
    for i, v in enumerate(vecs):
        v = [k % p for k in v]
        s = {i: 1}
        for j, (r, c) in rows.items():
            a = v[j]
            if a:
                v = [(x - a * y) % p for x, y in zip(v, r)]
                for h, b in c.items():
                    s[h] = (s.get(h, 0) - a * b) % p
        if not any(v):
            continue
        j = next(q for q, x in enumerate(v) if x)
        a = pow(v[j], -1, p)
        rows[j] = (
            [x * a % p for x in v],
            {h: b * a % p for h, b in s.items() if b % p},
        )
    if obj is None:
        return len(rows)
    s = {}
    v = list(obj)
    for j, (r, c) in rows.items():
        a = v[j]
        v = [(x - a * y) % p for x, y in zip(v, r)]
        for h, b in c.items():
            s[h] = (s.get(h, 0) + a * b) % p
    assert not any(v)
    return sorted((i, q) for i, q in s.items() if q)


def center(r):
    assert all(f == x == y == u == v == 0 for f, x, y, z, u, v in r)
    return [r[i - 1][3] for i in P]


def transverse(r):
    assert all(f == x == y == z == 0 for f, x, y, z, u, v in r)
    return [a for s in r for a in s[4:]]


def basis(tapes, base, read):
    Z = []
    R = []
    for t in tapes:
        v = read(evaluate(t, base)[0])
        if select([*R, v], 7) > len(R):
            Z.append(t)
            R.append(v)
        if len(R) == len(v):
            break
    assert len(R) == len(R[0])
    return Z, R


def check(r, W):
    # Compare against both original pairs of actual rank readings.
    outputs = []
    for n in (1, 2):
        v = e.old.reading("late" + str(n), tuple(W))
        assert [x - y for x, y in zip(v[:9], v[9:])] == [0] + [
            observe(s)[n - 1] for s in r
        ]
        outputs.append(list(v))
    F = I
    R = U
    for t in W:
        R = tuple(append(s, axis(i, t)[0]) for s, i in zip(R, F))
        F = mat(F, t)
    assert F == I and R == r
    return outputs


def run(times, inputs):
    S = prepare()
    V = [S[j, 1][1] for j in I]
    sizes = [select([[s[0] for s in r] for r in V], p) for p in (2, 3)]
    H = [S[j, 6][1] for j in I]
    sizes.append(select([[r[i - 1][1] for i in I] for r in H], 7))
    X = [((j, 6),) for j in I]
    L = [((j, 1),) for j in I]
    A = basis((comm(x, y) for x, y in product(X, repeat=2)), S, center)

    # First commutator is central modulo the two separated evaluations.
    # A second kills the center. Conjugates span the sixteen residues.
    def tapes():
        R = [comm(comm(x, y), y) for x in X for y in L]
        yield from R
        for z in L:
            for r in R:
                yield z + r + inv(z)

    B = basis(tapes(), S, transverse)
    sizes.extend((len(A[0]), len(B[0])))
    assert sizes == [4, 5, 8, 4, 16]
    probes = []
    for T, M in (A, B):
        for tape in T:
            r, W = evaluate(tape, S)
            probes.append([len(W), check(r, W)])
    examples = []
    for m in (1, -1):
        a = select(A[1], 7, [1] * 4)
        b = select(B[1], 7, ([0, 1] if m > 0 else [1, 0]) * 8)
        J = sum((T[i] * n for u, T in ((a, A[0]), (b, B[0])) for i, n in u), ())
        r, W = evaluate(J, S)
        assert all(observe(s) == (-1, m) for s in r)
        examples.append([a, b, len(W), r, check(r, W)])
    G = [2**4 * 3**5 * 7**12, 3**5 * 7**16, 2**4 * 3**5 * 7**28]
    return {
        "ranks": sizes,
        "phase": [[s[0] for s in r] for r in V],
        "frames": list(frames().values()),
        "center": A,
        "values": B,
        "probes": probes,
        "simultaneous": examples,
        "scalar": G,
        "addressed": [24 * z for z in G],
    }
