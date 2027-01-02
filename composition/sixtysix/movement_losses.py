"""One name already absent before the first supplemental question."""

from ..sixtyfour import movement_outage as o
from ._write import emit

m = o.m


def adaptive(H, stock):
    from functools import cache
    from itertools import combinations

    keys = sorted(stock)
    B = sum(1 << j for j, v in enumerate(keys) if v in m.B)
    truth = [sum(1 << u for u, (_, r, e) in enumerate(H) if r >> j & 1) for j in keys]
    classes = [
        sum(1 << u for u, (w, r, e) in enumerate(H) if w == i)
        for i in {v[0] for v in H}
    ]
    credit = sum(1 << u for u, (w, r, e) in enumerate(H) if e)

    @cache
    def solve(c, t, Q, d, owed):
        A = c | t
        if not A or any(v & A == A for v in classes):
            return -1
        if not d or sum(d + 1 if v & c else int(bool(v & t)) for v in classes) > 1 << d:
            return None
        for j in o.names(Q):
            h = truth[j] & A
            if h in (0, A):
                continue
            R = Q ^ (1 << j)
            possible = sorted(o.names(R & B))
            losses = [
                (sum(1 << z for z in v), owed - k)
                for k in range(min(owed, len(possible)), -1, -1)
                for v in combinations(possible, k)
            ]
            if all(
                solve(c & f, (t & f) | (c & ~f), R ^ r, d - 1, o2) is not None
                for f in (h, A ^ h)
                for r, o2 in losses
            ):
                return keys[j]
        return None

    w = solve(credit, ((1 << len(H)) - 1) ^ credit, (1 << len(keys)) - 1, 5, 3)
    solve.cache_clear()
    return w


def run():
    _, raw, _, ids = o.old.reconstruct()
    data = m.read("movement_delivery", 65)["tickets"]
    K = o.K | {1419}
    hist = []
    assert len(ids) == 650
    for i, tree in m.read("movement_double_policies", 60)["results"][1]["trees"]:
        H = m.t.bt.options(i, raw)
        if i not in {v for v, k in data["hard"]}:
            U, _ = m.t.bt.replay(H, tree)
            if set(U) <= K - m.B:
                continue
            assert o.old.check(H, K - m.B, ()) is not None
            continue
        tests = []
        for j in sorted(K & m.B):
            tests.append([j, "adaptive", adaptive(H, K - {j})])
            for d in [(3,), (1, 1, 1)]:
                k = o.old.check(H, K - {j}, d)
                tests.append([j, d, k])
        print(i, tests, flush=True)
        hist.append([i, tests])
    return {
        "vulnerable": sorted(K & m.B),
        "ordinary": len(ids) - len(hist),
        "results": hist,
    }


if __name__ == "__main__":
    emit(run)
