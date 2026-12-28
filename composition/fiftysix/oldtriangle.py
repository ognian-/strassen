"""Ambiguous completions with fourteen vertices and a fixed terminal triangle."""

from collections import Counter
from functools import cache
from itertools import islice, product

from pysat.solvers import Cadical195

from ..fiftyfive.splitcores import OLD, PAID, colors, formula, patches, verify

N = 14


def census(c):
    with Cadical195() as s:
        E = formula(c, s)
        while s.solve():
            model = s.get_model()
            P = tuple(k for k, v in E.items() if model[v - 1] > 0)
            bad = (
                w
                for xyz in ((0, 0, 1), (0, 1, 1), (0, 1, 0), (0, 1, 2))
                for w in colors(N, P, xyz)
            )
            B = list(islice(bad, 129))
            if not B:
                yield P
                # A proper superset would still fail the rainbow test on deleting any extra edge.
                s.add_clause([-E[i] for i in P])
            for w in B:
                s.add_clause([v for (k, l), v in E.items() if w[k] == w[l]])


def adj(E):
    return [frozenset(i + j - v for i, j in E if v in (i, j)) for v in range(N)]


def maps(E, F):
    A, B = adj(E), adj(F)

    def sig(G, i):
        return i < 3, len(G[i]), sorted((j < 3, len(G[j])) for j in G[i])

    p = {}

    def back():
        if len(p) == N:
            yield tuple(p[i] for i in range(N))
            return
        i = min(
            set(range(N)) - p.keys(),
            key=lambda i: (-len(A[i] & p.keys()), -len(A[i]), i),
        )
        for j in sorted(set(range(N)) - set(p.values())):
            if sig(A, i) != sig(B, j):
                continue
            if all((k in A[i]) == (v in B[j]) for k, v in p.items()):
                p[i] = j
                yield from back()
                del p[i]

    yield from back()


def witness_basis(P, free, v, profile):
    """Minimum puncture colorings retained to reconstruct the admissible splits."""
    Q, _, bad = profile
    rows = {}
    full = ((1 << (1 << len(Q))) - 2) ^ sum(1 << s for s in bad)
    for c in colors(N, P + free, skip=v):
        if c[0] not in (-1, 0):
            continue

        def ok(s, c=c):
            a = {c[i] for j, i in enumerate(Q) if s >> j & 1}
            b = {c[i] for j, i in enumerate(Q) if not s >> j & 1} | {
                c[i + j - v] for i, j in free if v in (i, j)
            }
            return len(a) < 3 and len(b) < 3

        r = sum(1 << s for s in range(1, 1 << len(Q)) if ok(s))
        assert not r & ~full
        if r:
            rows.setdefault(r, c)

    @cache
    def cover(mask):
        if not mask:
            return ()
        i = min(
            (i for i in range(mask.bit_length()) if mask >> i & 1),
            key=lambda i: sum(r >> i & 1 for r in rows),
        )
        return min(((r,) + cover(mask & ~r) for r in rows if r >> i & 1), key=len)

    used = cover(full)
    return [rows[r] for r in used]


def direct(c, edges):
    return [k for k, (i, j) in enumerate(edges) if c[i] == c[j]]


def expand(P, free, answers, plans):
    """Expand all terminals in sequence, checking each added leaf as well as each deletion."""
    paid = list(P)
    orig = list(range(N))
    eq = []
    roots = [0, 1, 2]
    totals = 0
    history = []
    for v, masks in enumerate(plans):
        Q = sorted(adj(P)[v])
        for mask in masks:
            tip = len(orig)
            orig.append(v)
            eq.append((v, tip))
            S = {i for j, i in enumerate(Q) if mask >> j & 1}
            for k, (i, j) in enumerate(paid):
                if i == v and j in S:
                    paid[k] = (tip, j)
            for k, c in enumerate(answers["deletions"]):
                a = tuple(c[i] for i in orig)
                assert direct(a, paid + list(free)) == [k] and all(
                    a[x] == a[y] for x, y in eq
                )
                totals += 1
            lifted = []
            for x, y in eq:
                expand_one = (
                    tuple((y if i == y else orig[i], orig[j]) for i, j in paid) + free
                )
                # Renumber the isolated tip to N for the punctured problem.
                isolated = tuple((N if i == y else i, j) for i, j in expand_one)
                w = next(colors(N + 1, isolated))
                a = tuple(w[N if i == y else r] for i, r in enumerate(orig))
                assert not direct(a, paid + list(free)) and [
                    (u, v) for u, v in eq if a[u] != a[v]
                ] == [(x, y)]
                lifted.append(a)
                totals += 1
            retained = [sum(t in e for e in paid) for t in roots]
            history.append([retained, lifted])
    return totals, history


def expansions(P, free, answers):
    # All sharp minimizers for removing paid incidences from all 3 old vertices.
    opts = []
    for v in range(3):
        q, _, bad = answers["splits"][v]
        top = (1 << len(q)) - 1
        if top not in bad:
            opts.append([(top,)])
        else:
            opts.append(
                [
                    (s, top ^ s)
                    for s in range(1, top)
                    if s not in bad and top ^ s not in bad
                ]
            )
    checked = expanded = 0
    replay = None
    for plans in product(*opts):
        count, history = expand(P, free, answers, plans)
        assert history[-1][0] == [0, 0, 0]
        if replay is None:
            replay = [plans, history]
        checked += count
        expanded += 1
    return {
        "branches": opts,
        "expansions": expanded,
        "deletions": checked,
        "first": replay,
    }


def profile(P):
    answers = []
    colorings = list(colors(N, P))
    assert {c[:3] for c in colorings} == {(i, i, i) for i in range(3)}
    types = Counter(
        (k.count(k[0]), *sorted(k.count(a) for a in range(3) if a != k[0]))
        for k in colorings
    )
    for F in (OLD, *((e,) for e in OLD)):
        a = verify(N, P, F)
        bases = [witness_basis(P, F, v, j) for v, j in enumerate(a["splits"])]
        answers.append({"response": a, "punctures": bases, "tips": expansions(P, F, a)})
    return {
        "classes": sorted(types.items()),
        "stabilizer": list(maps(P, P)),
        "answers": answers,
    }


def run(times, inputs):
    representatives = [PAID]
    runs = []
    for a, b, d in patches(N):
        models = []
        for P in census([0] * a + [1] * b + [2] * d):
            for i, G in enumerate(representatives):
                p = next(maps(P, G), None)
                if p:
                    break
            else:
                i = len(representatives)
                representatives.append(P)
                p = tuple(range(N))
            models.append([P, i, p])
        runs.append([[a, b, d], models])
    assert any(i == 0 for _, models in runs for _, i, _ in models)
    return {"planted": runs, "types": [profile(P) for P in representatives]}
