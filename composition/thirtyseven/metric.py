"""Noise envelopes from convexity. Interval transport along closed mass walks."""

from functools import cache


def run(times, inputs, perturb=True):
    from mpmath import iv as I

    I.dps = 26
    sqrt = I.sqrt

    identity = [[I.mpf(int(i == j)) for j in range(3)] for i in range(3)]

    def mul(a, b):
        return [[sum(x * y for x, y in zip(r, c)) for c in zip(*b)] for r in a]

    @cache
    def step(m, i):
        def mass(v):
            return I.mpf(v) / 2 + (I.mpf([-1, 1]) / 10**6 if perturb else 0)

        x = [sqrt(mass(v)) for v in m]
        h = sqrt(sum(mass(v) for j, v in enumerate(m) if j != i))
        a, b = x[i], sqrt(mass(m[i] + 2))
        N = 512
        d = (b - a) / N
        theta = (
            sum(
                (1 if j in [0, N] else 2 + 2 * (j % 2))
                * h
                / (1 + sqrt(1 + h * h + (a + j * d) ** 2))
                for j in range(N + 1)
            )
            * d
            / 3
        )
        theta += I.mpf([-1, 1]) * 1152 / (180 * N**4)
        K = [
            [(x[r] * (s == i) - x[s] * (r == i)) / h for s in range(3)]
            for r in range(3)
        ]
        P = mul(K, K)
        return [
            [
                identity[r][s] + I.sin(theta) * K[r][s] + (1 - I.cos(theta)) * P[r][s]
                for s in range(3)
            ]
            for r in range(3)
        ]

    def loop(w):
        R = identity
        m = [1, 3, 5]
        for j in w:
            i = abs(j) - 1
            if j < 0:
                m[i] -= 2
            Q = step(tuple(m), i)
            R = mul(Q if j > 0 else list(zip(*Q)), R)
            if j > 0:
                m[i] += 2
        assert m == [1, 3, 5]
        return R

    def gap(A, B):
        v = [abs(x - y) for a, b in zip(A, B) for x, y in zip(a, b)]
        return str(I.mpf([max(t.a for t in v), max(t.b for t in v)]))

    def frame(seq, m):
        R = identity
        m = list(m)
        for i in seq:
            R = mul(step(tuple(m), i), R)
            m[i] += 2
        return R

    def swap(first, last):
        return mul(last, list(zip(*first)))

    from ..thirtysix.links import run as controls

    out = []
    for case in controls(times, inputs):
        for n, (prefix, ops, blocks) in enumerate(case["cycles"], 3):
            # Two independent swaps in the square share a mass coordinate.
            axes = dict(zip(ops, [0, 1, 2, 1]))
            start = [1, 3, 5]
            frames = {
                tuple(order): frame([axes[x] for x in order], start) for order in blocks
            }
            walk = [tuple(ops)]
            total = local = identity
            edges = []
            for j in [0, 1, 0, 1, 0, 1] if n == 3 else [0, 2, 0, 2]:
                a = walk[-1]
                b = a[:j] + (a[j + 1], a[j]) + a[j + 2 :]
                walk.append(b)
                T = swap(frames[a], frames[b])
                reverse = swap(frames[b], frames[a])
                total = mul(T, total)
                m = start[:]
                for h in a[:j]:
                    m[axes[h]] += 2
                U = swap(
                    frame([axes[h] for h in a[j : j + 2]], m),
                    frame([axes[h] for h in b[j : j + 2]], m),
                )
                local = mul(U, local)
                edges.append([j, gap(mul(reverse, T), identity), gap(T, U)])
            assert set(walk) == frames.keys() and walk[0] == walk[-1]
            out.append(
                [prefix, walk, edges, gap(total, identity), gap(local, identity)]
            )
    return out
