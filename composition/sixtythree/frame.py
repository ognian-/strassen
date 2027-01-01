"""Verify the octonion products on all basis pairs and the relative sign code."""

from itertools import combinations, product
from math import prod

import numpy as np

from composition.sixty.lieorders import Order, cd
from composition.sixtyone.lifts import pentagon
from composition.sixtytwo.tie import amplitudes

from ._write import emit


def weights(a, b):
    return [((x + 1) % 3) - 1 for x in [a, b, a + b, a - b]]


def planes(w):
    # The matrix is (a+sqrt(3)b)/2.
    a = np.diag(np.repeat([2 if s == 0 else -1 for s in w], 2))
    b = np.kron(np.diag(w), [[0, -1], [1, 0]])
    return a, b


def table():
    t = cd(8)

    def term(a, b):
        return np.einsum("ui,vj,uvw->ijw", a, b, t)

    a, b = planes([0, 1, 1, -1])
    assert np.array_equal(term(a, a) + 3 * term(b, b), 2 * t @ a.T)
    assert np.array_equal(term(a, b) + term(b, a), 2 * t @ b.T)
    out = []
    for rev, u in product((1, -1), [(1, 0), (0, 1), (2, 2)]):
        w = weights(*u)
        w[0] *= rev
        c, d = planes(w)
        p = [w.index(0)] + [i for i in range(4) if w[i]]
        f = np.zeros((8, 8), dtype=int)
        for i, j in enumerate(p):
            f[2 * j, 2 * i] = 1
            f[2 * j + 1, 2 * i + 1] = 1 if i == 0 else w[j] * ([0, 1, 1, -1][i])
        if round(np.linalg.det(f)) == -1:
            f[:, 1] *= -1
        assert np.array_equal(c @ f, f @ a) and np.array_equal(d @ f, f @ b)
        assert np.array_equal(f.T @ f, np.eye(8))
        out.append(
            [rev, list(u), w, [int(x) for x in np.nonzero(f[:, 0])[0]], f.tolist()]
        )
    return out


LETTERS = [(1, 0), (0, 1), (2, 2)]


def pf(a, b):
    x, y = weights(*LETTERS[a]), weights(*LETTERS[b])
    return 9 * sum(y[i] * prod(x[:i] + x[i + 1 :]) for i in range(4))


def losses(n):
    stats = []
    for w in product(range(3), repeat=n):
        obs = [
            tuple(
                pf(w[i], w[j])
                for i, j in combinations([a for a in range(n) if a != k], 2)
            )
            for k in range(n)
        ]
        signs = {tuple(-x for x in v) for v in obs}
        if not signs.intersection(obs):
            stats.append([list(w), len(signs)])
    return {
        "count": len(stats),
        "resolved": sum(t == n for w, t in stats),
        "first": next((w for w, t in stats if t == n), None),
    }


def gain():
    data = []
    for name in ("graves", "double", "octaves"):
        o = Order(name)
        a, b = [o.L(o.V[:, i]) for i in [4, 6]]
        assert not (a @ b + b @ a).any()
        v = [x @ o.e for x in [a, b, a @ b]]
        assert (
            len(
                {
                    tuple(sum(c * x for c, x in zip(w, v, strict=True)) % 2)
                    for w in product(range(2), repeat=3)
                }
            )
            == 8
        )
    for z in [1, 22, 534, 1558, 28182]:
        p, q = amplitudes(z, 30)
        for e in [12, 21, 22, 26]:
            n = 1 << e
            ratio = (q // 1024) * pow(p // 1024, -1, n // 1024) % (n // 1024)
            for s in {1, ratio}:
                vals = []
                for l, r in [(p, q), (q, p)]:
                    vals.extend(
                        [
                            (s * l % n, r % n, -s * l * r % n),
                            (l % n, s * r % n, s * l * r % n),
                        ]
                    )
                assert (vals[0] == vals[3]) == (e < 22 and s == ratio)
                assert (vals[0] == vals[2]) == ((p - q) % n == 0)
            data.append([z, e, ratio, (p - q) % n == 0])
    return data


def run():
    return {
        "transports": table(),
        "pf": [[pf(x, y) for y in range(3)] for x in range(3)],
        "windows": [losses(n) for n in range(3, 6)],
        "intermediate": gain(),
        "tape": pentagon(),
    }


if __name__ == "__main__":
    emit(run)
