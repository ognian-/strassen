from ..thirtythree.optics import instruments
from ..thirtysix.common import get, past
from collections import Counter
from itertools import product
from functools import cache


def observe(t, d, cut):
    if cut == 0:
        if d == 1:
            return t[1] > t[0]
        return (t[2] > t[1]) != (t[1] > t[0])
    return t[d] >= cut


def game(loss, b, c, known, thresholds=(2,)):
    histories = [
        t for t in product(range(3), repeat=3) if t[0] != t[1] and t[1] != t[2]
    ]

    @cache
    def step(old, U, d):
        if d == 3:
            return max(v for _, v in U)

        def action(V):
            return min(
                c * (k != old) + step(k, tuple((t, v + q[t[d]]) for t, v in V), d + 1)
                for k, q in enumerate(loss)
            )

        return min(
            action(U),
            *(
                b
                + max(
                    action(V)
                    for s in (0, 1)
                    if (V := tuple((t, v) for t, v in U if observe(t, d, cut) == s))
                )
                for cut in thresholds
            ),
        )

    if known:
        return max(
            min(
                step(k, tuple((t, 0) for t in histories if t[0] == i), 1)
                for k, q in enumerate(loss)
                if q[i] == min(x[i] for x in loss)
            )
            for i in range(3)
        )
    return min(step(k, tuple((t, 0) for t in histories), 1) for k in range(len(loss)))


def run(times, inputs):
    binary = past(34, "optics")["phase"]
    assert all(
        [game([(0, 0, 10), (10, 10, 0)], b, c, k, (1, 2)) for k in (0, 1)] == r
        for b, c, *r in binary
    )
    phase = []
    for masks, S, loss, results in get("optics")["phase"]:
        table = []
        for b, c, base in results:

            def bounds(cuts):
                return [
                    [
                        game(
                            [tuple(v[j] for v in row) for row in loss],
                            b * S,
                            c * S,
                            k,
                            cuts,
                        )
                        for k in (False, True)
                    ]
                    for j in (0, 1)
                ]

            assert base == bounds((2,))
            table.append(
                [b, c, bounds((1,)), bounds((1, 2)), bounds((0,)), bounds((0, 1, 2))]
            )
        phase.append([masks, S, table])
    qs, prices = instruments()
    a, b = sorted(past(32, "optics")["optical"]["pair"], key=lambda j: -prices[j][0])
    decoder = {v: i for i, v in enumerate(zip(qs[a], qs[b]))}
    assert [prices[x][0] for x in (a, b)] == [9, 8] and len(decoder) == len(qs[a])
    rectangle = (1286, 1278, 1500, 1424)
    seen = Counter()
    for q, (cost, _) in zip(qs, prices):
        u, v, w, z = [q[t] for t in rectangle]
        assert u == v and w == z or cost == 9 and u == w and v == z
        seen[
            cost, "constant" if u == v == w == z else "expensive" if u != v else "cheap"
        ] += 1
    # In a block with m lies remaining, stop at the first m+1
    # copies of the same symbol. All other replies have spent a lie.
    assert len(set(zip(qs[a], qs[b]))) == 2556
    logs = []
    for e in range(7):
        for f in range(7):
            cases = [
                [9 * (e + 1 + i + f) + 8 * (e - i + 1 + j), i, j]
                for i in range(e + 1)
                for j in range(e - i + 1)
            ]
            assert max(cases)[0] == 25 * e + 17 + 9 * f
            logs.append([e, f, max(cases)])
    return dict(
        phase=phase, rectangle=rectangle, types=sorted(seen.items()), upper=logs
    )
