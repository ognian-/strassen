"""Test simultaneous realizability without a support cap."""

from .transport import t, systems as prepare


def run(times, inputs):
    def audit(groups):
        menus, _ = prepare(groups)
        from ..twentyfive.transport import solve

        systems = []
        for row in menus:
            table = {}
            for i, (code, tests) in enumerate(row):
                for h, qs in enumerate(tests):
                    if qs == [0]:
                        continue
                    for keep, eq in qs:
                        table.setdefault(tuple(sorted(set(eq))), [i, h, keep])
            systems.append(table)
        pairs = []
        for A, loc in systems[0].items():
            for B, pos in systems[1].items():
                q = solve(A + B)
                if q is None:
                    continue
                assert q[0]
                pairs.append([loc, pos, q, list(A), list(B)])
        return dict(
            sizes=list(map(len, systems)),
            compatible=pairs,
            equations=[list(table) for table in systems],
        )

    return t.run(times, inputs, audit)
