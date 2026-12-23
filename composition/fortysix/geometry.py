"""Outer boundary boxes exclude all enclosing triangles. Inner chords force equality."""

from fractions import Fraction as F

from ..fortyfive.pilots.verify import boundary, box, chord, cross, inside, screen, xy

S = 10**10


def exclude(poly, limit=1 << 15, end=None, corners=()):
    # For each boundary bin and each next bin use the most generous
    # chord. Nested boundary arcs cut off nested caps of the convex body.
    T = [
        tuple(int(s * S) + i for row in box(p) for i, s in enumerate(row)) for p in poly
    ]
    for end in ([end] if end is not None else []) + list(corners):
        U = [
            tuple(int(s * S) + i for row in box(p) for i, s in enumerate(row))
            for p in end
        ]
        T = [
            tuple((max if i % 2 else min)(x, y) for i, (x, y) in enumerate(zip(a, b)))
            for a, b in zip(T, U)
        ]
    hist = []
    for n in (16, 64, 256, 1024, 4096, 16384, 65536, 262144):
        if n > limit:
            break
        N = 2 * n

        def point(i):
            if i >= n:
                return ((i - n) * n, (2 * n - i) * n, n * n)
            return (n * n - i * i, 2 * i * n, n * n + i * i)

        pts = [point(i) for i in range(N)]

        def ok(i, j):
            x, y, r = pts[(i + 1) % N]
            a, b, s = pts[j % N]
            h = y * s - b * r
            k = a * r - x * s
            v = (x * b - y * a) * S
            return all(
                v + h * (u if h < 0 else w) + k * (p if k < 0 else q) >= 0
                for u, w, p, q in T
            )

        ends = []
        j = 1
        for i in range(N):
            j = max(i + 1, j)
            while j < i + N - 1 and ok(i, j + 1):
                j += 1
            assert not ok(i, i + N)
            ends.append(j)
        assert ends[-1] <= ends[0] + N

        def step(i):
            return i // N * N + ends[i % N]

        survived = [step(step(step(i))) - i - N for i in range(N)]
        hist.append([n, max(survived), sum(h >= 0 for h in survived)])
        if max(survived) < 0:
            break
    return hist


def square(m, n):
    return [(m, 0), (m + n, 0), (m + n, n), (m, n)]


def force(P):
    for i in [0, 2, 1, 3]:
        R = P[i:] + P[:i]
        if (v := inside(*map(box, R[1:] + R[:1]))) > 0:
            return [i, None, None, str(v)]
        a, b, c, d = map(xy, R)
        x, y = a
        choices = []
        for j in range(4097):
            e = boundary(j / 4096)
            u, v = e
            r = (1 - x * x - y * y) / ((u - x) ** 2 + (v - y) ** 2)
            f = x + r * (x - u), y + r * (y - v)
            if min(f) < 0:
                continue
            val = min(
                -cross(a, b, e), -cross(b, c, e), -cross(c, d, f), -cross(d, a, f), *f
            )
            if val > 0:
                choices.append((val, j))
        if choices:
            j = max(choices)[1]
            margin = chord(R, F(j, 16))
            if margin <= 0:
                continue
            return [i, j, None, str(margin)]
    a, b, c, d = P
    for t in (10**5, 10**8):
        R = [a, b, (t, t), d]
        if inside(*map(box, (b, (t, t), d, c))) <= 0:
            continue
        k = screen(R)
        try:
            if (margin := chord(R, k)) > 0:
                return [0, 16 * k, t, str(margin)]
        except AssertionError:
            pass


def expand(P):
    for i in [0, 2, 1, 3]:
        R = P[i:] + P[:i]
        a, b, c, d = map(xy, R)
        x, y = a
        choices = []
        for j in range(4097):
            e = boundary(j / 4096)
            u, v = e
            r = (1 - x * x - y * y) / ((u - x) ** 2 + (v - y) ** 2)
            f = x + r * (x - u), y + r * (y - v)
            if min(*f, -cross(a, b, e), -cross(d, a, f)) <= 0:
                continue
            for k in range(513):
                w = boundary(k / 512)
                g = min(
                    cross(b, w, c),
                    cross(w, d, c),
                    cross(d, b, c),
                    -cross(b, w, e),
                    -cross(w, d, f),
                )
                if g > 0:
                    choices.append((g, j, k))
        if choices:
            g, j, k = max(choices)
            u, v = boundary(F(k, 512))
            t = (int(u * u * 10**10), int(v * v * 10**10))
            if inside(*map(box, (R[1], t, R[3], R[2]))) > 0:
                margin = chord([R[0], R[1], t, R[3]], F(j, 16))
                if margin > 0:
                    return [i, j, t, str(margin)]


def run(times, inputs):
    result = []
    for m in (1, 4, 16):
        forced = []
        for n in range(1, 81):
            P = square(m, n)
            if m == 16 and n >= 34:
                P[0], P[1] = P[1], P[0]
            cert = force(P) or expand(P)
            if not cert:
                break
            forced.append(cert)
        logs = []
        if len(forced) == 80:
            result.append([m, forced, logs])
            continue
        for k in sorted(
            {
                n,
                n + 1,
                n + 3,
                n + 7,
                2 * n,
                4 * n,
                8 * n,
                16 * n,
                32 * n,
                64 * n,
                128 * n,
            }
        ):
            v = exclude(square(m, k), 65536)
            logs.append([k, v])
            if not v[-1][-1]:
                break
        lo, hi = logs[-2][0] if len(logs) > 1 else n - 1, k
        if not v[-1][-1]:
            while lo + 1 < hi:
                j = (lo + hi) // 2
                t = exclude(square(m, j), 65536)
                logs.append([j, t])
                if t[-1][-1]:
                    lo = j
                else:
                    hi = j
        result.append([m, forced, logs])
    return result
