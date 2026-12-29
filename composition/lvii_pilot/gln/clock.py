"""Clock mixtures. Finite jet Jacobians over exact residue fields at test states."""

import json
from hashlib import sha256
from math import prod
from pathlib import Path

OLD = Path(__file__).resolve().parents[3] / "artifacts/campaign11/rdic_fox_pilot.json"
DIGEST = "be227ef61d50997d56c48a095684ea08a9a9bc0abaa5d07b5b4f9c1561e996ec"


def old_panel(root):
    checks = {
        "theory365-synthesis.md": "bf698c47a9e58c65c3078a752f4b6d89b6f856bd6e899f80b3940e02463ba5a1",
        "theory365-main-integration.md": "264fb13629a81b780825fe43f3b0f311372281ff0559e50ac4e222f8f2a006ed",
    }
    assert all(
        sha256((root / k).read_bytes()).hexdigest() == v for k, v in checks.items()
    )
    return sorted(checks)


def pivot(A, p):
    A = [list(row) for row in A]
    if not A:
        return []
    cols = []
    for j in range(len(A[0])):
        i = len(cols)
        b = next((k for k in range(i, len(A)) if A[k][j] % p), None)
        if b is None:
            continue
        cols.append(j)
        A[i], A[b] = A[b], A[i]
        u = pow(A[i][j], -1, p)
        for k in range(i + 1, len(A)):
            c = A[k][j] * u % p
            A[k] = [(x - c * y) % p for x, y in zip(A[k], A[i], strict=True)]
    return cols


def convolution(f, g, p):
    return [sum(f[i] * g[n - i] for i in range(n + 1)) % p for n in range(len(f))]


def basis(e, k, p, j):
    # Taylor coefficients of the log derivative and two homogeneous variations at z=1.
    l = e * 3 * pow(4, -1, p) % p

    def series(x, y, forcing):
        v = [x, y]
        for n in range(k):
            v.append(
                (-l * (v[n] + forcing * (-1) ** n) * pow((n + 1) * (n + 2), -1, p)) % p
            )
        return v[:k]

    def integral(v):
        return [0] + [v[n - 1] * pow(n, -1, p) % p for n in range(1, k)]

    return (
        series(j * j + 3, 2 * j * j * j + 7, 1),
        integral(series(1, 0, 0)),
        integral(series(0, 1, 0)),
    )


def sensitivity(exps, num, den, k, p):
    # First columns are logarithmic initial amplitudes, then the two independent variations per frequency.
    B = [basis(e, k, p, j) for j, e in enumerate(exps, 1)]
    r = len(B)

    def one(poly):
        value = [0] * k
        variations = [[0] * k for _ in range(3 * r)]
        for w, c in poly.items():
            assert len(w) == r
            g = [
                sum(v * b[0][i] for v, b in zip(w, B, strict=True)) % p
                for i in range(k)
            ]
            y = [c * prod(pow(11 + 7 * j, m, p) for j, m in enumerate(w)) % p]
            for i in range(k - 1):
                y.append(
                    sum(g[d] * y[i - d] for d in range(i + 1)) * pow(i + 1, -1, p) % p
                )
            value = [(x + t) % p for x, t in zip(value, y, strict=True)]
            for j, m in enumerate(w):
                if not m:
                    continue
                for h, v in enumerate([y, *[convolution(y, z, p) for z in B[j][1:]]]):
                    d = j + h * r
                    variations[d] = [
                        (x + m * t) % p for x, t in zip(variations[d], v, strict=True)
                    ]
        return value, variations

    a, x = one(num)
    b, y = one(den)
    assert b[0]
    # Remove the unit 1/b^2 from every column. Its Taylor multiplication is triangular.
    return list(
        zip(
            *[
                [
                    (f - g) % p
                    for f, g in zip(
                        convolution(s, b, p), convolution(t, a, p), strict=True
                    )
                ]
                for s, t in zip(x, y, strict=True)
            ]
        )
    )


def trial(exps, num, den=None):
    if not num:
        return {"predicted": 0, "support": []}
    r = len(exps)
    assert r == len(set(exps)) and min(exps) > 0
    if den is None:
        den = {(0,) * r: 1}
    support = set(num) | set(den)
    base = min(support)
    v = sorted([tuple(a - b for a, b in zip(w, base, strict=True)) for w in support])
    active = sum(any(c) for c in zip(*v))
    witnesses = []
    for p in (1009, 10007):
        h = len(pivot(v, p))
        d = 2 * active + h
        J = sensitivity(exps, num, den, d + 3, p)
        q = pivot(J[:d], p)
        assert len(q) == len(pivot(J, p)) == d, (exps, p, d, len(q))
        witnesses.append([p, q])
    return {
        "predicted": d,
        "scales": exps,
        "modes": active,
        "support": v,
        "differences_rank": h,
        "columns": witnesses,
    }


def archive():
    b = OLD.read_bytes()
    assert sha256(b).hexdigest() == DIGEST
    results = {}
    for s, q in json.loads(b)["inverse_at_two"].items():
        axes = [(i, x) for i, x in enumerate(q["recovered"]) if i and x]
        e = [i for i, _ in axes]
        w = {tuple(int(k == i) for k in e): x for i, x in axes}
        results[s] = trial(e, w)
    return results


def run():
    data = archive()
    assert [
        data[k]["predicted"]
        for k in ("continued_A", "continued_B", "base12", "walsh16")
    ] == [3, 0, 3, 12]
    S = {(0, 0, 1): 1}
    I = {(1, 1, 0): 1}
    A = {(1, 0, 0, 0): 1, (0, 0, 1, 0): 2}
    B = {(0, 1, 0, 0): 2, (0, 0, 0, 1): 1}
    data.update(
        {
            "difference": trial([1, 2, 3], {**S, (1, 1, 0): -1}),
            "ratio": trial([1, 2, 3], S, I),
            "equal_difference": trial([1, 2], {(0, 1): 1, (2, 0): -1}),
            "equal_ratio": trial([1, 2], {(0, 1): 1}, {(2, 0): 1}),
            "archived_pair": trial([1, 2, 4, 5], A, B),
            "square_scales": trial(
                [1, 4, 9], {(1, 0, 0): 1, (0, 1, 0): 1, (0, 0, 1): 1}
            ),
            "constant": trial([3], {(1,): 1}, {(1,): 1}),
        }
    )
    return {"archive": DIGEST, "jets": data}
