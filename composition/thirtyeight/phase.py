from ..thirtysix.common import get, past
from itertools import product
from functools import cache


def observe(t, d, cut):
    if cut < 0:
        direction = t[d] > t[d - 1]
        return bool((-cut) >> (t[d] + 3 * direction) & 1)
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
            joint = bounds(
                tuple(
                    -(1 + 2 * x + 16 * y + 32 * z)
                    for x, y, z in product([0, 1], repeat=3)
                    if not (x and y and z)
                )
            )
            table.append([b, c, base, bounds((0, 1, 2)), joint])
        phase.append([masks, S, table])
    return phase
