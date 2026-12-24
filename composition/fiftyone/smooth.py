"""Local response ranks as a tie rule on a held family of edits."""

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

        def walk(rank, depth, *, full=full, E=E, L=L, ops=ops, prog=prog):
            x = full
            work = 0
            P = []

            @cache
            def viable(u, d):
                nonlocal work
                if not u or d == 0:
                    return True
                for _, v in E(u):
                    work += 1
                    if viable(v, d - 1):
                        return True
                return False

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
                P.append(i)
            if not x:
                c.replay(prog, P)
            return [work, not x, P]

        out.append(
            [
                j,
                z["cases"][j][1:],
                exact,
                [walk(r, look) for look in (0, 6) for r in (0, -1)],
            ]
        )
        E.cache_clear()
        L.cache_clear()
        V.cache_clear()
    return out
