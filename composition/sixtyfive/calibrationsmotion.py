"""LXV. Choosing one partition code and allowing one announced missing pilot date."""

from functools import cache
from itertools import combinations

from ..sixtyfour.calibrationsmotion import (
    S,
    bits,
    budgets,
    old,
    plans,
    project,
    statistics,
    surviving,
)
from ._write import emit


def jet():
    tables = old(64, "calibrationsmotion")["jets"]
    fixed = plans()[0]
    hidden = fixed[-1][0]
    assert len(hidden) == 1
    codes = [a for a in fixed if len(a[0]) <= 3]
    erased = (hidden, *fixed[0][1:])
    ledger = []
    initial = []
    for (_, n, G), (_, inputs, pre, *_) in zip(budgets()[1][:2], tables, strict=True):
        early = []
        for (prefix, m), goal in zip(inputs, pre[0][1], strict=True):
            common = (1 << (1 << n)) - 1
            for active, g in project(prefix, G):
                winners = sum(
                    1 << j
                    for j, C in enumerate(codes)
                    if goal & ~surviving(n, active, m, n, g, C) == 0
                )
                view = tuple(x for j, x in enumerate(prefix) if m & active & 1 << j)
                gone = tuple(x for j, x in enumerate(prefix) if not active >> j & 1)
                ledger.append((n, m, active, view, gone, winners))
                common &= surviving(n, active, m, n, g, erased)
            early.append(common)
        initial.append(early)

    def table(probe):
        groups = {}
        for *t, h in ledger:
            key = probe(*t)
            groups[key] = groups.get(key, (1 << len(codes)) - 1) & h
        D = set(groups.values())
        winner = {}
        for k in (1, 2, 3):
            sets = [
                Y
                for Y in combinations(range(len(codes)), k)
                if all(sum(1 << j for j in Y) & v for v in D)
            ]
            if sets:
                winner = {"size": k, "ways": len(sets), "lists": sets}
                break
        return [len(groups), len(D), sum(not x for x in groups.values()), winner]

    probes = [
        lambda n, m, a, x, g: 0,
        lambda n, m, a, x, g: n,
        lambda n, m, a, x, g: x,
        lambda n, m, a, x, g: g,
        lambda n, m, a, x, g: (x, g),
        lambda n, m, a, x, g: len(x),
        lambda n, m, a, x, g: (m, a),
    ]
    out = [table(f) for f in probes]
    print(
        "codes",
        [(x, y, z, w.get("size")) for x, y, z, w in out],
        "first",
        [sum(map(bool, x)) for x in initial],
        flush=True,
    )
    return {
        "codes": [x[0] for x in codes],
        "ledger": ledger,
        "views": out,
        "first": initial,
    }


def solver(H, D, M):
    A = {}
    cells = []
    for t in reversed(range(len(H))):
        X = {}
        for (u, v), prior in H[t].items():
            f, g = map(sum, zip(*prior, strict=True))
            fee = S * (f + g)

            def stop(p, q):
                return max([0, *[q * W - p * C for W, C, *_ in M]])

            halt = stop(f, g)
            informed = [stop(p, q) for p, q in prior]
            children = None
            if t + 1 < len(H):
                j = (t - u - v) % 2
                B = A[u + 1 - j, v + j]
                C = A[u, v]
                children = (B[2], C[2])
                for i, (p, q) in enumerate(prior):
                    informed[i] = max(informed[i], B[i] + C[i] - S * (p + q))
            ask = sum(informed) - fee
            X[u, v] = (*informed, len(cells))
            cells.append((1 << t, halt, ask, fee, children))
        A = X
    start = max(0, max(W - C for W, C, *_ in M) * D)

    unlost = []
    for _, stop, ask, fee, children in cells:
        v = max(stop, ask)
        if children:
            a, b = children
            v = max(v, unlost[a] + unlost[b] - fee)
        unlost.append(v)

    @cache
    def calculate(lost):
        @cache
        def value(k):
            flag, stop, ask, fee, children = cells[k]
            if flag > lost:
                return unlost[k]
            v = stop if lost & flag else max(stop, ask)
            if v == unlost[k] or not children:
                return v
            a, b = children
            return max(v, value(a) + value(b) - fee)

        answer = max(start, value(len(cells) - 1) - 2 * S * D)
        value.cache_clear()
        return answer

    return calculate


