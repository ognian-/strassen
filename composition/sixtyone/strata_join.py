"""LXI. Product charges, the octic line projector and the signed channels."""

from collections import Counter
from itertools import product

import numpy as np

from .observations import emit
from .strata_kummer import rank


def simplex(d):
    # Exponent map on the affine chart Phi. Curve shifts x,y,u,v then
    # surface shifts A,B,C. Seven boundaries become five singles and two
    # simultaneous shifts. Compare every term before merging signs.
    basis = [
        (1, 0, 0, 0, 0),
        (0, 1, 0, 0, 0),
        (0, 0, 0, 1, 0),
        (0, 0, 0, 0, 1),
        (1, 1, 0, 0, 0),
        (0, 0, 0, 1, 1),
        (0, 0, 1, 0, 0),
    ]

    def expand(indices):
        ans = Counter()
        for bits in product([0, 1], repeat=len(indices)):
            v = tuple(
                -sum(s * t for s, t in zip(bits, c, strict=True)) % d
                for c in zip(*indices, strict=True)
            )
            ans[v] += (-1) ** sum(bits)
        return ans

    u = expand(basis)
    std = expand([basis[i] for i in [0, 1, 2, 3, 6]])
    v = Counter()
    for a, b in product([0, 1], repeat=2):
        for (x, y, w, h, t), s in std.items():
            v[(x - a) % d, (y - a) % d, w, (h - b) % d, (t - b) % d] += s * (-1) ** (
                a + b
            )
    assert u == v

    # DS pairing on L_ab, chart y0=eta D with all affine coordinates
    # shifted by -1 step. Signs use permutation (0,2,1,3).
    def phase(t):
        return int(t % d == 0) - int(t % d == d - 1)

    w = np.array([[-phase(b) * phase(-a) for b in range(d)] for a in range(d)])
    steps = [[a, b, int(w[a, b])] for a, b in product(range(d), repeat=2) if w[a, b]]

    def delta(m):
        return m - np.roll(m, 1, 0) - np.roll(m, 1, 1) + np.roll(m, (1, 1), (0, 1))

    e = np.eye(d, dtype=np.int64)
    hostile = [0, 0]
    for i, j in product(range(1, d), repeat=2):
        f = np.outer(e[i] - e[0], e[j] - e[0])
        pull = sum(s * np.roll(f, (-a, -b), (0, 1)) for a, b, s in steps)
        assert np.array_equal(pull, -delta(-np.roll(f, -1, 0)))
        hostile[0] += int(np.any(pull != -delta(np.roll(f, -1, 0))))
        hostile[1] += int(np.any(pull != -delta(-f)))
    # Difference inversion would fail without the orbit restrictions.
    assert not np.any(delta(np.tile(np.arange(d), (d, 1))))
    return [d, len(u), steps, (d - 1) ** 2, hostile]


def count(d):
    by = Counter()
    for v in product(range(1, d), repeat=2):
        r = -sum(v) % d
        if r:
            by[r] += 1
    assert set(by.values()) == {d - 2}
    return [
        d,
        sum(by.values()) ** 2,
        sum(z * z for z in by.values()),
        2 * (d - 2) ** 2 if d % 4 == 0 else None,
    ]


