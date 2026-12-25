"""A common table for the signed box experiment with six through eight erasures."""

from collections import Counter
from functools import cache
from itertools import chain

from ..fiftythree.erasures import (
    EDITS,
    analyse,
    bits,
    compressed,
    prepare,
    projected,
    search,
)

WIDTH = 430


def antichain(req):
    M = []
    for t in sorted(set(req), key=lambda q: (q.bit_count(), q)):
        assert t > 0 and t.bit_length() <= WIDTH
        if all(s & t != s for s in M):
            M.append(t)
    return tuple(M)


def panel(M, ties):
    """Minimum installed count. Then minimize tied-integer exception slots."""
    col = [sum(1 << j for j, s in enumerate(M) if s >> i & 1) for i in range(WIDTH)]

    def bound(U):
        z = c = 0
        for i in bits(U):
            if not z & M[i]:
                z |= M[i]
                c += 1
        return c

    @cache
    def choose(U, k):
        if not U:
            return 0, ()
        if k < bound(U):
            return None
        j = (U & -U).bit_length() - 1
        C = {}
        for i in bits(M[j]):
            v = U & ~col[i]
            C[v] = min(C.get(v, (10**9, 0)), (ties[i], i))
        ans = None
        for v, (t, i) in C.items():
            r = choose(v, k - 1)
            if r is not None:
                z = (r[0] + t, tuple(sorted((i,) + r[1])))
                if ans is None or z < ans:
                    ans = z
        return ans

    full = (1 << len(M)) - 1
    for k in range(bound(full), WIDTH + 1):
        p = choose(full, k)
        if p is not None:
            e, J = p
            assert len(J) == len(set(J)) == k
            assert all(any(m >> i & 1 for i in J) for m in M)
            assert sum(ties[i] for i in J) == e
            # 9 bits to install an address, 4 for exception-list length.
            return {
                "minimum": k,
                "packing": bound(full),
                "states": choose.cache_info().currsize,
                "obligations": len(M),
                "addresses": list(J),
                "exceptions": e,
                "storage": (2092 * 208 + 13) * k + 193 * e,
            }
    raise AssertionError


def load(groups):
    boxes, sigs = prepare(groups)
    assert len(boxes) == 2092 and max(map(len, boxes.values())) == WIDTH
    counts = Counter()
    ties = [0] * WIDTH
    raw = {}
    for name, B in boxes.items():
        tab = sorted(B)
        counts.update(Counter(x for x, _ in tab).values())
        for j, (b, v) in enumerate(tab):
            assert (
                0 <= b + 39998270 < 1 << 27
                and len(v) == 10
                and all(0 <= q < 1 << 18 for q in v)
            )
            if j and b == tab[j - 1][0]:
                ties[j - 1] += 1
                ties[j] += 1
        raw[name] = tab
    assert counts == {1: 655192, 2: 114} and max(ties) == 8
    return boxes, sigs, raw, ties


def reload(raw, key, j):
    """Project a named address. Restore order inside an equal-integer pair."""
    name, keep = key
    B = raw[name]
    if j >= len(B):
        return None

    def value(v):
        return tuple(sorted(v[h] for h in keep))

    b, w = B[j]
    v = value(w)
    if j + 1 < len(B) and b == B[j + 1][0]:
        v = min(v, value(B[j + 1][1]))
    elif j and b == B[j - 1][0]:
        v = max(v, value(B[j - 1][1]))
    return b, v


def examine(boxes, sigs, k):
    pool, M, C, _, labels, ex = analyse(boxes, sigs, k)
    ordinary = 0
    for (n, m, costs), z in labels.items():
        assert costs == ((m - 1).bit_length(),)
        ordinary += costs[0] * n * z
    assert len(ex) == int(k > 6)
    r = len(ex[0]) // 8 if ex else 0
    diff = []
    first = []
    if ex:
        G = ex[0]
        names = list(dict.fromkeys(i for i, h in G))
        assert len(names) == 8 and all(sum(a == b for b, h in G) == r for a in names)
        entries, _ = projected(boxes, G)
        assert len(set(entries)) == 8
        H = [next(t for t in G if t[0] == x) for x in names]
        assert len(set(projected(boxes, H)[0])) == 8
        first, D = compressed(boxes, H)
        diff = list(D.values())
        assert min(t[1] for t in first) == 24 and min(t[2] for t in first) == 10
        assert first[1][1:3] == [26, 10]
    return (
        {
            "erased": k,
            "groups": len(pool),
            "histories": sum(map(len, pool.values())),
            "pairs": sum(M.values()),
            "ordinary_answers": ordinary,
            "exceptional": ex,
            "multiplicity": r,
            "first": first,
        },
        list(M),
        list(C) + diff,
        pool,
    )


