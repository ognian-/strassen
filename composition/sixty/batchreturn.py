"""LX. Recover the forgotten side of the golden Walsh table."""

import json
from itertools import combinations
from math import gcd
from pathlib import Path

from .walkcells import save

MOD = 0


class F:
    """(a+b*phi)/d in the golden field or the residue field of order 9."""

    __slots__ = ("a", "b", "d")

    def __init__(self, a, b=0, d=1):
        if not d:
            raise ZeroDivisionError
        if MOD:
            h = pow(d, -1, MOD)
            self.a, self.b, self.d = a * h % MOD, b * h % MOD, 1
        else:
            h = gcd(a, b, d) * (1 if d > 0 else -1)
            self.a, self.b, self.d = a // h, b // h, d // h

    def __bool__(self):
        return self.a != 0 or self.b != 0

    def __add__(self, g):
        if isinstance(g, int):
            return F(self.a + g * self.d, self.b, self.d)
        return F(self.a * g.d + self.d * g.a, self.b * g.d + self.d * g.b, self.d * g.d)

    __radd__ = __add__

    def __neg__(self):
        return F(-self.a, -self.b, self.d)

    def __sub__(self, g):
        return self + -g

    def __mul__(self, g):
        if isinstance(g, int):
            return F(self.a * g, self.b * g, self.d)
        return F(
            self.a * g.a + self.b * g.b,
            self.b * g.a + (self.a + self.b) * g.b,
            self.d * g.d,
        )

    __rmul__ = __mul__

    def conjugate(self):
        return F(self.a + self.b, -self.b, self.d)

    def inverse(self):
        return F(
            (self.a + self.b) * self.d,
            -self.b * self.d,
            self.a * (self.a + self.b) - self.b * self.b,
        )

    def key(self):
        return self.a, self.b, self.d


def gaussian(rows):
    R = [list(v) for v in rows if any(v)]
    piv = []
    if R:
        for i in range(len(R[0])):
            k = len(piv)
            j = next((j for j in range(k, len(R)) if R[j][i]), None)
            if j is None:
                continue
            R[k], R[j] = R[j], R[k]
            g = R[k][i].inverse()
            R[k] = [g * v for v in R[k]]
            for j, row in enumerate(R):
                if j != k and row[i]:
                    R[j] = [x - row[i] * y for x, y in zip(row, R[k])]
            piv.append(i)
    return R[: len(piv)], piv


def kernel(rows, n):
    U, p = gaussian(rows)
    out = []
    for j in range(n):
        if j in p:
            continue
        row = [F(int(i == j)) for i in range(n)]
        for i, v in zip(p, U):
            row[i] = -v[j]
        out.append(row)
    return out


def solve(G, indices):
    L, p = gaussian([[row[i] for i in (*indices, -1)] for row in G])
    if len(indices) in p:
        return None
    assert len(p) == len(indices)
    return [v[-1] for v in L]


def walsh(row):
    x = list(row)
    for k in (1, 2, 4, 8):
        for i in range(16):
            if i & k:
                continue
            a, b = x[i], x[i + k]
            x[i], x[i + k] = a + b, a - b
    return x


def pairing(x, y):
    return sum(a * b for a, b in zip(x, y))


def product(m, n):
    return [[x * y for x, y in zip(v, w)] for v in m for w in n]


def classes(W):
    out = {}
    for i, v in enumerate(zip(*W)):
        if not any(v):
            out.setdefault(None, []).append(i)
            continue
        r = next(x for x in v if x).inverse()
        out.setdefault(tuple((r * t).key() for t in v), []).append(i)
    zero = out.pop(None, [])
    return zero, sorted(out.values())


