"""One disclosure on the original three-credit repair menus."""

from collections import Counter
from itertools import combinations

from ..fiftyfive.contingent import difference
from ..fiftyfour._components import pieces, subset
from ..fiftyfour._rdic import Catalogue, Trial, counts, packed, paint, patches
from ..fiftyfour.common import past
from ._incoming import answers, scopes

EXAMPLES = [
    (189, [785, 809, 852, 909, 931]),
    (190, [794, 824, 868, 916, 945]),
    (210, [497, 620, 837, 1078, 1091]),
    (228, [571, 589, 740, 746, 979]),
]


def normal(v, addr, ids):
    incoming = {a: r.copy() for a, r in v.sent.items()}
    active = {v.trials[i][0]: v.trials[i][1] for i in ids}
    fees = width = 0
    for a in v.snap:
        w = tuple(sorted(set.union(*incoming[a].values())))
        t, adj, C, B, b = paint(v.bad[a], w)
        if a in active:
            assert t == v.snap[a][0] and active[a] in patches(adj, C)
            col = C | dict(active[a])
            assert all(col[i] != col[j] for i in col for j in adj[i])
            B = packed(t, col)
            b = sum(counts(B))
        fees += b
        width += len(B) - 1
        if a == addr:
            assert a not in active and not v.edges[a]
            live = []
            for opt in patches(adj, C):
                col = C | dict(opt)
                assert all(col[i] != col[j] for i in col for j in adj[i])
                assert len(packed(t, col)) == len(B)
                live.append(sum(counts(packed(t, col))) - b)
            saved = (t, live)
        p = v.send(a, B)
        for k, *_ in v.edges[a]:
            incoming[k][a] = p[k]
    assert v.evaluate(ids, require_same=True) == (width, fees) and width == v.extra
    return (fees, *saved)


def local(v, D, I, x, ids):
    a = list(v.snap)[x]
    rows = []
    for m in range(32):
        y = [q for i, q in enumerate(ids) if m >> i & 1]
        z = normal(v, a, y)
        assert sorted(z[1]) == answers(D, I[a], y)
        rows.append(z)
    assert len({q[1] for q in rows}) == 32
    base = [t[0] for t in rows]
    assert all(not c or i.bit_count() <= 3 for i, c in enumerate(difference(base)))
    k = min(len(t[2]) for t in rows)
    events = Counter()
    witness = None
    for i, j in combinations(range(k), 2):
        price = [r[i] for _, _, r in rows]
        price[-1] = rows[-1][2][j]
        delta = difference(price)[-1]
        discount = difference([min(r[i], r[j]) for _, _, r in rows])[-1]
        changed = price[-1] != rows[-1][2][i]
        events[delta, discount, changed] += 1
        if delta and changed and not witness:
            witness = [i, j, price, delta, discount]
    return {
        "slot": x,
        "address": a,
        "patches": ids,
        "rows": rows,
        "choices": k,
        "spikes": sorted(events.items()),
        "witness": witness,
    }


def run(times, inputs):
    paint.cache_clear()
    src = Catalogue(times)
    v = Trial(src, ())
    D, I, _S, U = scopes(v)
    tests = [local(v, D, I, x, ids) for x, ids in EXAMPLES]
    old = past(54, "patchclosure")
    groups = []
    for (sub, g, _, _), q in zip(pieces(src), old["groups"], strict=True):
        assert g == q["group"]
        H = Counter()
        n = 0
        for marks, z in zip(subset(g), q["settings"], strict=True):
            r = Trial(sub, marks)
            assert list(marks) == z["marked"] and len(r.trials) == z["size"][0]
            V = scopes(r)[-1]
            H.update(V)
            n += len(r.trials)
        groups.append([g, n, sorted(H.items())])
    assert sum(c for g, c, H in groups) == 161178
    return {
        "tests": tests,
        "pooled": sorted(Counter(U).items()),
        "pooled_keys": len(v.trials),
        "groups": groups,
    }
