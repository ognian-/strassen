"""Suffix transport on cycles and shortest legal reload bridges."""

from functools import cache


def run(times, inputs, perturb=True, primitive=None, routes_input=None):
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
        if primitive:
            theta = primitive(I, h, b) - primitive(I, h, a)
        else:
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
            total = local = corrected = identity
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
                for x in a[j : j + 2]:
                    m[axes[x]] += 2
                S = frame([axes[x] for x in a[j + 2 :]], m)
                W = mul(mul(S, U), list(zip(*S)))
                corrected = mul(W, corrected)
                edges.append(
                    [
                        j,
                        gap(mul(reverse, T), identity),
                        gap(T, U),
                        gap(T, W),
                        len(a[j + 2 :]),
                    ]
                )
            assert set(walk) == frames.keys() and walk[0] == walk[-1]
            out.append(
                [
                    prefix,
                    walk,
                    edges,
                    gap(total, identity),
                    gap(local, identity),
                    gap(corrected, identity),
                ]
            )
    # A redating is an adjacent move of symbol zero. For a coupled move
    # use the maximal changed block and charge its whole common suffix.
    from .common import get

    trials = []
    for _, _, _, routes, _ in (
        routes_input
        if routes_input is not None
        else get("links", inputs)["graphs"][0][0]
    ):
        prior = None
        for size, path in routes:
            start = [1, 3, 5]
            words = [ops[:d] + [0] + ops[d:] for _, ops, d in path]
            axes = {x: i % 3 for i, x in enumerate(sorted(words[0]))}

            def f(w, m):
                return frame([axes[x] for x in w], m)

            walk = identity
            log = []
            for a, b in zip(words, words[1:]):
                diff = [k for k in range(len(a)) if a[k] != b[k]]
                if not diff:
                    log.append([0, 0])
                    continue
                i, j = min(diff), max(diff) + 1
                m = start[:]
                for x in a[:i]:
                    m[axes[x]] += 2
                U = swap(f(a[i:j], m), f(b[i:j], m))
                for x in a[i:j]:
                    m[axes[x]] += 2
                S = f(a[j:], m)
                W = mul(mul(S, U), list(zip(*S)))
                T = swap(f(a, start), f(b, start))
                log.append([j - i, len(a) - j, gap(T, U), gap(T, W)])
                walk = mul(W, walk)
            end = swap(f(words[0], start), f(words[-1], start))
            if prior:
                assert prior[0] == [words[0], words[-1]]
            trials.append([log, gap(end, walk), gap(prior[1], walk) if prior else None])
            prior = ([words[0], words[-1]], walk)
    return dict(cycles=out, bridges=trials)
