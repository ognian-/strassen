"""Simultaneous rank, surplus, hidden supply and short outer extensions."""

from collections import Counter
from itertools import combinations, product

from ..sixty.glue import rank
from ..sixty.seatcode import MASKS, Board, masks
from ..sixtytwo.issued_pairs import V, complete, inspect, lift, read, signature, xors
from ._write import emit
from .issued_four import Four
from .issued_outer import visits


def stays(s):
    G, D, z = s.env
    out = []
    for g, t, c, r in read("issued_outer", 63)["(14, 2, 0)"]["examples"]:
        assert c == 1 and t.bit_count() == 2
        pts = [[k for k, i in enumerate(g) if i == j] for j in V if t >> j & 1]
        Q = [
            sorted(G[p] & G[g[(k + 1) % 14]] - set(range(15)))[r >> k & 1]
            for k, p in enumerate(g)
        ]
        valid = []
        for uu in product(*pts):
            paths = [[]]
            for k, v in enumerate(g):
                R = G[v] - set(range(15))
                A = G[Q[k - 1]] & R
                B = G[Q[k]] & R
                M = (
                    [
                        [a, b, d]
                        for a in sorted(A)
                        for b in sorted(G[a] & R)
                        for d in sorted(G[b] & B)
                    ]
                    if k in uu
                    else [[a] for a in sorted(A & B)]
                )
                assert M
                paths = [w + y + [Q[k]] for w in paths for y in M]
            for w in paths:
                C = xors(s.R) ^ signature(w, D)
                valid.append(
                    next(
                        (
                            [i, j]
                            for i, j in s.pairs
                            if not s.pure(
                                i, j, s.labels[i][C & z[i]], s.labels[j][C & z[j]], 0
                            )
                        ),
                        None,
                    )
                )
        out.append([t, r, valid])
    return out


def seats():
    b = Board()
    data = read("issued_seat", 62)
    dest = dict(data["new"]["changes"])
    allrows = [
        [t for t in MASKS if b.first[t] == i or dest.get(t) == i] for i in range(16)
    ]
    W = [b.allowed(v) for v in allrows]
    out = []
    for i, g in enumerate(data["old"]["groups"]):
        group = list(masks(g))
        counts = []
        for c in range(6):
            row = [W[j][c] for j in group]
            count, seat = min((sum(1 for t in row if not t & k), k) for k in (1, 2, 4))
            counts.append([seat, count, b.index.count(c)])
        out.append([group, counts])
    return {
        "rows": W,
        "plan": out,
        "cost": sum(r * n for _, counts in out for _, r, n in counts),
    }


def wide(s, H, last):
    G, D, z = s.env
    commands = [
        (0, 16381),
        (0, 5444),
        (14, 8192),
        (14, 16383),
        (14, 5445),
        (14, 10922),
        (1, 174),
        (2, 3880),
        (6, 13195),
        (7, 4682),
        (8, 4411),
        (10, 8395),
        last,
    ]
    Y = [signature(lift(G, H[p], r), D) for p, r in commands]
    A = [rank([v & w for v in Y]) for w in z]
    assert A == [8] * 15
    J = [
        rank([v & (z[i] | z[j]) for v in Y])
        for i, j in combinations(range(15), 2)
        if i in G[j]
    ]
    assert min(J) >= 11
    fail = []
    count = 0
    hidden = None
    for i, j in s.pairs:
        Q = [v & (z[i] | z[j]) for v in Y]
        assert rank(Q) == 13
        t = xors(Q)
        u = t & z[i]
        if u and t ^ u and rank(Q + [u]) == 13:
            fail.append([i, j])
            continue
        a, b = s.labels[i][u], s.labels[j][t ^ u]
        T = []
        for k in range(5):
            for X, _ in s.terms(i, a, k, 0):
                for B, _ in s.terms(j, b, 4 - k, 0):
                    W = s.witness(i, j, (X, B, ()))
                    T.append((W, [signature(w, D) & (z[i] | z[j]) for w in W]))
        good = {h for h, (_, P) in enumerate(T) if rank(Q + P) == 16}
        if not good:
            continue
        count += 1
        if hidden or len(T) <= len(good):
            continue
        for a, b in combinations(range(13), 2):
            h, r = commands[a]
            g, v = commands[b]
            if h != g:
                continue
            u = H[h].index(i)
            f = (r ^ v) & ((1 << u) | (1 << ((u - 1) % 14)))
            if not f:
                continue
            changed = list(commands)
            changed[a] = (h, r ^ f)
            changed[b] = (g, v ^ f)
            U = [signature(lift(G, H[t], v), D) & (z[i] | z[j]) for t, v in changed]
            assert xors(U) == xors(Q)
            assert all(
                sorted(v & z[k] for v in U) == sorted(v & z[k] for v in Q)
                for k in (i, j)
            )
            if rank(U) != 13:
                continue
            other = {h for h, (_, P) in enumerate(T) if rank(U + P) == 16}
            if other and not other & good:
                L = min(good)
                R = min(other)
                assert complete(Q + T[L][1], 16) and complete(U + T[R][1], 16)
                hidden = {
                    "pair": [i, j],
                    "other": changed,
                    "price": [len(good), len(other), len(T)],
                    "tails": [T[L][0], T[R][0]],
                }
                break
    return {
        "purchases": commands,
        "near": sorted(Counter(J).items()),
        "mixed": fail,
        "passed": count,
        "hidden": hidden,
    }


def run():
    s = Four()
    G, D, z = s.env
    H, r, r1 = inspect(G, D, z)
    tb = visits(s)
    T = []
    for i in V:
        F = sorted({u for (j, a, b, v, w), u in tb.items() if i == j})
        groups = [g for g in combinations(F, 3) if not xors(g)]
        assert len(F) == 12 and rank(F) == 8 and len(groups) == 4
        assert sorted(u for g in groups for u in g) == F
        T.append(groups)
    return {
        "joint": [wide(s, H, h) for h in [(0, 11178), (23, 15077)]],
        "center": [r, r1],
        "triples": T,
        "controls": stays(s),
        "seats": seats(),
        "issued": [rank([v & w for v in s.R]) for w in z],
    }


if __name__ == "__main__":
    emit(run)
