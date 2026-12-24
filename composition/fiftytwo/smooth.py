"""Diagnose lost completion at the first viable move to a dead end."""

from functools import cache

from ..fortysix.common import get
from ..fortysix.compiler import c, graph, plan


def run(times, inputs):
    z = get("third")
    out = []
    for j in (19, 20, 33, 72, 131, 412, 511, 632, 723, 817, 972, 1113, 1281):
        prog = plan(z["cases"][j][1:])
        G = graph(prog)
        full, L, E, V = G
        exact = V(full)

        from ..fortysix.compiler import model
        from ..geometry import basis

        ops = model(prog, 0)[0]

        @cache
        def can(x, E=E):
            return not x or any(can(y) for _, y in E(x))

        assert can(full) == (exact[2] < 999)

        def walk(
            rank, depth, extra=0, *, full=full, E=E, L=L, ops=ops, prog=prog, can=can
        ):
            x = full
            work = 0
            P = []

            @cache
            def viable(u, remaining):
                nonlocal work
                if not u or remaining == 0:
                    return True
                for _, v in E(u):
                    work += 1
                    if viable(v, remaining - 1):
                        return True
                return False

            issue = None if can(full) else [-1, None, "infeasible", [], []]
            tied = 0
            while x:
                options = []
                for i, y in E(x):
                    work += 1
                    if not viable(y, depth):
                        continue
                    options.append(
                        (len(L(y)), -sum(k == 1 for k in L(y).values()), i, y)
                    )
                if not options:
                    break
                light = min(a[0] for a in options)
                choices = [a for a in options if a[0] == light]
                eligible = len(choices) > 1
                if extra and eligible:
                    tied += 1
                    keep = [q for q in choices if viable(q[-1], depth + extra)]
                    if keep:
                        choices = keep
                parent = x
                if (
                    rank
                    and len(choices) > 1
                    and sum(bool(E(a[-1])) for a in choices) > 1
                ):
                    work += len(choices)

                    def score(a):
                        nonlocal work
                        child = E(a[-1])
                        work += len(child)
                        return rank * len(basis([ops[i] for i, _ in child])), a

                    _, _, i, x = min(choices, key=score)
                else:
                    _, _, i, x = min(choices)
                if can(parent) and not can(x):
                    assert issue is None
                    tie = [q[2] for q in options if q[0] == light and can(q[-1])]
                    deeper = [q[2] for q in options if can(q[-1])]
                    assert deeper
                    issue = [len(P), i, "tie" if tie else "horizon", tie, deeper]
                P.append(i)
            if not x:
                c.replay(prog, P)
            assert bool(x) == bool(issue)
            return [work, not x, P, issue, tied]

        out.append(
            [
                j,
                z["cases"][j][1:],
                exact,
                [walk(r, 6, e) for e in (0, 4, 12, 70) for r in (0, -1)]
                + [walk(0, d) for d in (10, 18)],
            ]
        )
        E.cache_clear()
        L.cache_clear()
        V.cache_clear()
    from .common import old

    for z, b in zip(out, old("smooth"), strict=True):
        assert [x[:3] for x in z[3][:2]] == b[3][2:]
    return out
