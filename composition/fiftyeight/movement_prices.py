"""Service after a paid withdrawal and residual price-class indexing."""

from itertools import product
from math import comb

from ..fiftyseven.movement import read


def policy(prices, fee, bar=None, h=9, cap=600):
    import numpy as np

    from ..fiftyseven.calibrate import MS

    # state [number of public expiries left, remaining cash]
    def pay(A, c):
        B = np.full_like(A, 10**16)
        if c <= cap:
            B[:, c:] = A[:, : cap + 1 - c] + MS * c
        return B

    def worst(A, B):
        z = A.copy()
        z[1:] = np.maximum(A[1:], B[:-1])
        return z

    N = np.zeros((3, cap + 1), dtype=np.int64)
    if bar:
        N[:] = -bar[h]
    live = late = N
    for i in reversed(range(h)):
        buy, ask = fee[i]
        stage = [[] for _ in range(3)]
        for m in range(4):
            due = 40 * m.bit_count()

            def options(z, m=m, i=i, buy=buy, ask=ask, due=due):
                more = pay(z, 70)
                tails = [z, z if m & 1 else more, z if m & 2 else more]
                a = [
                    np.minimum.reduce([t + c for t, c in zip(tails, row, strict=True)])
                    for row in prices[i]
                ]
                sight = np.maximum.reduce(a[:3])
                blind = np.minimum(a[3], pay(sight, ask))
                fail = a[3]
                if not i:
                    return [pay(blind, due)], [pay(fail, due)]
                stop = -bar[i] if bar else -(10**16)

                def before(A, B):
                    early = np.maximum(
                        pay(worst(A, B), due + buy), stop + (due + buy) * MS
                    )
                    defer = np.maximum(pay(worst(B, B), due), stop)
                    return [defer, early]

                return before(sight, blind), before(fail, fail)

            normal, loss = options(N)
            stage[0].append(normal)
            if bar:
                prior, _ = options(live)
                post, _ = options(late)
                stage[1].append(prior)
                stage[2].append(
                    [np.maximum(x, y) for x, y in zip(post, loss, strict=True)]
                )
                stage[0].append(loss)

        def optimum(Q):
            return np.minimum.reduce([u for pair in Q for u in pair])

        if bar:
            live = np.maximum(optimum(stage[1]), optimum(stage[0][1::2]))
            late = optimum(stage[2])
            N = optimum(stage[0][::2])
        else:
            N = optimum(stage[0])
    return [int(z[2, -1]) for z in (N, live, late)]


def rates():
    from ..fiftyseven._displaygame import bands, prices
    from ..fiftyseven.calibrate import MS, fit, gain

    V = read("validation", 57)
    T = read("movement", 57)["display"]
    A, B = [V[q]["old"]["runs"] for q in ("a", "b")]
    cal = read("calibrate", 57)
    assert cal["envelopes"] == fit(A)
    fee = [[25 * ((c + 24999999) // 25000000) for c in t[-2:]] for t in A]
    above = [
        [i, j, c - 1000000 * fee[i][j]]
        for i, t in enumerate(B)
        for j, c in enumerate(t[-2:])
        if c > 1000000 * fee[i][j]
    ]
    rows = []
    for group, kind, cap, charge in (
        ("concurrency", "rectangle", 600, T["measured_ms"]),
        ("concurrency", "observed", 570, fee),
        ("both", "observed", 570, fee),
        ("life", "observed", 570, fee),
    ):
        grid = bands(cal, False, group, kind)
        data = prices(grid)
        missed = []
        for i, (r, hull) in enumerate(zip(B, grid, strict=True)):
            x, y = gain(r[1], False)
            low = min(min(z) for z in hull)
            high = max(max(z) for z in hull)
            skew = max(abs(u - v) for u, v in hull)
            if min(x, y) < low or max(x, y) > high or abs(x - y) > skew:
                missed.append(i)
        bar = [0] + [policy(data, charge, None, h, cap)[0] for h in range(1, 10)]
        values = policy(data, charge, bar, 9, cap)
        assert values[0] <= values[1] <= values[2]
        if cap == 600:
            control = next(r for r in T["exit"] if r[:3] == [False, group, True])
            assert values[:2] == [control[4], control[-2]]
        rows.append(
            [group, kind, cap, missed, bar, values, [v <= 5201 * MS for v in values]]
        )
    return {"prepaid": rows, "ceilings": fee, "excess": above}


def address():
    from ..fiftysix.latereward import R

    fresh = []
    native = []
    for path in sorted(R.glob("larch3-A*-B*.*")):
        v = int(path.name.split("-A")[1].split("-")[0])
        if v > 38:
            fresh.append(path.name)
        if v == 32:
            native.extend(
                str(f.relative_to(R)) for f in path.glob("**/prefix-*/native.tsv")
            )
    data = read("latereward")
    sizes = [row["H"] for _, row, *rest in data["cohorts"]]
    hits = [row["gap"] for _, row, *rest in data["cohorts"]]
    assert sum(sizes) == 97 and sum(hits) == 6 and set(hits) == {0, 1}
    weights = [1] + [0] * 6
    for s in sizes:
        for i in range(6, 0, -1):
            weights[i] += weights[i - 1] * s

    def width(t):
        return (t - 1).bit_length()

    point = 1
    for s, h in zip(sizes, hits, strict=True):
        if h:
            point *= s
    whole = comb(97, 6)
    count = comb(11, 6)
    assert point < weights[-1] < whole
    # Uniformly correct for any six marked high positions with at most
    # one per block. Branch on a count of physical cohorts to inspect.
    plans = []
    for mask in product((0, 1), repeat=11):
        u = sum(s * z for s, z in zip(sizes, mask, strict=True))
        hist = [1] + [0] * 6
        for s, z in zip(sizes, mask, strict=True):
            if z:
                continue
            for i in range(6, 0, -1):
                hist[i] += hist[i - 1] * s
        choices = sum(hist[max(0, 6 - sum(mask)) :])
        plans.append((u, width(choices), sum(mask), list(mask)))
    frontier = []
    for row in sorted(plans):
        if not frontier or row[1] < frontier[-1][1]:
            frontier.append(row)
    control = read("movement", 57)["actions"]
    return {
        "fresh": fresh,
        "T32": native,
        "sizes": sizes,
        "hits": hits,
        "counts": [whole, weights[-1], count, point],
        "bits": [width(x) for x in (whole, weights[-1], count, point)],
        "frontier": frontier,
        "archive": list(control),
    }


def run(times, inputs):
    return {"display": rates(), "addresses": address()}
