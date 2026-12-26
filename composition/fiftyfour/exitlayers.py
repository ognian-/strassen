"""An all-price state count for the two-way crossing at zero fees and tolls."""

from ..fortyseven.common import get
from ._licenses import OFFERS, N, classes, panel
from .legprices import one_cost


def check(R, records):
    B = OFFERS[R.mode]["escape"]
    Z = classes(R, B)
    valid, L, left, right = one_cost(R, B)
    D = L + (Z > 0)
    assert Z.max() == 2 and D[valid].min() == 0 and D[valid].max() == 5
    k = R.kind[:N]
    assert not Z[k == 2].any() and not Z[:, :N][:, k == 2].any()
    assert not Z[left].max() > 1 and set(map(int, Z[right])) == {0, 2}
    assert not Z[valid & ~(left | right)].any() and not D[valid & ~(left | right)].any()
    # Padding of either order costs zero detour and does not change
    # flags. We can cross for free or force either strict flag by itself.
    assert not D[Z > 0].any()
    assert (Z[:, :N] == 1).any() and (Z[:, :N] == 2).any()
    for rec in (records["unit"], records["zero"]):
        z, *w = rec
        if w[-1] != w[0]:
            w.append(w[0])
        assert all(k[x] != 2 for x in w) and k[w[0]] == 0 and 1 in [k[x] for x in w]
        from itertools import pairwise

        assert sum(int(D[e]) for e in pairwise(w)) == z and not any(
            Z[e] for e in pairwise(w)
        )
    # F is the support of strictly saving single licenses already seen.
    flags = [Z | f for f in range(4)]
    base = [len(set(map(bytes, T))) for T in flags]

    def layer(r, inventory, start, between=False):
        # A nonnegative budget can be tested at equality if inventory
        # must also be reported. Otherwise strict improvement is needed.
        cap = r + inventory
        assert cap > 0
        counts = []
        for f, T in enumerate(flags):
            if start and f or f == 3 and not inventory:
                continue
            rows = set()
            for u in range(N):
                if k[u] == 2 or start and k[u] != 0:
                    continue
                target = int(T[u, N])
                if start:
                    end = (0, inventory)
                else:
                    new = 3 if D[u, N] < r + between else target
                    end = new, int(inventory and new == 3 and D[u, N] <= r)
                clipped = D[u, :N].clip(max=cap)
                if not inventory:
                    clipped[T[u, :N] == 3] = 0
                rows.add((bytes(T[u, :N]), bytes(clipped), end))
            counts.append(len(rows))
        return counts

    data = []
    for inv in (0, 1):
        coefficients = [
            [r, layer(r, inv, True), layer(r, inv, False)] for r in range(1 - inv, 8)
        ]
        assert all(a[1:] == coefficients[-1][1:] for a in coefficients if a[0] >= 6)
        values = []
        for p in range(13):
            m = sum(base)
            if p + inv:
                m += sum(layer(p, inv, True))
                m += sum(sum(layer(r, inv, False)) for r in range(1 - inv, p + 1))
            assert m == records["checks"][p][-1][inv][-1], (
                R.mode,
                inv,
                p,
                m,
                records["checks"][p][-1][inv][-1],
            )
            values.append(m)
        slope = sum(coefficients[-1][-1])
        cut = next(
            j
            for j in range(7)
            if all(
                b - a == slope
                for a, b in zip(values[j:-1], values[j + 1 :], strict=True)
            )
        )
        const = values[cut] - slope * cut
        data.append(
            {"rows": coefficients, "small": values, "linear": [cut, slope, const]}
        )
    # Between integer stock prices, the strict and weak thresholds
    # now coincide. Add a half tick, using doubled integer money.
    from .exitmeter import machine

    half = []
    for p in range(8):
        m = sum(base) + sum(layer(p, 1, True, True))
        m += sum(sum(layer(r, 1, False, True)) for r in range(p + 1))
        if p in (0, 1, 3):
            traces = machine(R, B, (2, 0, 0, 0, 0, 2 * p + 1))[2]
            assert m == traces[1][-1] and data[0]["small"][p + 1] == traces[0][-1]
        half.append(m)
    assert half[-1] - half[-2] == data[1]["linear"][1]
    return {"base": base, "counts": data, "between": half}


def run(times, inputs):
    result = get("exitmeter", inputs)
    return [check(panel(i), z) for i, z in enumerate(result)]
