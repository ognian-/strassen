"""One physical owner per forced positive site on the LX conditional board."""

from functools import reduce
from operator import and_

from ..fiftynine.addressjets import old
from ..sixty.instruments_releases import classes, fixed, maximal, propagation, t
from .horizons import emit


def families():
    G, H = fixed()
    base = t.certificates()["one"]
    active = t.mask(i for i, v in enumerate(G) if v)
    names = [
        active & t.mask(i for i, x in enumerate(base) if x == j) for j in range(42)
    ]
    assert sum(z.bit_count() for z in names) == 609
    for h in H:
        _, a, _, _ = propagation(G, h)
        for i, j in a:
            G[i] |= 1 << j
            G[j] |= 1 << i
    W = []
    for h in H:
        E = classes(h, G)
        blocked = t.mask(h)
        W.append(
            [[(~(q | (blocked ^ p)), p) for w, p, q in E if w == 5 - v] for v in (0, 1)]
        )
    return names, W


def offers():
    names, W = families()
    cap = old(60, "instruments_releases")["edits"]["choices"]
    rows = []
    for i, a in enumerate(names):
        options = {0: [a]}
        for h, U in enumerate(W):
            R = {}
            for v, menu in enumerate(U):
                local = maximal([a & u for u, p in menu])
                for role, V in options.items():
                    R[role | (v << h)] = maximal([b & r for b in V for r in local])
            options = R
        rec = []
        for role, S in sorted(options.items()):
            v = cap[i][role]
            assert max(x.bit_count() for x in S) == v
            y = []
            for x in S:
                if x.bit_count() != v:
                    continue
                own = x
                for h, U in enumerate(W):
                    own |= reduce(and_, (p for u, p in U[role >> h & 1] if x & ~u == 0))
                y.append(own)
            rec.append([v, reduce(and_, y), sorted(set(y))])
        rows.append(rec)
    return rows


def price(rows, marks):
    # A suboptimal retained set can take -1 with no charge.
    state = {(0, 0): (0, [])}
    for H in rows:
        nxt = {}
        for (r, mask), (v, p) in state.items():
            for j in range(-1, 8):
                if j >= 0 and mask & j:
                    continue
                x = r + (j < 0)
                if x > 4:
                    continue
                e = (x, mask if j < 0 else mask | j)
                g = 0 if j < 0 else H[j][0] - bool(H[j][1] & marks)
                if e not in nxt or v + g > nxt[e][0]:
                    nxt[e] = (v + g, [*p, j])
        state = nxt
    w, p = state[4, 7]
    return w + marks.bit_count(), p


def run():
    from collections import Counter

    rows = offers()
    v, _path = price(rows, 0)
    assert v == 518
    S = Counter(
        j
        for row in rows
        for j in t.bits(reduce(int.__or__, (mask for v, mask, w in row)))
    )
    sites = sorted(j for j, n in S.items() if n > 1)
    result = []
    marks = 0
    while True:
        t0 = price(rows, marks)[0]
        if not sites:
            break
        x, j = min((price(rows, marks | 1 << j)[0], j) for j in sites)
        if x >= t0:
            break
        marks |= 1 << j
        sites.remove(j)
        result.append([j, x])
    return {
        "bound": price(rows, marks),
        "sites": sorted(S.items()),
        "steps": result,
        "forced": [[[v, list(t.bits(mask))] for v, mask, w in row] for row in rows],
    }


if __name__ == "__main__":
    emit(run)
