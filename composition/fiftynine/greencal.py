"""Power balls at one threshold. Keep, release and replicate hidden choices."""

import itertools
from fractions import Fraction as F
from math import comb, lcm, log, pi, sqrt
from random import Random

import numpy as np
from scipy.special import betaincinv, sici

from ..fiftyeight.radial import tail

N = 32768
BITS = 24
GRID = 2 ** (-BITS - 1) + 2.0**-26
RISK = 0.01 / 512
SEED = 590903
DESIGNS = [1, 4, 16, 128]
B = 2.5


def kernel(k, m):
    """Even polynomial from its rational Mellin transform by residues."""
    K = []
    for i in range(k + m + 1):
        a = F(2 * i + 1, 2)
        c = a
        for j in range(1, m + 1):
            c *= 1 + a / j
        for j in range(k + m + 1):
            if i != j:
                c *= F(2 * j + 1, 2 * (j - i))
        K.append(c)
    assert sum(2 * c / (2 * i + 1) for i, c in enumerate(K)) == 1
    assert sum(K) == 0
    # Sum all moments j>m by exact division by 1-w^2.
    e = abs(sum(2 * sum(K[: i + 1]) / (2 * i + 1) for i in range(k + m)) - 1)
    # a(v) integrates on squared radii v, coefficients in w = 2v-1.
    g = [F(0)] * (len(K) * 2 - 1)
    for i, c in enumerate(K):
        g[2 * i] += 2 * c * (1 + F(2, 5) * (2 * i + 1))
        if i:
            g[2 * i - 1] += 2 * c * F(2, 5) * (2 * i)
    l2 = sum(
        c * d / (i + j + 1)
        for i, c in enumerate(g)
        for j, d in enumerate(g)
        if (i + j) % 2 == 0
    )
    # Integrate the kernel in monomials of S, including constant.
    z = [F(0)] * (len(g) + 1)
    for i, c in enumerate(K):
        for j in range(2 * i + 2):
            z[j] += -c * comb(2 * i + 1, j) * 2**j * (1 if j % 2 else -1) / (2 * i + 1)
    z[0] += F(1, 2)
    assert z[0] == 1 and sum(z) == 0
    return K, g, e, l2, z


def raw(t):
    x = np.sqrt(0.75 * np.maximum(np.asarray(t), 1e-40))
    si, ci = sici(x)
    return np.exp(
        -3 * (np.euler_gamma + np.log(x) - np.cos(x) * ci + np.sin(x) * (pi / 2 - si))
    )


def transform(t, law):
    if law == "ordinary":
        return (1 + t) ** -3.0
    a = raw(t)
    return a if law == "original" else (a - raw(1 + t)) / (1 - raw(1.0))


def predict(s, law, n=128):
    # y ~ Beta(s/b,2), then x uniform. Coordinatewise increasing
    # after reversing the y axis. Two sums give a deterministic bracket.
    b = B
    x = np.arange(1, n + 1, dtype=float) / (n + 1)
    y = betaincinv(s / b, 2, x)[:, None]
    v = np.expm1(-np.log(y) / b)
    w = np.expm1(np.log1p(x[None, :] * (1 / y - 1)) / b)
    a = transform(v, law)
    c = transform(w, law)
    cross = transform(v + w, law)
    scale = 2 * b * b / (s + b) / (s + 2 * b)
    ans = []
    for weight in (1 - c, 1 - a - c + cross, (1 - a) * (1 - c)):
        low = float(weight.sum() / (n + 1) ** 2)
        # Both zero when x=0 or y=1, both one when y=0 and x>0.
        cap = 1 - transform(v, law)
        if len(ans) == 2:
            cap = cap**2
        if len(ans) == 1:
            cap = 1 - 2 * a + transform(2 * v, law)
        high = low + (n + 1 + float(cap.sum())) / (n + 1) ** 2
        point = (low + high) / 2
        ans.append([scale * z for z in [low, point, high]])
    t = np.arange(1, 8193, dtype=float) / 8193
    r = 1 - transform(np.expm1(-np.log(t) / s), law)
    M = float((r.sum() + 0.5) / 8193)
    p = scale * M
    assert ans[0][0] < p < ans[0][2]
    single = b * M / (s + b)
    return {
        "moment": M,
        "bracket": ans,
        "single": single,
        "apparent": [s * z / (2 * (single - z)) for z in [p, ans[1][1], ans[2][1]]],
        "ratio": [
            ans[1][0] / (p + scale / 16386),
            ans[1][1] / p,
            ans[1][2] / (p - scale / 16386),
        ],
    }


