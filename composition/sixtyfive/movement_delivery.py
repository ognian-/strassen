"""One more deadline for a ticket. Mixing sales with positive answers and partial service."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..sixtyfour import movement_charges as q
from ..sixtyfour import movement_lengths as d
from ..sixtyfour import movement_outage as o
from ._write import emit

read = q.read


def tickets():
    _, raw, _, ids = o.old.reconstruct()
    patch = read("movement_third", 63)["patch"]
    links = read("movement_double_policies", 60)["results"][1]["trees"]
    missing = {i for i, b, v in patch if b}
    assert sorted(ids) == sorted(i for i, t in links)
    stages = ((1, 1, 1, 1), (1, 2, 1), (1, 3), (2, 2))
    K = o.K
    hard = []
    fixed = 0
    for i, tree in links:
        H = o.m.t.bt.options(i, raw)
        if i not in missing:
            used, _ = o.m.t.bt.replay(H, tree)
            if not set(used) <= K - o.m.B:
                assert o.old.check(H, K - o.m.B, ()) is not None
            fixed += 1
            continue
        tests = []
        for losses in stages:
            row = [o.old.check(H, K, losses)]
            if row[-1] is None:
                for j in sorted(o.m.B - K):
                    row.append([j, o.old.check(H, K | {j}, losses)])
                    if row[-1][1] is not None:
                        break
            tests.append(row)
        print(i, tests, flush=True)
        hard.append([i, tests])
    assert len(hard) == 6 and fixed == 644
    return {
        "stable": fixed,
        "hard": hard,
        "calendar": stages,
        "vulnerable": sorted(K & o.m.B),
    }


def cohorts():
    old = d.old
    archive = read("movement_lengths", 64)
    plans = {(tuple(h), k, b): (w, c) for k, b, w, c, *h in archive["used"]}
    inst = read("movement_tariff", 61)["archive"]["physical"]
    sizes = tuple(x[1] for x in inst)
    examples = {}

    @cache
    def audit(h, k, b):
        total = old.records(tuple(x >> 4 for x in h), k)
        if not k or len(h) == k:
            assert not k or b >= sum(old.bits(x >> 4) for x in h)
            return Counter({"all": total})
        w, c = plans[h, k, b]
        if w == -1:
            assert b == 5 and c == total == 25
            assert k == 1
            for reply in (0, 1):
                assert (
                    old.good(
                        tuple(
                            sorted(
                                (x >> 4, (x & 7) if bool(x & 8) == reply else 7)
                                for x in h
                            )
                        ),
                        k,
                        b,
                    )
                    is not None
                )
            return Counter({"all": total, "pay": c, "paid_roots": 1})
        i, m = divmod(w % 256, 16)
        code = d.words(m)[w // 256]
        assert all(1 + y <= min(h[i] & 7, b) for y in code)
        R = h[:i] + h[i + 1 :]
        Z = R if h[i] >> 4 == m else tuple(sorted(R + (h[i] - 16 * m - 1,)))
        hits = audit(Z, k, b - 1).copy()
        for y in code:
            tail = audit(R, k - 1, b - 1 - y)
            hits.update(tail)
            if b >= 6 and b - 1 - y < 5:
                hits["cross"] += tail["all"]
                hits["bill_inside"] += tail["pay"]
                examples.setdefault((m, b - 6, y), [h, i, m, k, b, y, tail["all"]])
        assert hits["all"] == total and hits["pay"] == c
        return hits

    root = tuple(
        sorted(old.arrange(s, i == sizes.index(10)) for i, s in enumerate(sizes))
    )
    counts = audit(root, 6, 29)
    assert counts["pay"] == 460800 and counts["all"] == 185464547
    assert len(archive["tapes"]) == 24 and all(
        v[4:6] == [29, False] for v in archive["tapes"]
    )
    return {
        "ledger": counts,
        "inside": list(examples.values()),
        "tapes": archive["tapes"],
    }


def partial():
    m, L = q.smooth.geometry()
    N = sum(L)
    h = read("stopwork")
    orders = [h["names"][j] for j in (15, 3)]
    agree = [i + 50 for i, (a, b) in enumerate(zip(*orders, strict=True)) if a == b]
    precede = [
        (a, b)
        for a, b in combinations(sorted(orders[0]), 2)
        if len({v.index(a) < v.index(b) for v in orders}) == 1
    ]
    assert L[0] == m[40] & m[15] and L[2] == m[33] & ~m[40]

    def bound(T, full):
        def price(S):
            if full:
                return 0 if any(S & ~v == 0 for v in L) else S.bit_count()
            return S.bit_count() if S & L[0] and S & ~L[0] else 0

        if not price(T):
            return [0, None, 0]
        choices = []
        for j, v in enumerate(m):
            P, R = T & v, T & ~v
            cost = T.bit_count() + price(P) + price(R)
            choices.append((cost, j, P, R))

        def resolve(S):
            if not price(S):
                return None
            return next(
                (
                    j + 1
                    for j, v in enumerate(m)
                    if not price(S & v) and not price(S & ~v)
                ),
                0,
            )

        first = sorted(choices)[:2]
        return [[a, j + 1, resolve(P), resolve(R)] for a, j, P, R in first]

    tests = []
    for i in [26, 16, 34, 41]:
        for s in [0, 1]:
            T = m[i - 1] if s else N ^ m[i - 1]
            tests.append([i, s, T.bit_count(), bound(T, True), bound(N ^ T, False)])
    return {
        "labels": orders,
        "gates": agree,
        "orders": precede,
        "public": tests,
        "first": bound(N, False),
        "pilots": read("movement_charges", 64)["decision"],
    }


def stationary():
    a = read("movement_charges", 64)["receipt"]
    fees = a["types"]
    assert fees[1][1] == fees[2][1] and fees[1][0] < fees[2][0]
    L, R = fees[1]
    W = R - L
    bad = []
    for h, w, z, j, k, _ in a["every"]:
        if h < 7:
            continue
        step = h * q.U
        assert step > W
        lo = z
        hi = z + w
        for t in (j, 1):
            b, c = fees[t]
            assert (b - lo - 1) // step < (c - hi) // step
        if h not in [23, 49, 50, 67, 100]:
            continue
        middle = (L - lo) // step == (R - hi) // step
        if middle:
            assert (L - lo) // step == (R - lo) // step
            pos = lo
            common = (1, 2)
        else:
            assert L < lo <= hi <= R
            assert (fees[2][0] - lo) // step == (R - lo) // step
            u, v = fees[0]
            x = (u - lo) // step
            pos = min(hi, v - x * step)
            assert lo <= pos <= hi and (v - pos) // step == x
            common = (0, 2)
        bad.append([h, w, lo, hi, pos, common])
    return {"bad": bad, "all": len(a["every"]) - 6, "concurrency": a["losses"]}


def run():
    return {
        "tickets": tickets(),
        "pauses": cohorts(),
        "dispatch": partial(),
        "bins": stationary(),
    }


if __name__ == "__main__":
    emit(run)