def conic(W, S, h):
    B, _ = gaussian([[w[i] for i in S] for w in W])
    assert len(B) == 3
    assert all(
        not (v - int(i == j)) for i, row in enumerate(B) for j, v in enumerate(row[:3])
    )
    targets = [sum(w[j] * h[i] for j, i in enumerate(S)) for w in B]

    def ver(t):
        x, y, z = t
        return [x * x, y * y, z * z, x * y, x * z, y * z]

    (q,) = kernel([ver(v) for v in zip(*B)], 6)
    a, b, c, d, e, f = q
    assert 4 * a * b * c + d * e * f - a * f * f - b * e * e - c * d * d
    assert pairing(q, ver(targets))
    z = B[1][3] * B[2][4] * (B[1][4] * B[2][3]).inverse()
    return [x.key() for x in q], z.key()


def inverse(P):
    V = [walsh(row) for row in P]
    G, _ = gaussian([row + [F(int(i % 8 == 0))] for i, row in enumerate(V)])
    assert len(G) == 8
    K = kernel([row[:-1] for row in G], 16)
    assert len(K) == 8
    assert classes(K) == ([], [[i] for i in range(16)])
    assert all(any(row[i] for row in V) for i in range(16))
    assert not any(solve(G, [i]) for i in range(16))
    successes = []
    for i, j in combinations(range(16), 2):
        t = solve(G, [i, j])
        if not t:
            continue
        assert all(t)
        successes.append((i, j, t))
    assert len(successes) == 5
    pairs = [[i, j] for i, j, _ in successes]
    rest = sorted(set(range(16)) - {i for pair in pairs for i in pair})
    assert len(rest) == 6
    triples = [s for s in combinations(rest, 3) if solve(G, s)]
    # A full rank-one complementary pairing should be readable by each contrast.
    answers = []
    for i, j, (a, b) in successes:
        cut = [row[i] * b - row[j] * a for row in K]
        assert any(cut)
        W, _ = gaussian([[pairing(v, x) for x in zip(*K)] for v in kernel([cut], 8)])
        assert len(W) == 7
        answers.append([[x.key() for x in t] for t in W])
    assert all(w == answers[0] for w in answers)
    zero, cl = classes(W)
    assert len(zero) == 1
    assert pairs == [v for v in cl if len(v) == 2]
    single = [v[0] for v in cl if len(v) == 1]
    assert len(single) == 5
    eq, cross = conic(W, single, V[0])
    return {
        "pairs": pairs,
        "weights": [[a.key(), b.key()] for _, _, (a, b) in successes],
        "triples": triples,
        "conic": single,
        "cross_ratio": cross,
        "full_labels": len(classes(K)[1]),
        "conic_equation": eq,
        "unused": zero,
        "same": len(answers),
    }, W


def verify(P, Q):
    result, W = inverse(P)
    old, _ = gaussian(
        [[x - y * (i % 8 == 0) for x, y in zip(row, Q[0])] for i, row in enumerate(Q)]
    )
    assert len(old) == 7 and not any(
        x - y for v, w in zip(old, W) for x, y in zip(v, w)
    )
    for (i, j), (a, b) in zip(result["pairs"], result["weights"]):
        assert (
            any((v[i] - 5 * F(*a)) or (v[j] - 5 * F(*b)) for v in Q if v[i] or v[j])
            is False
        )
    return result


def fields(mod):
    global MOD
    MOD = mod
    path = Path(__file__).resolve().parents[2] / "artifacts/campaign59/pentagon.json"
    A, B, C, D = [
        [[F(*x) for x in row] for row in M]
        for M in json.loads(path.read_text())["maps"]
    ]
    P, Q = product(A, B), product(C, D)

    def errors(T):
        return sum(
            bool(pairing(v, w) - 5 * int(i % 8 == j % 8 == 0))
            for i, row in enumerate(P)
            for v in [walsh(row)]
            for j, w in enumerate(T)
        )

    assert not errors(Q)
    return {
        "rows": verify(Q, P),
        "columns": verify(P, Q),
        "mixed_errors": errors([[x.conjugate() for x in row] for row in Q]),
    }


def run():
    return {"gold": fields(0), "nine": fields(3)}


if __name__ == "__main__":
    save(run())