def check(rows, raw, boxes, pools, J, choice):
    """Decode every selected reply against sorted full projections."""
    installed = sum(1 << j for j in J)
    bills = []
    for row, pool in zip(rows, pools, strict=True):
        visits = pay = over = miss = 0
        used = Counter()

        def visit(keys, answers, j, used=used):
            nonlocal pay, visits, miss
            letters = set()
            out = {}
            for key, ans in zip(keys, answers, strict=True):
                value = reload(raw, key, j)
                assert value == (ans[j] if j < len(ans) else None)
                out.setdefault(value, []).append((key, ans))
                letters.add(value)
                used[j] += 1
                miss += value is None
            b = (len(letters) - 1).bit_length()
            pay += len(keys) * b
            visits += len(keys)
            return list(out.values()), b

        for G in pool.values():
            E, D = projected(boxes, G)
            o = installed
            for v in D.values():
                o &= v
            if o:
                branches, b = visit(G, E, next(bits(o)))
                over = max(over, b)
                assert all(len({key[0] for key, _ in L}) == 1 for L in branches)
            else:
                assert row["exceptional"] == [G]
                j = next(i for i in row["first"][choice][4] if i in J)
                branches, b = visit(G, E, j)
                for L in branches:
                    if len({key[0] for key, _ in L}) == 1:
                        over = max(over, b)
                        continue
                    K, P = zip(*L, strict=True)
                    T = installed
                    for v in projected(boxes, K)[1].values():
                        T &= v
                    tail, c = visit(K, P, next(bits(T)))
                    over = max(over, b + c)
                    assert all(len({key[0] for key, _ in B}) == 1 for B in tail)
        r = row["multiplicity"]
        assert pay == row["ordinary_answers"] + r * [24, 26][choice]
        assert visits == row["histories"] + r * [8, 2][choice]
        width = 28 + 18 * (10 - row["erased"])
        bills.append(
            {
                "visits": visits,
                "misses": miss,
                "used": sorted(used.items()),
                "conditional": pay,
                "worst_bits": over,
                "raw": width * visits,
                "direct": pay + visits * (len(J) - 1).bit_length(),
            }
        )
    return bills


def compare(groups):
    boxes, sigs, raw, ties = load(groups)
    rows, fixed, menus, pools = zip(
        *(examine(boxes, sigs, k) for k in [6, 7, 8]), strict=True
    )
    F = rows[-1]["first"]
    assert F == rows[-2]["first"]
    assert [z["groups"] for z in rows] == [6144, 4233, 2129]
    assert [z["histories"] for z in rows] == [12366, 9054, 6534]
    # The first and second partitions minimize answer bits and visits.
    ask = [sum(1 << i for i in v[4]) for v in F[:2]]
    assert not ask[0] & ask[1] and ask[1] == 1 << 169

    @cache
    def hit(M):
        return panel(M, ties)

    for i, row in enumerate(rows):
        row["fixed"] = hit(antichain(fixed[i]))
        row["unrestricted_first"] = hit(antichain(menus[i]))
        row["first_prices"] = (
            [hit(antichain(menus[i] + [t])) for t in ask]
            if i
            else [row["unrestricted_first"]] * 2
        )
    merged = list(chain.from_iterable(menus))
    shared = [hit(antichain(merged + X)) for X in [[], [ask[0]], [ask[1]], ask]]
    assert [r["minimum"] for r in shared] == [11] * 4
    cases = []
    for i, tab in enumerate(shared[1:3]):
        bills = check(rows, raw, boxes, pools, tab["addresses"], i)
        separate = [z["first_prices"][i] for z in rows]
        raw_storage = sum(z["storage"] for z in separate)
        assert [z["minimum"] for z in separate] == [4, 10, 11]
        cases.append(
            {
                "shared": tab,
                "bills": bills,
                "separate_storage": raw_storage,
                "saved": raw_storage - tab["storage"],
                "public_with_table": tab["storage"]
                + sum(b["conditional"] for b in bills),
                "direct_with_table": tab["storage"] + sum(b["direct"] for b in bills),
            }
        )
    return {
        "ties": [[j, n] for j, n in enumerate(ties) if n],
        "rows": rows,
        "fixed_shared": hit(antichain(chain.from_iterable(fixed))),
        "without_first_restriction": shared[0],
        "both": shared[-1],
        "policies": cases,
    }


def run(times, inputs):
    return search(times, 232, 1400000000, EDITS, True, compare)