def calendar():
    cases = {v[0]: v for v in old(60, "calibrationsreset")}
    reports = old(64, "calibrationsmotion")["flags"][0]
    jobs = []
    for row in old(61, "calibrationsflags"):
        if not row["dates"]:
            continue
        x, y, *_ = cases[row["x"]]
        H, D = statistics(x, y, cases[x][6], 32)
        for k, m, M, _ in row["dates"]:
            jobs.append((k, m, solver(H, D, M)))
    exact = [f(0) for k, m, f in jobs]
    assert [str(t) for t in exact] == [z[3][0] for z in reports]
    ALL = 2**32 - 1

    def quote(z):
        return z // (2 * D) - S

    def values(lost):
        return [f(lost) for k, m, f in jobs]

    first = [values(1 << i) for i in range(32)]
    dates = [
        max(range(32), key=lambda j, r=r: exact[r] - first[j][r])
        for r in range(len(jobs))
    ]
    peak = [first[i][r] for r, i in enumerate(dates)]
    trial = sorted(range(len(jobs)), key=lambda i: -jobs[i][1])

    def minimum(robust, floor):
        targets = [
            (v // (2 * D)) * 2 * D if floor else v for v in (peak if robust else exact)
        ]

        # For a proposed list test the most harmful deletion on full stock first.
        @cache
        def fail(lost):
            for r in trial:
                f = jobs[r][-1]
                for i in (
                    [
                        1 << dates[r],
                        *[1 << j for j in bits(ALL ^ lost) if j != dates[r]],
                    ]
                    if robust
                    else [0]
                ):
                    if f(lost | i) < targets[r]:
                        return [r, i]
            return None

        force = sum(1 << i for i in range(32) if fail(1 << i))
        need = ALL ^ force
        if not fail(need):
            return [force, [force], []]
        # Enumerate maximal omissions. Every minimal failing subset
        # forces a branch restoring at least one of its members.
        seen = set()
        conflicts = set()
        leaves = set()

        def visit(omit):
            if omit in seen:
                return
            seen.add(omit)
            if not fail(omit):
                leaves.add(ALL ^ omit)
                return
            Z = omit
            for j in list(bits(omit)):
                if fail(Z ^ (1 << j)):
                    Z ^= 1 << j
            assert Z
            conflicts.add(Z)
            for j in bits(Z):
                visit(omit ^ (1 << j))

        visit(need)
        return [
            force,
            sorted(x for x in leaves if not any(z != x and z & x == z for z in leaves)),
            sorted(conflicts),
        ]

    result = []
    for robust, floor in ((False, True), (True, False), (True, True)):
        R = minimum(robust, floor)
        print(robust, floor, R[0], len(R[1]), len(R[2]), flush=True)
        result.append(R)
    info = []
    for r, (k, m, f) in enumerate(jobs):
        info.append(
            [
                k,
                m,
                quote(exact[r]),
                quote(peak[r]),
                dates[r] + 1,
                [str(exact[r] - W[r]) for W in first],
            ]
        )
    return {"scores": info, "menus": result}


def clock():
    out = []
    for e in range(63):
        totals = [0, 0]
        for t in range(135):
            for b in (0, 1):
                X = [0, 0]
                j = e
                first = int(bool(b) ^ (j < t))
                step = 1 if not first else -1
                while max(X) < e + 1:
                    c = int(bool(b) ^ (j < t))
                    X[c] += 1
                    if min(X) == 1 and c != first:
                        step = -step
                        j = e + step
                    else:
                        j += step
                totals[b] += sum(X)
        assert totals == [135 * (e + 1), 135 * (e + 1) + 2 * e]
        out.append(totals)
    return out


def run():
    return {"jet": jet(), "calendar": calendar(), "clock": clock()}


if __name__ == "__main__":
    emit(run)