def sector():
    xs = []
    milnor = []
    for n in (1, 3, 5, 7):
        tail = (2 * n % 8, -n % 8, -n % 8, 2 * n % 8)
        beta = (-2 * n % 8, -2 * n % 8, 2 * n % 8, 2 * n % 8)
        for i, j in product(range(1, 8), repeat=2):
            if (i + j + 2 * n) % 8 == 0:
                v = (i, j) + tail
                assert (sum(v[:3]) % 8, sum(v[3:]) % 8) == (0, 0)
                assert (sum(v[:2]) % 8, sum(v[3:5]) % 8, v[2], v[5]) == beta
                xs.append([v, sum(v) // 8])
    for n in (1, 3, 5, 7):
        for root in range(4):
            milnor.append(
                [root, [2 * n % 8, -n % 8, -n % 8, 2 * n % 8], (4 + 2 * n) % 8]
            )
    return {"characters": xs, "milnor": milnor}


def lines():
    l = list(product(range(8), repeat=2))
    gram = np.array(
        [
            [-6 if a == c and b == d else int(a == c or b == d) for c, d in l]
            for a, b in l
        ]
    )
    co = np.array([[(1, 0, -1, 0)[(a + b - j) % 4] for a, b in l] for j in range(2)])
    assert np.array_equal(co @ gram @ co.T, -256 * np.eye(2, dtype=np.int64))
    z = co.reshape(2, 8, 8)
    f = z[:, :7, :7] - z[:, :7, 7:] - z[:, 7:, :7] + z[:, 7:, 7:]
    h = z[:, :7, 7].sum(axis=1) + z[:, 7, :7].sum(axis=1) - 6 * z[:, 7, 7]
    assert not np.any(h % 2) and not np.any(f % 2)
    a, b0, c, d = (f[:, 0, :2] // 2).ravel().tolist()
    assert abs(a * d - b0 * c) == 1
    r = np.array([[0, 1], [-1, 0]], dtype=np.int64)
    out = sum(np.linalg.matrix_power(r, a + b) @ co[:, k] for k, (a, b) in enumerate(l))
    assert tuple(out) == (64, 0)
    return {
        "D_gram_times_1024": (co @ gram @ co.T).tolist(),
        "h": (h // 2).tolist(),
        "minor": (f[:, 0, :2] // 2).tolist(),
        "contraction_twice": out.tolist(),
        "counts": [64, 16, 512, 1024],
        "witness": (f // 2).tolist(),
    }


def branch():
    results = []
    for p in (17, 41, 73, 89, 97, 113, 137, 193, 241, 281, 337, 353):
        for zeta in range(1, p):
            if zeta**4 % p != p - 1:
                continue
            h = (zeta - pow(zeta, 3, p)) % p
            i = zeta**2 % p
            gamma = next((x for x in range(1, p) if (x**4 - 16 * i * h) % p == 0), None)
            if not gamma:
                continue
            k = 8 * pow(3, -1, p) % p
            c = gamma**2 * pow(k, -1, p) % p
            s = 7 * i * h * pow(4, -1, p) % p
            if (c**4 - s * s + 4) % p or (s * s - 4) % p == 0:
                continue

            def channel(sign, v, w, c0, b, i=i, p=p, s=s, k=k, h=h):
                a = i * (v - c0 * pow(v, -1, p)) if sign else v + c0 * pow(v, -1, p)
                a %= p
                x = (2 * (w * pow(v * v, -1, p) + a * a) - 4 * c0) % p
                y = 2 * a * x % p
                assert (y * y - x * (x * x + 8 * c0 * x + 8 * (c0 * c0 + s))) % p == 0
                t = (x + k * c0) % p
                if not x * y * t:
                    raise ZeroDivisionError
                q = y * pow(h * b * t, -1, p) % p
                r = (t * t + k * k * c0 * c0) * pow(2 * b * b * t, -1, p) % p
                assert (r * r - q**4 - 1) % p == 0
                return [q, r]

            examples = []
            for x in range(1, p):
                # Native chart y=1, x^8+1+s*x^4=z^8.
                for z in range(1, p):
                    if (pow(x, 8, p) + 1 + s * pow(x, 4, p) - pow(z, 8, p)) % p:
                        continue
                    v = z * z * pow(x, -1, p) % p
                    w = (x**4 - pow(x**4, -1, p)) % p
                    try:
                        a, b = (channel(sgn, v, w, c, gamma) for sgn in (0, 1))
                        d, e = (
                            channel(sgn, v, -w, -c, i * gamma % p) for sgn in (0, 1)
                        )
                    except ZeroDivisionError:
                        continue
                    assert d == [-b[0] % p, b[1]] and e == a
                    assert d != b and e != [-a[0] % p, a[1]]
                    examples.append([x, z, a, b, d, e])
                if examples:
                    break
            if examples:
                results.append([p, zeta, c, gamma, s, examples[0]])
                break
        if len(results) == 3:
            break
    assert results
    j = np.array([[0, -1], [1, 0]], dtype=np.int64)
    b = np.array([[1, 0, 0, -1], [0, 1, 1, 0]], dtype=np.int64)
    assert np.array_equal(b @ np.kron(j, j), -b)
    wrong = abs(j)
    assert np.array_equal(b @ np.kron(wrong, wrong), np.diag([-1, 1]) @ b)
    eigen = np.array([[1, 0, 0, 1], [0, 1, -1, 0], [1, 0, 0, -1], [0, 1, 1, 0]])
    return {
        "fields": results,
        "J": j.tolist(),
        "wrong": (b @ np.kron(wrong, wrong)).tolist(),
        "mod2": [rank(np.eye(4, dtype=np.int64) + np.kron(j, j), 2), rank(eigen, 2)],
    }


def twist():
    from .strata import smith_two

    out = []
    ident = np.eye(2, dtype=np.int64)

    def frame(m):
        # Column conventions on h^3,Z_+
        s = np.array([[1, m**3], [0, -1]])
        u = np.array([-(m**3), 2]) // (1 if m % 2 else 2)
        assert np.array_equal(s @ u, -u)
        return s, u

    for m, n in product(range(1, 13), repeat=2):
        s, u = frame(m)
        t, v = frame(n)
        w = np.kron(u, v)
        assert np.array_equal(np.kron(s, ident) @ w, -w)
        h = np.kron(s, t)
        z = h + np.eye(4, dtype=np.int64)
        assert np.array_equal(z @ w, 2 * w)
        base = smith_two(z.T, 2, 1)
        plus = smith_two(np.vstack([z.T, w]), 2, 1)
        idx = 2 ** ((base + [0])[1] - (plus + [0])[1])
        assert idx == (2 if m % 2 == n % 2 == 0 else 1)
        out.append([m, n, base, plus, idx])
    return out


def run():
    return {
        "twist": twist(),
        "simplices": [simplex(d) for d in (3, 4, 5, 8, 12)],
        "split": [count(d) for d in (3, 4, 5, 8, 12)],
        "sector": sector(),
        "lines": lines(),
        "branch": branch(),
    }


if __name__ == "__main__":
    emit(run)
