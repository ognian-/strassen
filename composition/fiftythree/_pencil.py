"""Continuum of clocks under a common change to the eighth indexed row."""

from itertools import combinations, pairwise

from ..fiftytwo.clocks import (
    H0,
    H,
    J,
    R,
    angular,
    cell,
    height,
    interval,
    minimal,
    orders,
    poly,
    signs,
)


def shift(L, den, v):
    # v from -1 to 1. Keep the same homogeneous scale throughout.
    return [
        (x * den, y * den, z * (den + v * (i == 8))) for i, (x, y, z) in enumerate(L)
    ]


def active(L, fixed):
    S = tuple(zip(*(signs(t, fixed) for t in L)))

    def coords(rows):
        for x, y, z, t in rows[::2]:
            yield x * H.denominator
            yield x * H.denominator + H.numerator * y
            yield x * H.denominator + H.numerator * (y + z)

    floor = sorted(min(coords(f)) for f in S)[-5]
    assert floor > 0
    return [f for f in S if max(coords(f)) >= floor]


def events(S):
    for first, second in combinations(S, 2):
        a = second[0][0] - first[0][0]
        s = 1 if a >= 0 else -1
        e = tuple(
            (a * s, s * (y - r), s * (z - t))
            for (_, y, z, _), (_, r, t, _) in zip(first, second)
        )
        dirs = [u for _, y, z in e for u in (y, y + z)]
        if not a:
            assert max(dirs) <= 0 or min(dirs) >= 0
            continue

        def gap(q, a=a):
            return abs(a) * H.denominator - q * H.numerator

        if gap(max(dirs)) >= 0:
            continue
        assert gap(min(dirs)) <= 0
        yield e


def bernstein(vals):
    # Degrees <=(2,2), in the slope u and perturbation (v+1)/2.
    # vals has three monomial coefficient arrays at v=-1,0,1.
    left, _mid, right = vals
    V = (
        tuple(2 * x for x in left),
        tuple(4 * y - x - z for x, y, z in zip(*vals)),
        tuple(2 * x for x in right),
    )
    return [(2 * a, 2 * a + b, 2 * (a + b + c)) for a, b, c in V]


def inspect(L, j, den):
    jobs = [shift(L, den, v) for v in (-1, 0, 1)]
    F, G = active(jobs, False), active(jobs, True)
    P = sorted(
        [
            ((0, 1, 0),) * 3,
            ((H.numerator, H.denominator, 0),) * 3,
            *events(F),
            *events(G),
        ],
        key=lambda p: height(p[1], R(1, 2)),
    )
    f = [u[1] for u in F]
    g = [u[1] for u in G]
    count = 0
    exceptional = []
    for l, r in pairwise(P):
        diffs = [
            height(y, b) - height(x, b) for x, y in zip(l[::2], r[::2]) for b in (0, 1)
        ]
        assert min(diffs) >= 0, (j, "cross", float(min(diffs)))
        if not max(diffs):
            continue
        count += 1
        tags = [a[-1] for a in cell(f, g, l[1], r[1])]
        rows = list(
            zip(
                *(
                    next(t for t in S if t[0][-1] == i)
                    for S, i in zip([F, F, G, G], tags)
                )
            )
        )
        for k in range(3):

            def form(t, l, r, k=k):
                if k == 1:
                    return tuple(a + b for a, b in zip(poly(t, l, r), poly(t, r, l)))
                x = l if k == 0 else r
                return poly(t, x, x)

            coeff = [form(a, b, c) for a, b, c in zip(rows, l, r)]
            test = bernstein(coeff)
            if not any(map(any, test)):
                assert k == 0 and l[0][0] == 0
            elif max(map(max, test)) <= 0:
                assert any(test[0]) and any(test[2])
            else:
                assert k != 1, (j, "middle", tags)
                z = l if k == 0 else r
                assert z[0] == z[1] == z[2]
                which = height(z[0], 0) != J
                if which:
                    assert tags[0] in [(9, -1), (10, -1)] and tags[1:] == [
                        (8, 1),
                        (1, 1),
                        (9, 1),
                    ]
                    v = coeff
                else:
                    assert tags == [(12, 1), (8, 1), (1, 1), (9, 1)]
                    v = [angular(t) for t in rows]
                assert all(a + c == 2 * b for a, b, c in zip(*v))
                assert max(t[-1][0] for t in rows[1]) <= 12
                low, high = interval(48242613), interval(48242625)
                for data in jobs[::2]:
                    if which:
                        assert all(
                            z[0][1] + z[0][2] * s > 0 and 0 < height(z[0], s) < H0
                            for s in (low, high)
                        )
                        dom = [(z[0], s) for s in (low, high)]
                    else:
                        dom = [
                            ((h.numerator, h.denominator, 0), s)
                            for s in (low, high)
                            for h in (H0, J)
                        ]
                    orders(data, tags, dom)
                exceptional.append((int(which), minimal(sum(v, ())), tags, z[0]))
    return count, exceptional
