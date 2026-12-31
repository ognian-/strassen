"""The last interior read on two serial rules at the actual 538 anchors."""

from collections import defaultdict
from itertools import combinations

from ..fiftynine.loops import inverse, ledger
from ..fiftyseven import outwalk as o
from ..fortyseven.common import past
from .choicesbase import emit


def first(s):
    """Match two nonbacktracking half-walks at the same physical stop."""
    edges = defaultdict(list)
    for x, y, z, d in zip(*[iter(map(int, s.split()))] * 4, strict=True):
        assert d >= 1
        edges[x].append((y, z))
        edges[y].append((x, -z))
    r, depths = {0: [[]]}, []
    for _ in range(5):
        n = defaultdict(list)
        for v, w in r.items():
            for a, b in edges[v]:
                n[a].extend(q + [b] for q in w if not q or q[-1] != -b)
        depths.append([len(n), sum(map(len, n.values()))])
        r = n
        words = [
            q + inverse(p)
            for w in n.values()
            for p in w
            for q in w
            if any(abs(x) > 310 for x in q + p)
            and any(a > 310 for a in ledger(q + inverse(p)))
        ]
        if words:
            return depths, sorted(words)
    raise AssertionError


def chart(j, words, paid, P, pairs):
    rows = []
    for w in words:
        u = [o.decode(pairs, paid[j][0], e) for e in w + inverse(w)]
        v = paid[:j] + u + paid[j:]
        out = o.s.history(*P, v)
        slots = out["slots"][j : j + len(w) + 1]
        assert slots[0] == slots[-1] == out["slots"][j + len(u)]
        assert not o.s.ledger(v)
        ext = tuple(sorted((i, k) for i, k in ledger(w).items() if i > 310))
        rows.append((w, slots, ext, tuple(sorted(ledger(w).items()))))
    counts = [len({r[i] for r in rows}) for i in [2, 3]]
    data = []
    for t in range(len(rows[0][0]) + 1):
        col = [q[1][t][1:] for q in rows]
        m = []
        for what in ([0], [1], [0, 1]):
            groups = defaultdict(list)
            for i, vals in enumerate(col):
                groups[tuple(tuple(vals[d]) for d in what)].append(i)
            m.append(
                [
                    len(groups),
                    *(
                        max(len({rows[k][h] for k in g}) for g in groups.values())
                        for h in (2, 3)
                    ),
                ]
            )
        diff = [
            (i, h)
            for i, h in combinations(range(len(rows)), 2)
            if rows[i][2] != rows[h][2]
        ]
        all_masks = {}
        for d in (0, 1):
            for x in sorted({x for vals in col for x in vals[d]}):
                mask = sum(
                    1 << l
                    for l, (i, h) in enumerate(diff)
                    if col[i][d].count(x) != col[h][d].count(x)
                )
                if mask:
                    all_masks.setdefault(mask, (d, x))
        goal = (1 << len(diff)) - 1
        solution = None
        if m[-1][1] == 1 and diff:
            for n in range(1, len(all_masks) + 1):
                for z in combinations(all_masks, n):
                    k = 0
                    for y in z:
                        k |= y
                    if k == goal:
                        solution = [all_masks[y] for y in z]
                        break
                if solution:
                    break
            assert solution
        data.append([*m, solution])
    return {"wanted": counts, "rows": [[a, c, d] for a, b, c, d in rows], "price": data}


def calibrated(roots, paid, P, pairs):
    """Retain first and last coordinates and merge the middle addresses."""
    addresses = {2, 20, 46}
    tests = []
    for j, _, report in roots:
        for w, exterior, _ in report["rows"]:
            u = [o.decode(pairs, paid[j][0], e) for e in w + inverse(w)]
            data = o.s.history(*P, paid[:j] + u + paid[j:])["slots"]
            assert len(exterior) == 2 and exterior[0][1] == -exterior[1][1]
            rel = abs(next(x for x in w if abs(x) > 310)) == exterior[0][0]
            r = [j, exterior[0][1], int(rel), []]
            for t, first in [(3, 27), (4, 19), (6, 19), (7, 27)]:
                live = data[j + t][1]
                all_b = [
                    o.s.factor(x, 1)
                    for x in live
                    if x < o.s.NEG
                    and o.s.factor(x, 0) == first
                    and o.s.factor(x, 2) == 47
                ]
                r[-1].append(
                    [
                        int(bool(addresses.intersection(all_b))),
                        int(bool(all_b)),
                        len(all_b),
                    ]
                )
            tests.append(r)
    return tests


def run():
    graphs = past(59, "loops")
    P, pairs, (paid, _), _ = o.jobs()
    result = []
    for j, s in graphs["fronts"]:
        levels, W = first(s)
        result.append([j, levels, chart(j, W, paid, P, pairs)])
    cases = []
    for j, words in graphs["moves"]:
        waves = []
        for w in words:
            w = list(map(int, w.split()))
            if not any(a > 310 for a in ledger(w)):
                continue
            t = 0
            while w[t] == -w[-1 - t]:
                t += 1
            if len(w) - 2 * t == 6:
                waves.append((t, w))
        if waves:
            t, w = min(waves)
            cases.append([j, t, chart(j, [w, inverse(w)], paid, P, pairs)])
    pure = graphs["graphs"][0]["components"][0]["generators"][0]
    assert len(pure) == 6 and all(abs(x) <= 310 for x in pure) and ledger(pure)
    return {
        "anchors": result,
        "calibrated": calibrated(result, paid, P, pairs),
        "short": cases,
        "old": chart(1, [pure, inverse(pure)], paid, P, pairs),
    }


if __name__ == "__main__":
    emit(run)
