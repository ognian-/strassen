from ..thirtytwo.optics import instruments
from ..thirtythree.jets import stream
from itertools import product, combinations
from .common import past


def run(times, inputs):
    columns, fees = instruments()
    cheap = [j for j, (v, _) in enumerate(fees) if v == 8]
    table = past(32, "optics")["optical"]["adaptive"]
    bad = []
    for i in cheap:
        _, y, F, cuts = table[i]
        t = F[0]
        u = next(
            j
            for j in range(len(columns[i]))
            if t != j and all(columns[k][t] == columns[k][j] for k in cheap)
        )
        assert columns[i][u] == columns[i][t] == y
        assert {
            k for k, q in enumerate(columns) if len({q[h] for h in F}) == len(F)
        } == {j for j, z in cuts}
        bad.append([i, y, t, u, len(F), len(cuts)])
    groups = stream()
    collisions = sorted(
        set(
            (i, j)
            for _, g, _ in groups
            for (a, i, d), (b, j, e) in combinations(g, 2)
            if a == b and d != e
        )
    )
    assert len(groups) == 119
    # A predicate of the source ID only. Detect conflicts within an ID.
    bits = [[b for b in range(10) if (i ^ j) >> b & 1] for i, j in collisions]
    reads = next(
        (
            [
                v
                for v in combinations(range(10), k)
                if all(set(v) & set(t) for t in bits)
            ]
            for k in range(11)
            if any(
                all(set(v) & set(t) for t in bits) for v in combinations(range(10), k)
            )
        ),
        [],
    )
    # Two effective regimes, binary loss G for using a wrong class.
    # A change in the physical regime need not change its preferred class.
    histories = [
        t for t in product(range(3), repeat=3) if t[0] != t[1] and t[1] != t[2]
    ]
    from ..thirtytwo.disclosure import coloring

    assert all(i != j for i, j in collisions)
    predicates = coloring(collisions)

    def solve(g, b, c, known):
        # Keep each full trajectory's running loss. Only the terminal
        # adversary chooses a history inside a common transcript.
        def step(old, U, d):
            if d == 3:
                return max(v for _, v in U)
            parts = [[(t, v) for t, v in U if (t[d] == 2) == s] for s in [0, 1]]

            def action(V):
                return min(
                    c * (k != old)
                    + step(k, [(t, v + g * ((t[d] == 2) != k)) for t, v in V], d + 1)
                    for k in [0, 1]
                )

            return min(action(U), b + max(action(V) for V in parts if V))

        if known:
            return max(
                step(int(i == 2), [(t, 0) for t in histories if t[0] == i], 1)
                for i in range(3)
            )
        return min(step(k, [(t, 0) for t in histories], 1) for k in [0, 1])

    phase = [
        [b, c, solve(10, b, c, False), solve(10, b, c, True)]
        for b, c in product([0, 2, 6, 11], repeat=2)
    ]
    return dict(
        cheap=bad,
        expensive=114 - len(cheap),
        predicates=predicates,
        jets=collisions,
        reads=reads,
        phase=phase,
    )
