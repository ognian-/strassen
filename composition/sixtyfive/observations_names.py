"""Price alias splitting and pinning against actual paths and false replies."""

from itertools import combinations as choose

from ..sixtyfour.observations_names import menu, past, verify
from ._write import emit


def run():
    T = past(61, "observations_lookup")
    one, two = T["codes"]
    P = sorted(one + two)
    loc = {x: 1 << i for i, x in enumerate(P)}
    rows = past(64, "observations_names")["rows"]
    U = sum(loc[x] for x in {x for *_, r in rows for x in r})
    base = sum(loc[x] for x in two)
    raw = [sum(loc[x] for x in S) for S in choose(P, 5)]

    def code(E):
        return [
            sum(
                (int(bool(t & loc[i])) ^ int(bool(t & loc[j]))) << (15 + k)
                for k, (i, j) in enumerate(E)
            )
            for t in raw
        ]

    result = {}
    classes = {}
    paths = set()
    for r in ("ordinal", "row"):
        V, E = menu(r, rows)
        C = code(E)
        split = {k: V[k] for k in V}
        masks = {k: sum(loc[x] for x in L) for k, L in split.items()}
        graph = [loc[x] for x in P if U & loc[x]]
        for x, y in E:
            a, b = (next(s for s in graph if s & loc[z]) for z in (x, y))
            if a != b:
                graph.remove(a)
                graph.remove(b)
                graph.append(a | b)
        basecode = C[raw.index(base)]
        flips = sorted(
            {(t ^ base) & U for t, b in zip(raw, C, strict=True) if b == basecode}
        )
        assert len(flips) == (48 if r == "ordinal" else 96)
        if r == "row":
            for F in flips:
                for h, q, S, panels in T["upper"]:
                    for k, rule, L, fees in panels:
                        G = {}
                        for j, _, A, B in L:
                            R = [
                                int(x % 858 in loc)
                                + int(k == 3 and bool(loc.get(x % 858, 0) & (F ^ base)))
                                for x in A
                            ]
                            if k == 3 and any(loc.get(x % 858, 0) & F for x in A):
                                R = [3 - t if t else 0 for t in R]
                            assert R == B
                            G[j] = R
                        assert verify(G, S, k, rule) == fees
                        if F or k != 3:
                            continue
                        by = {(a, b, tuple(u)): j for a, b, u, j in rule}

                        def walk(
                            step, i, c, s, u, bad, visits, S=S, by=by, G=G, h=h, q=q
                        ):
                            if not ((c | s) & S and (c | s) & ~S):
                                paths.add(visits)
                                return
                            j = by[c, s, u]
                            row = G[j]
                            actual = row[i]
                            for x in [actual] if bad else range(3):
                                D = sum((v == x) << j0 for j0, v in enumerate(row))
                                step(
                                    step,
                                    i,
                                    c & D,
                                    (c & ~D) | (s & D),
                                    tuple(sorted((*u, j))),
                                    bad or x != actual,
                                    visits + (((h, q, j),) if x else ()),
                                )

                        for i in range(8):
                            walk(walk, i, 255, 0, (), False, ())
        classes[r] = (flips, masks, C, graph)
    for r, (flips, masks, C, graph) in classes.items():
        cost = {}
        for F in flips:
            ids = [j for j, R in masks.items() if R & F]
            m = max(
                sum((j if r == "row" else j[2]) in ids for j in path) for path in paths
            )
            cost[F] = (m, len(ids))
        hist = []
        table = sorted({x | y for x, y in zip(C, raw, strict=True)})
        for k in range(1 << len(graph)):
            fixed = sum(z for j, z in enumerate(graph) if k >> j & 1)
            mask = ~(32767 ^ fixed)
            states = len({v & mask for v in table})
            F = [cost[y] for y in flips if not y & fixed]
            hist.append(
                [
                    (states - 1).bit_length(),
                    max(v[0] for v in F),
                    max(v[1] for v in F),
                    len(F),
                    states,
                    [x for x in P if loc[x] & fixed],
                ]
            )
        pareto = []
        for i, u in enumerate(sorted(hist)):
            if not any(
                all(a <= b for a, b in zip(v[:3], u[:3], strict=True)) for v in pareto
            ):
                pareto.append(u)
        result[r] = [graph, len(flips), len(hist), pareto]
    return {
        "frontiers": result,
        "paths": len(paths),
        "widths": [[j, 4 if j == 3 else 5, 35 + j] for j in range(4)],
    }


if __name__ == "__main__":
    emit(run)