def recall(r):
    # Read a regular variation index only from a partial-lock ratio.
    a, c = 0.0, 1.0
    for _ in range(60):
        z = (a + c) * 0.5
        if 3 + z - 2 ** (1 + z) > r:
            a = z
        else:
            c = z
    x, w = np.polynomial.legendre.leggauss(40)
    return [z, float(0.65**5 * (w * (1 + ((1 + x) / 2) ** (1 / z)) ** B).sum() / 2)]


def interval(k, n=N, eps=0.0):
    return [
        max(0.0, float(betaincinv(k, n - k + 1, RISK / 2)) - eps) if k else 0.0,
        min(1.0, float(betaincinv(k + 1, n - k, 1 - RISK / 2)) + eps) if k < n else 1.0,
    ]


def grid(rng, n=N):
    return (rng.integers(1 << BITS, size=n) + 0.5) * 2**-BITS


def record(t, v, w):
    return np.bincount((v <= t) * 2 + (w <= t), minlength=4).tolist()


def read(c, s, error=0.0):
    p = interval(c[0], eps=GRID + error)
    d = interval(c[1] + c[2], eps=2 * GRID + error)
    return {
        "counts": c,
        "p": p,
        "d": d,
        "b": [s * p[0] / d[1], s * p[1] / d[0] if d[0] else None],
    }


def controls():
    out = []
    for j, (b, d, s) in enumerate([(B, 3, B), (1, 3, 1), (3, 1, 1), (0.75, 2, 1)]):
        rng = np.random.default_rng(SEED + j)
        S = rng.random(N) ** (1 / d)
        V = S * rng.random(N) ** (1 / b)
        W = S * rng.random(N) ** (1 / b)
        F = rng.random(N) ** (1 / d) * rng.random(N) ** (1 / b)
        rows = []
        for r in [s, 3]:
            t = grid(rng) ** (1 / r)
            words = record(t, V, W)
            row = read(words, r)
            h = 2 * b / (2 * b + r) * d / (d + r)
            row.update(
                s=r,
                h=h,
                theta=b / (b + r),
                pred=h * b / (b + r),
                calls_per_kept=2 / h,
                kept_band=interval(words[0], N - words[3]),
                point_reused=record(t, V, V),
                released=record(t, V, F),
            )
            rows.append(row)
        out.append(
            {
                "b": b,
                "d": d,
                "rows": rows,
                "fixed": record(0.5, V, W),
                "fresh": record(0.5, V, F),
            }
        )
    return out


def replica():
    rng = np.random.default_rng(SEED + 15)
    u = grid(rng)
    J = lambda: np.where(rng.integers(3, size=N) == 0, 1, rng.random(N))
    a, c = J(), J()
    x, y = rng.random((2, N)) ** (1 / 3)
    kind = rng.integers(4, size=N)

    def score(B, C):
        doubles = (B > u) & (C > u)
        raw = np.bincount(kind[doubles], minlength=4).tolist()
        mean = 4 * (sum(raw[:2]) - sum(raw[2:])) / N
        return [raw, mean]

    return {
        "passive": record(u, a * x, c * y),
        "released": score(a * x, c * y),
        "true": score(np.where(kind == 1, c, a) * x, np.where(kind == 0, a, c) * y),
        "bound": 8 * sqrt(log(2 / RISK) / (2 * N)) + 4 * GRID,
        "expected": 2 * (2 * 9 / (7 * 4) * (1 / 3 + 1 / 3) - 1 / 3),
    }


def generate(rng, n):
    blocks = []
    for i in range(0, n, 1024):
        k = min(1024, n - i)
        left = np.exp(-np.cumsum(rng.exponential(size=(k, 112)), 1) / 1.5)
        w = np.empty_like(left)
        w[:, 1:] = left[:, :-1] - left[:, 1:]
        w[:, 0] = 1 - left[:, 0]
        Y = rng.exponential(size=w.shape)
        blocks.append(rng.gamma(1.5, size=k) * np.sum(0.75 * w / (Y * Y), axis=1))
    return np.concatenate(blocks)


def pool(rng, law):
    if law == "ordinary":
        return rng.gamma(3, size=(2, N)), 2 * N, N
    x = generate(rng, 2 * N if law == "original" else int(2.4 * N))
    if law == "original":
        return x.reshape(2, N), 2 * N, N
    ok = np.flatnonzero(rng.exponential(size=len(x)) <= x)
    return x[ok[: 2 * N]].reshape(2, N), int(ok[2 * N - 1]) + 1, int(ok[N - 1]) + 1


