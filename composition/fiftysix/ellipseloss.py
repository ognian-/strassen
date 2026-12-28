"""Last exits, free marks and disconnected controls on supplied integer patches."""

from collections import Counter
from itertools import pairwise
from math import factorial, gcd, log, pi, prod, sqrt

from ..fortyseven.common import past

ZERO = 2.404825557695773


def radial(rho):
    u = w = 1
    for k in range(1, 21):
        u *= -(ZERO**2) * rho / (4 * k * k)
        w += u
    return w * w


def weights(span):
    amp = {}
    for i in range(-span, span):
        for j in range(-span, span):
            x, y = (i + 0.5) / span, (j + 0.5) / span
            rho = 2 * pi / sqrt(3) * (x * x + y * y - x * y)
            if rho >= 1:
                continue
            amp[i, j] = round(radial(rho) * 10**10)
    return amp


def patch(span, n):
    V = weights(span)
    Z = sum(V.values())
    edges = Counter()
    for b in (0, 1):
        m = (n + b) // 2
        assert m >= len(V)
        q, r = {}, {}
        for a, w in V.items():
            q[a], r[a] = divmod((m - len(V)) * w, Z)
            q[a] += 1
        for a in sorted(V, key=lambda a: (-r[a], a))[: m - sum(q.values())]:
            q[a] += 1
        for (i, j), v in q.items():
            for e in pairwise(((i, j), (i + 1 - b, j + b), (i + 1, j + 1), (i, j))):
                edges[e] += v
    assert sum(edges.values()) == 3 * n
    return edges


def totals(edges):
    dep = Counter()
    arr = Counter()
    for (x, y), w in edges.items():
        dep[x] += w
        arr[y] += w
    assert dep == arr
    return dep


def tree(edges, root):
    v = totals(edges)
    points = sorted(set(v) - {root})
    A = [[v[x] if x == y else -edges[x, y] for y in points] for x in points]
    last = 1
    for i, a in enumerate(A):
        t = a[i]
        if not t:
            return 0
        for b in A[i + 1 :]:
            w = b[i]
            for j in range(i + 1, len(A)):
                b[j] = (b[j] * t - w * a[j]) // last
        last = t
    return last


def marked(edges, root):
    v = totals(edges)
    tau = tree(edges, root)
    assert tau > 0
    M = prod(factorial(k) for k in v.values()) // prod(
        factorial(t) for t in edges.values()
    )
    D = prod(y for x, y in v.items() if x != root)
    based, r = divmod(M * tau, D)
    assert not r
    return tau, M, D, based


def orbit(edges, root):
    v = totals(edges)
    r = v[root]
    _, _, _, B = marked(edges, root)
    counts = Counter(r // gcd(i, r) for i in range(r))
    fixed = B
    for k, j in counts.items():
        if k > 1 and all(a % k == 0 for a in edges.values()):
            e = Counter({x: y // k for x, y in edges.items()})
            fixed += j * marked(e, root)[3]
    assert fixed % r == 0
    return B, fixed // r, fixed > B


def translated(edges, p, q):
    def f(x):
        return (x[0] + q[0] - p[0], x[1] + q[1] - p[1])

    return Counter({(f(x), f(y)): w for (x, y), w in edges.items()})


def record(edges):
    v = totals(edges)
    root = max(v, key=v.get)
    tau, M, D, B = marked(edges, root)
    b, f, repeated = orbit(edges, root)
    assert b == B
    L = sum(v.values())
    q = sqrt(L / log(L))
    H = sum(w * log(3 * w / v[x]) for (x, _), w in edges.items())
    T = log(D) - log(tau)
    J = L * log(3) - log(M) - H
    c = sqrt(pi * ZERO**2 / sqrt(3))
    pred = c * q * (log(L) + log(log(L)) / 2)
    assert abs(L * log(3) - log(B) - H - J - T) < 1e-8
    return [
        L,
        len(v),
        v[root],
        str(tau),
        str(D),
        b.bit_length(),
        f.bit_length(),
        repeated,
        *[
            round(x, 9)
            for x in (H, J, T, T / len(v), log(B) - log(f), (H + J + T - pred) / q)
        ],
    ]


def join(edges):
    v = totals(edges)
    p, q = min(v), max(v)
    loose = edges + translated(edges, p, (q[0] + 1, q[1]))
    assert len(totals(loose)) == 2 * len(v) and tree(loose, q) == 0
    joined = edges + translated(edges, p, q)
    s = totals(joined)
    assert len(s) + 1 == 2 * len(v)
    a, M, _, b = marked(edges, p)
    c, _, _, d = marked(edges, q)
    t, U, _, z = marked(joined, q)
    k = factorial(s[q]) // factorial(v[p]) // factorial(v[q])
    assert (t, U, z) == (a * c, M * M * k, b * d * k)
    L = sum(s.values())
    scale = sqrt(L * log(L))
    return [
        L,
        len(s),
        v[p],
        v[q],
        k,
        0,
        *[round((L * log(3) - log(x)) / scale, 9) for x in (M * M, U, z)],
    ]


def run(times, inputs):
    z = [patch(i, n) for i, n in ((2, 48), (4, 360), (6, 2400), (8, 7600))]
    pairs = [join(e) for e in z[:3]]
    rows = [record(e) for e in z]
    original = patch(2, 22)
    repeats = [
        record(Counter({x: k * y for x, y in original.items()})) for k in (1, 2, 3, 4)
    ]
    u = 1
    theta = 0
    for a in range(1, 10001):
        u *= ((3 * a - 1) * (3 * a - 2)) / (9 * a * a)
        theta += u / (3 * a)
    c = sqrt(pi * ZERO**2 / sqrt(3))
    # Midpoint quadrature after removing the integrable endpoint log.
    w = [radial((i + 0.5) / 10000) for i in range(10000)]
    a = (
        sum(log(v / ((9999.5 - i) / 10000) ** 2) for i, v in enumerate(w)) / 10000
        - 2
        - log(sum(w) / 10000)
    )
    estimate = c * (log(2 * pi) - 1.5 * log(3) - log(c) + a + theta)
    scan = []
    prior = past(55, "motiontraffic")
    for N in sorted(int(v) for v in prior if v.isdigit()):
        obj = prior[str(N)]["disk/2"][2]
        T = obj["losses"][-1]
        R = log(3 * N)
        q = sqrt(3 * N / R)
        scan.append(
            [
                N,
                round(T / obj["sites"], 7),
                round((obj["losses"][0] + T) / q - c * (R + log(R) / 2), 7),
            ]
        )
    return {
        "patches": rows,
        "near": [
            record(patch(i, n)) for i, n in ((4, 44), (6, 253), (8, 1060), (10, 2900))
        ],
        "asymptotic": [round(a, 7), round(estimate, 7), scan],
        "join": pairs,
        "repeats": repeats,
        "partial": round(theta, 10),
    }
