"""Simultaneous palette propagation for the physical four-window seam."""

import argparse
import json
from itertools import combinations
from pathlib import Path

from ..fiftyseven import turnglue as t
from ..fortyseven.common import past


def merge(V, K, reach):
    trace = []
    V = list(V)
    while True:
        match = None
        for j, c in enumerate(K):
            W = [v for v in V if v & c]
            assert len(W) == 38
            for z in V:
                if z & c:
                    continue
                choices = []
                forbidden = reach(z)
                for w in W:
                    if not forbidden & w:
                        choices.append(w)
                        if len(choices) > 1:
                            break
                if not choices:
                    return trace + [[j, z, 0]], None
                if len(choices) == 1:
                    match = [j, z, choices[0]]
                    break
            if match:
                break
        if not match:
            return trace, V
        trace.append(match)
        _, a, b = match
        V.remove(a)
        V.remove(b)
        V.append(a | b)


def trial():
    _, G = t.board()
    B, A = t.windows(t.certificates(), G)
    reach = t.neighbourhood(G)
    S = A[0] | A[1] | A[2] | A[3]
    for row in past(59, "spiralseam")["remaining"]:
        r = t.mask(row)
        K = [s & ~r for s in A]
        V = t.components(B, S, r)
        full = [
            c
            for c in K
            if len(U := [v for v in V if v & c]) == 38
            and all(reach(x) & y for x, y in combinations(U, 2))
        ]
        trace, H = merge(V, full, reach)
        outcome = refine(H, K, reach) if H is not None else ["missing"]
        assert outcome
        yield [
            row,
            len(full),
            [[j, list(t.bits(x)), list(t.bits(y))] for j, x, y in trace],
            outcome,
        ]


def refine(V, K, reach):
    n = len(V)

    def data(c):
        return sum(1 << j for j, v in enumerate(V) if c & v)

    spaces = [data(c) for c in K]
    link = [((1 << n) - 1) ^ data(reach(v)) for v in V]
    for epoch in range(10):
        full = []
        for c in spaces:
            if c.bit_count() == 38 and all(link[i] & c == 1 << i for i in t.bits(c)):
                full.append(c)
            elif c.bit_count() >= 37:
                sub = [c] if c.bit_count() == 37 else [c ^ 1 << i for i in t.bits(c)]
                for b in sub:
                    if all(link[i] & b == 1 << i for i in t.bits(b)):
                        adds = [i for i, x in enumerate(link) if not b & x]
                        if any(
                            not (link[i] >> j & 1) for i, j in combinations(adds, 2)
                        ):
                            return ["blocked", epoch, b, adds]
                        if adds:
                            full.append(b | 1 << adds[0])
        before = link[:]
        for c in full:
            for i, v in enumerate(link):
                r = 0
                for j in t.bits(c & v):
                    r |= link[j]
                new = v & r
                if not new >> i & 1:
                    return ["loop", epoch, i, c]
                if new != v:
                    link[i] = new
                    for j in t.bits(v ^ new):
                        link[j] &= ~(1 << i)
        if before == link:
            break
    return None


def classes(H, G):
    entries = []

    def visit(left, word, mass, ban):
        if mass >= 4:
            entries.append((mass, word, ban))
        while left:
            bit = left & -left
            left -= bit
            i = bit.bit_length() - 1
            visit(left & ~G[i], word | bit, mass + H[i], ban | G[i])

    visit(t.mask(H), 0, 0, 0)
    return entries


def fixed():
    _, G = t.board()
    D = t.certificates()
    G = list(G)
    H = []
    for j in range(3):
        h = {}
        for i, k in zip(D["joint_sites"], D["dual"], strict=True):
            if k:
                x, y = t.point(i + 1)
                for _ in range(j):
                    x, y = -y, x
                h[t.index(x, y) - 1] = k
        H.append(h)
    return G, H


def propagation(G, h):
    E = classes(h, G)
    allowed = []
    must = t.mask(h)
    five = t.mask(i for i, (w, _, _) in enumerate(E) if w == 5)
    universe = (1 << len(E)) - 1
    contain = {k: sum(1 << j for j, (_, p, q) in enumerate(E) if p >> k & 1) for k in h}
    for x, g in enumerate(G):
        m = contain.get(x, universe)
        for k in t.bits(g & must):
            m &= ~contain[k]
        allowed.append(m)
    additional = []
    weak = []
    active = t.mask(i for i, a in enumerate(allowed) if a & five != five)
    for i in t.bits(active):
        x = allowed[i]
        for j in t.bits(((1 << i) - 1) & ~G[i] & active):
            z = x & allowed[j]
            if not z:
                additional.append((i, j))
            elif not z & five:
                weak.append((i, j))
    return len(E), additional, weak, [i for i, x in enumerate(allowed) if not x & five]


def maximal(rows):
    a = sorted(set(rows), key=lambda x: (-x.bit_count(), x))
    keep = []
    for m in a:
        if not any((old & m) == m for old in keep):
            keep.append(m)
    return keep


