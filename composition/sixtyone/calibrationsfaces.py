"""LXI. An exact common arrangement for every Fox target and both protections."""

from collections import Counter
from functools import cache
from itertools import combinations

from gmpy2 import mpq as Q

from ..fiftysix.foxhold import hull
from ..fiftythree._fox import bank, dot, primitive, tops
from .calibrations import old, save

U = tuple(j for j in range(36) if j not in {15, 23, 26, 35})
J = sum(1 << j for j in (0, 4, 12, 18, 31))
ALL = sum(1 << j for j in U)


def split(W, F, b):
    # Positive scaling coordinates with D(v) as homogenizer.
    # Record the incident walls at each full cell vertex.
    V = [(F(w), w, z) for w, z in W]
    high = [t for t in V if t[0] > 0]
    low = [t for t in V if t[0] < 0]
    if not high or not low:
        assert high or low
        yield bool(high), W
        return
    cut = [(w, z | b) for s, w, z in V if not s]
    for s, w, z in high:
        for t, u, y in low:
            if (z & y).bit_count() >= 2:
                p = primitive(tuple(s * a - t * d for a, d in zip(u, w, strict=True)))
                cut.append((p, (z & y) | b))
    assert len(cut) >= 3
    for side in (low, high):
        yield side is high, cut + [(w, z) for _, w, z in side]


def prism(D, V, q):
    V = hull(V)
    W = []
    for i, w in enumerate(V):
        b = 1 << (2 + i) | 1 << (2 + (i - 1) % len(V))
        W.append(((*w, 0), b | 1))
        W.append(
            (
                primitive((*(z * q.denominator for z in w), dot(D, w) * q.numerator)),
                b | 2,
            )
        )
    return W


def pieces(q):
    K, A, B = bank()
    for tag, _, D, V in tops():
        assert tag < 0
        W = prism(D, V, q)
        L = [(0, 0, W)]
        b = 1 << (4 + len(V))
        # Crop the mandatory part first. Visit a large reading early.
        for j, t in sorted(enumerate(K + A), key=lambda p: (p[0] >= 18, -abs(p[1][0]))):
            for s in (-1, 1):

                def f(w, t=t, s=s):
                    return s * dot(t, w) - w[3]

                parts = []
                for k, m, X in L:
                    for side, Y in split(X, f, b):
                        if j < 18:
                            if k + side <= 4:
                                parts.append((k + side, m, Y))
                        else:
                            assert k == 4
                            h = m | int(side) << (j - 18)
                            if any(not h & S for S in B):
                                parts.append((k, h, Y))
                L = parts
                b *= 2
        for t in (A[23], A[35]):
            L = [
                (k, m, Y)
                for k, m, X in L
                for _, Y in split(X, lambda w, t=t: dot(t, w), b)
            ]
            b *= 2
        for k, m, X in L:
            v = [u for u, bits in X]
            w = tuple(map(sum, zip(*v, strict=True)))
            assert k == sum(abs(dot(t, w)) > w[3] for t in K) == 4
            assert m == sum(1 << i for i, t in enumerate(A) if abs(dot(t, w)) > w[3])
            assert all(max(abs(dot(t, u)) for t in K) == dot(D, u) for u in v)
            assert all(
                len({dot(t, u) > 0 for u in v if dot(t, u)}) <= 1
                for t in (A[23], A[35])
            )
            idx = next(i for i, S in enumerate(B) if not S & m)
            yield m & ALL, idx, D, v


def hit(masks, r, target):
    # r(m) minimum cardinality to be hit. Keep irredundant constraints.
    W = []
    for m in sorted(set(masks), key=lambda z: (z.bit_count(), z)):
        if not any((t & m) == t and r(t) >= r(m) for t in W):
            W.append(m)

    @cache
    def add(J):
        if J.bit_count() > target:
            return None
        for m in W:
            d = r(m) - (J & m).bit_count()
            if d > 0:
                if d + J.bit_count() > target:
                    return None
                for a in combinations([j for j in U if m & ~J & 1 << j], d):
                    M = add(J | sum(1 << j for j in a))
                    if M is not None:
                        return M
                return None
        return J

    val = add(0)
    return W, None if val is None else [j for j in U if val >> j & 1]


def cover(A, p):
    # A vertex or one interpolation suffices on the actual records.
    for i, w in enumerate(A):
        if all(a <= b for a, b in zip(w, p, strict=True)):
            return [i]
    for i, j in combinations(range(len(A)), 2):
        l, r = 0, 1
        for a, b, v in zip(A[i], A[j], p, strict=True):
            if min(a, b) > v:
                break
            if b > v:
                r = min(r, (v - a) / (b - a))
            if a > v:
                l = max(l, (a - v) / (a - b))
        else:
            if l <= r:
                return [i, j]
    return None


def reduce_cells(A):
    B = dict(enumerate(A))
    for k in list(B):
        if cover([v for j, v in B.items() if j != k], B[k]):
            B.pop(k)
    return list(B)


def project(P, i, j):
    A = bank()[1]
    X = {}
    for k, (_, _, D, W) in enumerate(P):
        if any(abs(dot(A[i], u)) > u[3] for u in W):
            continue
        X[k] = [
            tuple(Q(z, dot(D, u)) for z in (u[3], abs(dot(A[i], u)), abs(dot(A[j], u))))
            for u in W
        ]
    return X


