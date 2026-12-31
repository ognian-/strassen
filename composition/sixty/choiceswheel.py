"""Odd cycles inside a puncture and the date-43 physical stock control."""

from collections import Counter
from itertools import combinations, pairwise

from pysat.solvers import Cadical195

from ..fiftyeight.choicescover import bits, graphs, panels
from ..fiftyfive.splitcores import OLD, colors
from ..fiftyseven.choicesbase import past
from .choicesbase import emit


def proof(n, edges):
    def index(i, k):
        return 3 * i + k + 1

    with Cadical195() as solver:
        for i in range(n):
            solver.add_clause([index(i, k) for k in range(3)])
            for j, k in combinations(range(3), 2):
                solver.add_clause([-index(i, j), -index(i, k)])
        for a, b in edges:
            for j in range(3):
                solver.add_clause([-index(a, j), -index(b, j)])
        solver.add_clause([1])
        if not solver.solve():
            return ""
        m = solver.get_model()
        c = tuple(next(k for k in range(3) if m[index(i, k) - 1] > 0) for i in range(n))
        assert all(c[a] != c[b] for a, b in edges)
        return "".join(map(str, c))


def splice(d):
    P = graphs()[0]
    x, t = 3, 4
    hub = d + 13
    rim = (x, *range(14, hub))
    H = [e for e in P if e != (x, t)]
    H.extend(pairwise(rim))
    H.append((t, rim[-1]))
    H.extend((r, hub) for r in rim)
    return H, rim, hub


def verify():
    H, rim, v = splice(5)
    n = v + 1
    out = []
    for Q in (OLD, *((q,) for q in OLD)):
        assert not proof(n, H + list(Q))
        # A paid edge deletion automatically admits both orientations.
        controls = [proof(n, [e for e in H if e != r] + list(Q)) for r in H]
        for (i, j), name in zip(H, controls, strict=True):
            assert name and name[i] == name[j]
        splits = []
        for i in range(n):
            labels = [e for e in H if i in e]
            wit = []
            for m in range(1, 1 << len(labels)):
                moved = {r for j, r in enumerate(labels) if m >> j & 1}
                tape = [tuple(n if e in moved and x == i else x for x in e) for e in H]
                s = proof(n + 1, tape + list(Q))
                expected = len(moved) < len(labels) or (len(Q) == 1 and i in Q[0])
                assert bool(s) == expected, (Q, i, m)
                if s:
                    assert s[n] != s[i]
                wit.append(s)
            splits.append(wit)
        out.append([controls, splits])
    return [H, rim, v, out]


def census(columns, names):
    def patch(a):
        return sum(1 << j for j, x in enumerate(columns) if a & x)

    m = len(columns)
    adjacent = [patch(c) for c in columns]
    service = [patch(b) for b in bits((1 << max(columns).bit_length()) - 1)]
    conflicts = []
    tab = []
    observed = Counter()
    for x in range(1 << m):
        if not x:
            row = (0, 0)
        else:
            bit = x & -x
            i = bit.bit_length() - 1
            row = (
                max(tab[x - bit][0], 1 + tab[x & ~adjacent[i]][0]),
                1 + min(tab[x & ~r][1] for r in service if r & bit),
            )
            if row[0] < row[1] and not any(x & r == r for r in conflicts):
                conflicts.append(x)
        tab.append(row)
        observed[(x.bit_count(), *row)] += 1
    c5 = [
        list(p)
        for p in combinations(range(m), 5)
        if all(sum(bool(adjacent[i] >> k & 1) for k in p) == 3 for i in p)
    ]
    return {
        "columns": columns,
        "names": names,
        "rows": service,
        "census": sorted(observed.items()),
        "minimal": conflicts,
        "cycle": c5,
    }


def wheels():
    logs = []
    for d in [5, 7, 9]:
        rim = list(range(d))
        lab = [1 << i | 1 << ((i + 1) % d) for i in rim]
        splits = range(1, 1 << (d - 1)) if d == 5 else lab
        rings = list(colors(d, [(i, (i + 1) % d) for i in rim], start=(0, 1)))

        def serves(c, m, rim=rim):
            return all(
                len({c[i] for i in rim if (m >> i & 1) == b}) < 3 for b in range(2)
            )

        def offer(m, rings=rings, serves=serves):
            return sum(1 << j for j, c in enumerate(rings) if serves(c, m))

        mask = list(map(offer, splits))
        assert all(mask)
        note = census(mask, list(splits))
        for i, j in combinations(rim, 2):
            assert bool(offer(lab[i]) & offer(lab[j])) == bool(lab[i] & lab[j])
        logs.append([d, rings, note])
    return logs


def stock():
    a = past(57, "outwalk")[0]["timing"]
    assert a["first_failure"] == [43, 689683, 2278939, 2672131]
    full = (1 << 64) - 1
    out = []
    for cut in [42, 43]:
        offers = panels(list(bits(full)) + [x for x, v in a["sets"] if v >= cut], full)
        present = {}
        check = (1 << len(offers)) - 1
        for i, (name, _, _) in enumerate(a["appointments"]):
            code = sum(1 << j for j, row in enumerate(offers) if row >> i & 1)
            present.setdefault(code, []).append(name)
            if name in a["first_failure"][1:]:
                check &= code
        assert bool(check) == (cut == 42)
        out.append([cut, offers, check, census(list(present), list(present.values()))])
    return out


def run():
    return {"splice": verify(), "hub": wheels(), "stock": stock()}


if __name__ == "__main__":
    emit(run)