def trial(rng, law, pop):
    (x, y), two, one = pop
    tailbound = tail(3) * (6 / 7) ** 16
    u, v = rng.random((2, N)) ** (1 / B)
    a, c = rng.exponential(size=(2, N))
    first = x / (x + a)
    second = [first, x / (x + c), y / (y + c)]
    rows = []
    for j, s in enumerate(DESIGNS):
        t = grid(rng) ** (1 / s)
        order = [0, 1, 2]
        Random(SEED + 324 + j + s).shuffle(order)
        errors = 0.0 if law == "ordinary" else 8 * tailbound
        records = [read(record(t, first * u, second[i] * v), s, errors) for i in order]
        guess = sorted(range(3), key=lambda j: -records[j]["counts"][0])
        sorted_p = [records[i]["p"] for i in guess]
        ans = [order[j] for j in guess]
        reverse = None
        if sorted_p[0][0] > 0:
            den = float(records[guess[0]]["counts"][0])
            r = records[guess[1]]["counts"][0] / den
            reverse = [
                r,
                recall(r),
                recall(sorted_p[1][1] / sorted_p[0][0]),
                recall(sorted_p[1][0] / sorted_p[0][1]),
            ]
        rows.append(
            {
                "s": s,
                "records": records,
                "order": order,
                "ranking": ans,
                "separated": [a[0] > z[1] for a, z in itertools.pairwise(sorted_p)],
                "reverse": reverse,
            }
        )
    return {"rows": rows, "proposals": [one, two], "tail": tailbound}


def errors(k, m):
    _, g, e, L, z = kernel(k, m)
    A = len(g) * float(L) ** 0.5
    x = log(2 / RISK)
    sampling = sqrt(float(L) * x / (4 * N))
    grid_error = A * (0.5 / (1 << 14) + 2**-26) + sqrt(float(L)) * (len(g) + 1) / (
        1 << BITS
    )
    trunc = A * tail(3) * (6 / 7) ** 16 * (4 / 3)
    r = float(e) + sampling + grid_error + trunc
    return [
        r,
        k,
        m,
        float(e),
        sampling,
        grid_error,
        trunc,
        float(L),
        A,
        float(sum(map(abs, z)) - 1),
    ]


def menu(g, H=8192):
    Q = [c / (2 * (i + 1)) for i, c in enumerate(g)]
    D = lcm(*(c.denominator for c in Q))
    factors = [int(c * D) * H ** (len(Q) - i - 1) for i, c in enumerate(Q)]

    def G(t):
        a = 0
        for c in reversed(factors):
            a = (a + c) * t
        return a

    v = list(map(G, range(-H, H + 1)))
    A = [b - a for a, b in itertools.pairwise(v)]
    den = D * H ** len(Q)
    assert sum(A) == den
    total = sum(map(abs, A))
    starts = []
    count = 0
    for a in A:
        count += abs(a)
        starts.append(((count << (BITS + 1)) + total) // (2 * total))
    return total / den, np.array(starts), np.array([a >= 0 for a in A])


def price_read(x, params):
    r, k, m = params[:3]
    _, g, _, _, z = kernel(k, m)
    rng = np.random.default_rng(SEED + 20)
    W, cdf, sign = menu(g)
    i = cdf.searchsorted(rng.integers(1 << BITS, size=2 * N), side="right")
    t = (i + 0.5) / len(sign)
    U = rng.random(len(t)) ** (1 / B)
    V = U * x / (x + rng.exponential(size=len(t)))
    result = W * ((V <= t) == sign[i]) - (W - 1) / 2
    loss = float(result.mean())
    Z = 1 - loss
    M = [1.0]
    y = np.arange(1, 65536) / 65536
    for i in range(1, len(z)):
        M.append(float(((1 - raw(np.expm1(-np.log(y) / i))).sum() + 0.5) / 65536))
    return {
        "estimate": loss,
        "Z": Z,
        "price": [1 / min(1, Z + r), 1 / (Z - r)],
        "cost": 2 * N,
        "W": W,
        "positive": int((result > 0).sum()),
        "installed": int(np.count_nonzero(np.diff(cdf, prepend=0))),
        "variance": float(result.var()),
        "exact": 1 - float(raw(1.0)),
        "coefficients": list(map(str, z)),
        "moments": M,
    }


def run(times=None, inputs=None):
    estimates = [errors(k, m) for k in range(1, 10) for m in range(1, 11 - k)]
    price_order = sorted(estimates)
    out = {"prices": price_order, "clocks": []}
    for j, law in enumerate(["original", "selected", "ordinary"]):
        rng = np.random.default_rng(SEED + 10 + j)
        forecasts = [
            predict(s, law, 192 if s <= 128 else 384) for s in DESIGNS + [4096]
        ]
        for r in forecasts:
            r["inverse"] = recall(r["ratio"][1])
        pop = pool(rng, law)
        if not j:
            out["cost_trial"] = price_read(pop[0].ravel(), price_order[0])
        out["clocks"].append(
            {"law": law, "forecasts": forecasts, "trial": trial(rng, law, pop)}
        )
    out.update(controls=controls(), replica=replica())
    return out
