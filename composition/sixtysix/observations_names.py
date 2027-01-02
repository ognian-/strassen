"""Preserve terminal decisions, retaining the thirteen physical programs."""

from collections import Counter
from itertools import combinations as choose

from ..sixtyfour.observations_names import menu, past, verify
from ._write import emit


def local(S, rule, L):
    by = {(c, s, tuple(u)): j for c, s, u, j in rule}
    J = [j for j, *_ in L]
    G = {j: B for j, _, _, B in L}
    W = {j: 1 << i for i, j in enumerate(J)}
    patterns = []
    for i in range(8):
        H = sum(W[j] for j in J if G[j][i])
        trial = {}
        for F in range(1 << len(J)):
            if F & ~H:
                continue
            visits = set()

            def visit(step, c, s, u, bad, V, i=i, F=F, visits=visits):
                if not (c | s):
                    return False
                if not ((c | s) & S and (c | s) & ~S):
                    visits.add(V)
                    return bool(S >> i & 1) == bool((c | s) & S)
                j = by[c, s, u]
                row = G[j]
                y = 3 - row[i] if F & W[j] else row[i]
                for x in [y] if bad else range(3):
                    D = sum((v == x) << r for r, v in enumerate(row))
                    if not step(
                        step,
                        c & D,
                        (c & ~D) | (s & D),
                        tuple(sorted((*u, j))),
                        bad or y != x,
                        V | (W[j] if x else 0),
                    ):
                        return False
                return True

            if visit(visit, 255, 0, (), False, 0):
                trial[F] = visits
        patterns.append([H, trial])
    good = {}
    for F in range(1 << len(J)):
        if all(H & F in trial for H, trial in patterns):
            good[F] = set().union(*(trial[H & F] for H, trial in patterns))
    assert 0 in good
    return J, good


def run():
    T = past(61, "observations_lookup")
    data = []
    for h, q, S, panels in T["upper"]:
        for k, rule, L, fees in panels:
            assert verify({j: B for j, _, _, B in L}, S, k, rule) == fees
            if k == 3:
                J, good = local(S, rule, L)
                data.append(([(h, q, j) for j in J], good))
    one, two = T["codes"]
    P = sorted(one + two)
    loc = {x: 1 << i for i, x in enumerate(P)}
    base = sum(loc[x] for x in two)
    raw = [sum(loc[x] for x in t) for t in choose(P, 5)]
    rows = past(64, "observations_names")["rows"]
    summary = {}
    for label in ("ordinal", "row"):
        V, E = menu(label, rows)

        def name(x, label=label):
            return x if label == "row" else x[2]

        masks = {x: sum(loc[y] for y in V[name(x)]) for J, _ in data for x in J}
        use = sum(loc[x] for x in set().union(*map(set, V.values())))
        components = [loc[x] for x in P if loc[x] & use]
        for x, y in E:
            a, b = (next(w for w in components if loc[z] & w) for z in [x, y])
            if a != b:
                components.remove(a)
                components.remove(b)
                components.append(a | b)

        def code(t, E=E):
            return sum(
                (bool(t & loc[i]) ^ bool(t & loc[j])) << l for l, (i, j) in enumerate(E)
            )

        C = [(t, code(t)) for t in raw]
        flips = sorted({use & (t ^ base) for t, c in C if c == code(base)})
        shared = sorted(
            {
                x
                for x, c in Counter(name(y) for J, _ in data for y in J).items()
                if c > 1
            }
        )
        choices = {}
        for F in flips:
            rows0 = []
            for J, good in data:
                X = sum(bool(masks[x] & F) << i for i, x in enumerate(J))
                opts = []
                for d, visits in good.items():
                    j = X ^ d
                    k = max((v & j).bit_count() for v in visits)
                    blocked = s = I = A = 0
                    for i, x in enumerate(J):
                        if name(x) in shared:
                            v = 1 << shared.index(name(x))
                            I |= v
                            if j >> i & 1:
                                A |= v
                        elif j >> i & 1:
                            s += 1
                        if j >> i & 1:
                            blocked |= masks[x]
                    opts.append((k, s, blocked, I, A))
                rows0.append(sorted(opts))
            choices[F] = rows0

        def cost(F, fixed, choices=choices, shared=shared):
            L = []
            for alias in range(1 << len(shared)):
                a, b = 0, alias.bit_count()
                for row in choices[F]:
                    x = next(
                        (
                            (k, s)
                            for k, s, m, i, z in row
                            if not m & fixed and alias & i == z
                        ),
                        None,
                    )
                    if x is None:
                        break
                    a = max(x[0], a)
                    b += x[1]
                else:
                    L.append((a, b))
            return min(L)

        receipts = []
        for k in range(1 << len(components)):
            fixed = sum(v for i, v in enumerate(components) if k >> i & 1)
            states = len({(c, t & fixed) for t, c in C})
            z = [cost(F, fixed) for F in flips if not fixed & F]
            receipts.append(
                [
                    (states - 1).bit_length(),
                    max(b for b, s in z),
                    max(s for b, s in z),
                    states,
                    fixed,
                ]
            )
        summary[label] = [
            len(components),
            len(flips),
            shared,
            min(receipts, key=lambda q: sum(q[:2])),
            sorted(Counter(tuple(x[:2]) for x in receipts).items()),
        ]
    return {"local": [[J, sorted(good)] for J, good in data], "summaries": summary}


if __name__ == "__main__":
    emit(run)