def retention(G, H):
    D = t.certificates()
    base = D["one"]
    inactive = t.mask(i for i, v in enumerate(G) if not v)
    names = [
        t.mask(i for i, k in enumerate(base) if k == j and not inactive >> i & 1)
        for j in range(42)
    ]
    assert sum(z.bit_count() for z in names) == 609
    payload = []
    oldedges = []
    conditional = []
    for h in H:
        assert sum(h.values()) == 189
        u, a, b, f = propagation(G, h)
        assert not f
        payload.append([u, len(a), len(b)])
        for i, j in a:
            G[i] |= 1 << j
            G[j] |= 1 << i
            conditional.append((i, j))
            if base[i] == base[j]:
                oldedges.append((i, j))
    # A complete subset of each original name can be kept only if the
    # *same* colour pattern in each window hosts every one of its members.
    families = []
    ties = []
    for h in H:
        E = classes(h, G)
        assert max(x for x, _, _ in E) == 5
        blocked = t.mask(h)
        U = {w: [~(q | (blocked ^ p)) for z, p, q in E if w == z] for w in (4, 5)}
        families.append(U)
        for i, g in enumerate(G):
            if i in h:
                continue
            eligible = [p for _, p, _ in E if not g & p]
            if len(eligible) == 1:
                ties.append([i, list(t.bits(eligible[0]))])
    bound = []
    for a in names:
        choice = {0: [a]}
        for h, U in enumerate(families):
            nexts = {}
            for f, m in choice.items():
                for w in (4, 5):
                    nexts[f | ((5 - w) << h)] = maximal(
                        [b & v for b in m for v in maximal([a & v for v in U[w]])]
                    )
            choice = nexts
        bound.append([max(v.bit_count() for v in choice[z]) for z in range(8)])
    state = {(0, 0): (0, [])}
    for i, w in enumerate(bound):
        new = {}
        for (r, mask), (s, v) in state.items():
            for j in range(-1, 8):
                if j >= 0 and mask & j:
                    continue
                q = r + (j < 0)
                if q > 4:
                    continue
                key = (q, mask if j < 0 else (mask | j))
                value = s + (0 if j < 0 else w[j])
                new[key] = max(new.get(key, (-1, [])), (value, v + [j]))
        state = new

    # Pair obligations alone, ignoring the slack communication.
    def cover(E):
        if not E:
            return 0
        return 1 + min(cover([p for p in E if i not in p]) for i in E[0])

    costs = [cover([p for p in oldedges if base[p[0]] == i]) for i in range(42)]
    gain = sorted(a.bit_count() - b for a, b in zip(names, costs, strict=True))
    A = dict(zip(D["joint_sites"], D["support_names"], strict=True))
    result = state[4, 7]
    return {
        "cuts": payload,
        "old": oldedges,
        "forced": ties,
        "choices": bound,
        "pair_only": sum(costs) + sum(gain[:4]),
        "relaxed_moves": 609 - result[0],
        "roles": result[1],
        "joint92": [
            len(p := [(i, j) for i, j in conditional if i in A and j in A]),
            sum(A[i] == A[j] for i, j in p),
        ],
    }


def walking():
    from ..fiftysix import stepshift

    T, G = t.board()
    n, dem, groups, debt = stepshift.residual(t.certificates(), G, T)
    stepshift.repair(G, groups, debt)
    masks = [0] * 625
    for j, S in enumerate(groups):
        for v in S:
            masks[v] |= 1 << j
    assert n == 704 and sum(p.bit_count() for p in masks) == 7216
    for i in dem:
        assert masks[i].bit_count() == dem[i]
    hot = [i for i, L in enumerate(T) if sum(dem[v] for v in L) == 704]
    R = [t.mask(v for v in dem if not (G[i] >> v & 1)) for i in range(625)]
    for s in hot:
        k = t.mask(T[s])
        for i in dem:
            overlap = 0
            for z in t.bits(k & R[i]):
                overlap |= R[z]
            for j in t.bits(R[i] & ~overlap):
                R[j] &= ~(1 << i)
            R[i] &= overlap
    later = []
    for i in dem:
        for j in dem:
            if j < i and not G[i] >> j & 1 and not R[i] >> j & 1:
                assert not masks[i] & masks[j]
                later.append((i, j))
    forced = {}
    for s in hot:
        k = t.mask(T[s])
        for i in dem:
            if i in T[s]:
                continue
            live = list(t.bits(R[i] & k))
            p = sum(dem[z] for z in live)
            assert p >= dem[i]
            for z in live:
                j = dem[i] - (p - dem[z])
                if j > 0:
                    assert (masks[z] & masks[i]).bit_count() >= j
                    forced[z, i] = max(j, forced.get((z, i), 0))
    return {
        "hot": hot,
        "extra_conflicts": len(later),
        "first": later[:10],
        "forced": [[z, i, j] for (z, i), j in forced.items()],
    }


def run():
    from collections import Counter

    proofs = list(trial())
    assert len(proofs) == 224
    return {
        "remaining": proofs,
        "outcomes": dict(Counter(p[-1][0] for p in proofs)),
        "edits": retention(*fixed()),
        "path": walking(),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
