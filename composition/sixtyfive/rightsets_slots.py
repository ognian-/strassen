"""When a prescribed exceptional client consumes its one paid order slot."""

from collections import Counter
from itertools import combinations

from ..sixtyfour.rightsets_slack import lx
from ._write import emit

PAIRS = ((27, 28), (28, 30), (30, 31))


def dates():
    b = lx.Board()
    old = lx.read("rightsets_slack", 64)
    data = next(x for x in old if x["pair"] == [0, 25])
    H = [
        (a, b)
        for a, b in combinations(range(26, 46), 2)
        if a < 32 and b >= 35 or a >= 32 and a + 9 <= b
    ]
    M = {7 << i | 7 << j for i, j in H}
    assert M == {t[0] for t in data["sample"]} and len(M) == 81
    assert all(any(v & u == u for u in M) for v in data["masks"])
    paths = []
    for item in [data, next(v for v in old if v["pair"] == [7, 10])]:
        i, j = item["pair"]
        for m, e, *w in item["sample"]:
            assert len(w) == item["length"]
            fee, T = lx.replay(b, i, j, w)
            assert fee == item["fee"]
            rank = {v: k for k, v in enumerate(b.order)}
            dirty = 0
            bg = 0
            for day, (_, x, y, *_) in enumerate(T, 1):
                u = rank[x]
                v = rank[y]
                if not {u, v} & {i, j}:
                    bg += 1 if u < v else -1
                if bg:
                    dirty |= 1 << day
            assert m == dirty and e == int(any(not i <= k < j for k in w))
            paths.append([i, j, m, e, w])
    tests = []
    for mask in range(128):
        f = {26 + i for i in range(7) if mask >> i & 1}
        bad = next((set(p) for p in PAIRS if set(p) <= f), None)
        B = []
        P = []
        for i in range(26, 46):
            if not B or B[-1] < i:
                Q = set(range(i, i + 3)) - (bad or f)
                assert Q
                B.append(max(Q))
                P.append(i)
        if bad:
            assert len(B) == 8
            play = [(P[t], P[t + 4]) for t in range(4)]
            U = [((7 << a) | (7 << b)) & ~(mask << 26) for a, b in play]
            assert all(p in H for p in play)
            assert all(not x & y for x, y in combinations(U, 2))
            B = [37, 40, 43, 46]
        else:
            assert len(B) == 7
            play = []
            for q in M:
                seen = [h for h, r in enumerate(B) if q >> r & 1]
                assert any(
                    i < 3 <= j or (i, j) == (3, 6) for i, j in combinations(seen, 2)
                )
        assert not f & set(B) and all(any(v >> d & 1 for d in B) for v in M)
        tests.append([sorted(f), B, play])
    assert len(lx.read("rightsets_announced", 62)["rows"]) == 496
    return {
        "paths": paths,
        "tests": tests,
        "previous": [data["size"], data["kept"], len(data["masks"])],
    }


def normalized():
    C = lx.read("rightsets_matrix", 60)["clients"]
    U = C["masks"]
    allpairs = {
        (i, j): ((1 << 32) - 1) ^ (U[i] | U[j])
        for i, j in combinations(range(8), 2)
        if (i, j) != (2, 3)
    }
    bank = {(i, j): allpairs[i, j] for i, j, *_ in C["losing"]}
    order = lx.Board().order
    S = [sum(1 << order[d - 1] for d in p) for p in PAIRS]
    assert S == [(1 << 19) | 2, 2 | 4, 4 | (1 << 18)]
    return C, allpairs, bank, S


def projected():
    _C, D, L, P = normalized()

    def safe(E):
        return all(E & z != z for z in P)

    def bits(S):
        return [i for i in range(32) if S >> i & 1]

    result = []
    # Enumerate candidate ties. To beat two unconditionally safe pairs
    # one must have >k prescribed outsiders at both, so k<=3 through 8.
    for k in (2, 3):
        counter = Counter()
        left = set()
        allsafe = [u for u in L.values() if safe(u)]
        allsafe += [D[p] for p in [(0, 1), (1, 2)]]
        for V in D.values():
            for z in P:
                if V & z != z:
                    continue
                for X in [
                    q for u in range(k - 1) for q in combinations(bits(V & ~z), u)
                ]:
                    core = z | sum(1 << x for x in X)
                    # It suffices to add types from inside the adversarial pair.
                    # Larger sets spoil only more alternative prices.
                    supp = bits(((1 << 32) - 1) ^ V)
                    size = min(len(supp), 8 - core.bit_count())
                    need = [(u, k + 1 - (core & u).bit_count()) for u in allsafe]
                    need.sort(key=lambda t: ((t[0] & ~V).bit_count() - t[1], t[0]))
                    if (need[0][0] & ~V).bit_count() < need[0][1]:
                        continue

                    def extend(q, T, r, need=need, supp=supp, size=size, core=core):
                        for u, h in need:
                            if (u & T).bit_count() >= h:
                                continue
                            if ((T | r) & u).bit_count() < h or (
                                u & T
                            ).bit_count() + size - q < h:
                                return
                        if q == size:
                            yield core | T
                            return
                        while r.bit_count() >= size - q:
                            b = r & -r
                            r ^= b
                            yield from extend(q + 1, T | b, r)

                    for T in extend(0, 0, ((1 << 32) - 1) ^ V):
                        options = []
                        for p in [
                            *L,
                            (0, 1),
                            (0, 3),
                            (0, 2),
                            (0, 6),
                            (0, 7),
                            (1, 2),
                            (2, 6),
                            (2, 4),
                            (3, 7),
                        ]:
                            Y = D[p] & T
                            if not safe(Y) or Y.bit_count() > k:
                                continue
                            if p == (0, 2) and Y.bit_count() == k:
                                continue
                            if (
                                p == (0, 7)
                                and Y.bit_count() == k
                                and not Y & 0xCCCCCCCC
                            ):
                                continue
                            if (
                                p in [(2, 6), (2, 4)]
                                and Y.bit_count() == k
                                and not Y & 0x0F0F0F0F
                            ):
                                continue
                            options.append(p)
                        if options:
                            counter[options[0]] += 1
                        else:
                            left.add(T)
        result.append([k, sorted(counter.items()), [bits(T) for T in sorted(left)]])
    assert all(not left for k, c, left in result)
    return result


def prices():
    _C, D, U, P = normalized()

    def test(Q):
        T = sum(1 << x for x in Q)
        return [
            [
                i,
                j,
                [x for x in Q if (1 << x) & mask],
                sum(q for x, q in Q.items() if (1 << x) & mask),
                (mask & T).bit_count(),
            ]
            for (i, j), mask in D.items()
        ]

    T = {x: 1 for x in (1, 2, 4, 5, 6, 8, 12, 13, 15)}
    assert all(
        e >= 3
        or (i, j) == (0, 2)
        or any(z & sum(1 << x for x in missing) == z for z in P)
        for i, j, missing, h, e in test(T)
    )
    F = {2: 1, 18: 1, 5: 3, 14: 3}
    assert min(v[-2] for v in test(F) if tuple(v[:2]) in U) == 2
    assert [(p, h) for p in P for h, V in U.items() if p & V == p] == [
        (P[2], (3, 4)),
        (P[2], (3, 6)),
    ]
    return {"physical": test(F), "projected": test(T), "small": projected()}


def run():
    return {"dates": dates(), "prices": prices()}


if __name__ == "__main__":
    emit(run)