def price(W):
    n = len(W[0])
    best = min((max(w), [j]) for j, w in enumerate(W))
    for i, j in combinations(range(len(W)), 2):
        x, y = W[i], W[j]
        for a, b in combinations(range(n), 2):
            u, v = x[a] - x[b], y[b] - y[a]
            if u * v <= 0:
                continue
            u, v = abs(u), abs(v)
            val = max(v * g + u * h for g, h in zip(x, y, strict=True)) / (u + v)
            best = min(best, (val, [i, j, a, b]))
    if n == 3:
        for I in combinations(range(len(W)), 3):
            X = [W[i] for i in I]
            t = [a - b for a, b, c in X]
            u = [a - c for a, b, c in X]
            w = [t[i - 2] * u[i - 1] - t[i - 1] * u[i - 2] for i in range(3)]
            if min(w) > 0 or max(w) < 0:
                val = sum(h * g[0] for h, g in zip(w, X, strict=True)) / sum(w)
                best = min(best, (val, [*I, 0, 1]))
    return best


def panel(P, i, j, past):
    X = project(P, i, j)
    # The entire sufficient set has four paid ordinary positions.
    F = sum(1 << j for j in (4, 12, 18, 29))
    weak = [k for k in X if P[k][0].bit_count() <= 1]
    mixed = [
        k for k in X if P[k][0].bit_count() == 2 and all(u[2] <= u[0] for u in X[k])
    ]
    W = {k: [u[: (2 if k in weak else 3)] for u in X[k]] for k in weak + mixed}
    extra = []
    for k, w in X.items():
        m = P[k][0]
        if m.bit_count() <= 1:
            continue
        r = (m & F).bit_count()
        dim = 2 if r <= 1 else 3
        if (
            r >= 3
            or (r == 2 and any(t[2] > t[0] for t in w))
            or (r == 2 and k in mixed)
        ):
            continue
        for l, V in W.items():
            n = len(V[0])
            if n > dim:
                continue
            H = [cover(V, p[:n]) for p in w]
            if all(H):
                extra.append([k, l, H])
                break
        else:
            raise AssertionError((k, m, r))
    retained = {}
    for k, V in W.items():
        # A stronger optional simplification, without deleting equal twins cyclically.
        n = len(V[0])
        if any(
            all(cover(A, p[: len(A[0])]) for p in V)
            for A in retained.values()
            if len(A[0]) <= n
        ):
            continue
        kept = reduce_cells(V)
        retained[k] = [V[h] for h in kept]
    V = {
        k: [
            X[k].index(u if len(u) == 3 else next(t for t in X[k] if t[:2] == u))
            for u in v
        ]
        for k, v in retained.items()
    }
    J = next(d for d in past["arcs"] if d["a"] == i)
    C = Q(past["ceiling"]["q"])

    def pay(a, b):
        args = [(C, -1, []), (1 / (a * Q(J["M"])), -2, [])]
        N = next(Q(s) / a + Q(t) for l, r, s, t, _ in J["N"] if Q(l) <= 1 / a <= Q(r))
        args.append((1 / (b * N), -3, []))
        for k, A in retained.items():
            H = [(u, a * v, b * w[0]) if w else (u, a * v) for u, v, *w in A]
            if any(min(c) >= min(args)[0] for c in zip(*H, strict=True)):
                continue
            v, g = price(H)
            args.append((v, k, g))
        return min(args)

    test = []
    forced = []
    controls = [
        ("1", "1"),
        ("21/20", "1"),
        ("263/250", "1"),
        ("1001/1000", "11/10"),
        ("6/5", "11/10"),
        ("3", "1"),
        ("10", "1"),
        ("20", "1"),
        ("40", "1"),
        ("1", "180"),
    ]
    for a, b in controls:
        v, k, g = pay(Q(a), Q(b))
        test.append([a, b, k, g, int(v * 10**14)])
        if (i, a, b) in {(23, "1", "1"), (35, "263/250", "1")}:
            for t in (18, 16):
                if t not in X:
                    continue
                q0, n = min(
                    (max(x, Q(a) * y, Q(b) * z), l) for l, (x, y, z) in enumerate(X[t])
                )
                if q0 < v:
                    forced.append(
                        [
                            a,
                            b,
                            t,
                            n,
                            P[t][1],
                            [k for k in U if P[t][0] >> k & 1],
                            int(q0 * 10**14),
                            int(v * 10**14),
                        ]
                    )
                    print("forced", forced[-1], flush=True)
        print(i, a, b, k, g, float(v), flush=True)
        if i == 23 and a == "1001/1000":
            assert v == Q(old(58, "calibrations_fox")["price"])
    return {
        "forced": forced,
        "weak": weak,
        "mixed": mixed,
        "retained": V,
        "dominance": extra,
        "test": test,
    }


def run():
    past = old(60, "calibrationsgain")
    q = Q(past["ceiling"]["q"])
    P = list(pieces(q))
    hist = Counter(m for m, _, _, _ in P)
    R = []
    for h in range(1, 4):
        r = lambda m, h=h: min(h, m.bit_count())
        W, V = hit(hist, r, 5)
        R.append([h, W, V])
    return {
        "masks": sorted(hist.items()),
        "control": R,
        "faces": [[m, idx, len(W)] for m, idx, D, W in P],
        "x23": panel(P, 23, 35, past),
        "x35": panel(P, 35, 23, past),
    }


if __name__ == "__main__":
    save(run())
