"""Optimize actual output storage on the explicit four-shear replacement graph."""

from collections import Counter
from functools import cache

from ..fiftyone.persistent import indices
from ..fiftytwo._torus import graph
from ._loads import MASK, expand, physical, table, transition


def order(A, E, real, cap=None, *, batches=None):
    """Minimize the peak, or the transfer bill at mixed-call boundaries."""
    full = (1 << len(E)) - 1
    end = [(1 << (3 * i + c)) | (1 << (3 * j + c)) for i, j, c in E]
    sizes = [table(a)[0] for a in A]

    @cache
    def best(s, m):
        if s == full:
            return (0, 0), ()
        P = [(m >> (3 * i)) & 7 for i in range(len(A))]
        V = [u[p] for u, p in zip(sizes, P, strict=True)]
        total = sum(V)
        win = None
        for e in indices(s ^ full):
            i, j, c = E[e]
            extra = total - V[i] - V[j]
            tail, path = best(s | (1 << e), m | end[e])
            opts = (
                ((0, 0, batches[P[i], P[j], c]),)
                if batches is not None
                else transition(A[i], A[j], P[i], P[j], c, real)
            )
            for x, y, z in opts:
                cost = (
                    0
                    if cap is None
                    else max(0, x + extra - cap) + max(0, y + extra - cap)
                )
                score = (cost + tail[0], max(z + extra, tail[1]))
                if win is None or score < win[0]:
                    win = score, ((e, x, y, z), *path)
        return win

    ans = best(0, 0)
    best.cache_clear()
    return ans


def loads(seq):
    old = 0
    union = [0]
    for m in reversed(seq):
        union.append(union[-1] | m)
    for i, m in enumerate(seq):
        yield (old & union[-1 - i]).bit_count()
        old |= m
    yield 0


def replay(A, E, path, cap=None):
    seq = []
    calls = []
    P = [0] * len(A)
    visits = Counter()
    for e, x, y, z in path:
        # e indexes a mixed product, -(2*e+side+1) its one-sided variant.
        sep = e < 0
        h, side = divmod(~e, 2) if sep else (e, 0)
        visits[h] += 1
        i, j, c = E[h]
        if side:
            i, j = j, i
        v = A[i], () if sep else A[j], P[i], 0 if sep else P[j], c
        w = transition(*v, True)[x, y, z]
        U, m, W = expand(w, *v, i, j)
        seq.extend(U)
        calls.append(len(seq))
        seq.append(m)
        seq.extend(W)
        P[i] |= 1 << c
        if not sep:
            P[j] |= 1 << c
    ref = [m << (12 * i) for i, a in enumerate(A) for m in a]
    for h, (i, j, c) in enumerate(E):
        a, b = MASK[c] << (12 * i), MASK[c] << (12 * j)
        ref.extend([a, b] if visits[h] == 2 else [a | b])
    assert sorted(seq) == sorted(ref) and min(P) == max(P) == 7
    H = list(loads(seq))
    bill = (
        0 if cap is None else sum(max(0, H[i + d] - cap) for i in calls for d in (0, 1))
    )
    return (
        [bill, max(H)],
        max(h + min(2 - i % 2, len(seq) - i) for i, h in enumerate(H)),
        calls,
        seq,
    )


def experiment(A, E, cap=None):
    lo, p = order(A, E, False, cap)
    hi, w = order(A, E, True, cap)
    replayed, width, calls, seq = replay(A, E, w, cap)
    assert list(hi) == replayed and lo <= hi
    return [cap, lo, hi, width, p, w, calls, seq]


def recompute(A, E, real, cap):
    # The mask has one position per incidence, including separate evaluations.
    sizes = [table(a)[0] for a in A]
    full = (1 << (3 * len(A))) - 1
    flags = [(1 << (3 * i + c), 1 << (3 * j + c)) for i, j, c in E]

    @cache
    def cost(i, j, p, t, c):
        B = A[j] if j >= 0 else ()
        x, y, z = min(transition(A[i], B, p, t, c, real), key=lambda q: q[2])
        return (x, y, z)

    visited = {}

    def solve(s, b):
        if s == full:
            return []
        if visited.get(s, -1) >= b:
            return
        visited[s] = b
        P = [(s >> (3 * i)) & 7 for i in range(len(A))]
        V = [u[p] for u, p in zip(sizes, P, strict=True)]
        total = sum(V)
        options = []
        for e, (i, j, c) in enumerate(E):
            l, r = flags[e]
            if not s & (l | r):
                val = cost(i, j, P[i], P[j], c)
                peak = total - V[i] - V[j] + val[2]
                if peak <= cap:
                    options.append((0, peak, (e, *val), l | r))
            for side, (u, g, h) in enumerate(((i, l, r), (j, r, l))):
                price = int(not s & h)
                if price > b or s & g:
                    continue
                val = cost(u, -1, P[u], 0, c)
                peak = total - V[u] + val[2]
                if peak <= cap:
                    options.append((price, peak, (~(2 * e + side), *val), g))
        for price, _, choice, q in sorted(options):
            sol = solve(s | q, b - price)
            if sol is not None:
                return [choice, *sol]

    log = []
    for b in range(len(E) + 1):
        win = solve(0, b)
        log.append(len(visited))
        if win:
            assert len(win) == len(E) + b
            if real:
                (bill, peak), width, calls, seq = replay(A, E, win)
                assert peak <= cap and bill == 0
                return [cap, b, log, win, peak, width, calls, seq]
            return [cap, b, log, win]
    return [cap, None, log]


def large(exe, A, E, real, start=14, plain=False, *, batches=None):
    from subprocess import run

    assert len(E) == 48 and A[:16] == [A[0]] * 16 and A[16:] == [A[16]] * 16
    f, g = table(A[0])[0], table(A[16])[0]
    if plain:
        f = g = (0, 1, 1, 1, 1, 1, 1, 0)

    def val(p, q, c):
        if (p | q) >> c & 1:
            return 500
        if batches is not None:
            return batches[p, q, c] - f[p] - g[q]
        if plain:
            return f[p | 1 << c] + g[q | 1 << c] - f[p] - g[q]
        return min(u[2] for u in transition(A[0], A[16], p, q, c, real)) - f[p] - g[q]

    data = [
        *f,
        *g,
        *(x for e in E for x in e),
        *(val(p, q, c) for p in range(8) for q in range(8) for c in range(3)),
        start,
    ]
    s = run(
        [exe],
        input=" ".join(map(str, data)),
        capture_output=True,
        check=True,
        text=True,
    )
    *trace, idx = [list(map(int, t.split())) for t in s.stdout.splitlines()]
    assert sorted(idx) == list(range(48)) and trace[-1][1]
    result = [trace, idx]
    if not plain and real:
        P = [0] * 32
        path = []
        for e in idx:
            i, j, c = E[e]
            opts = transition(A[i], A[j], P[i], P[j], c, True)
            path.append((e, *min(opts, key=lambda x: x[2])))
            P[i] |= 1 << c
            P[j] |= 1 << c
        ans, width, calls, seq = replay(A, E, path)
        assert ans == [0, trace[-1][0]]
        result.extend([path, width, calls, seq])
    return result


def column(index, seq):
    from json import loads as parse
    from pathlib import Path

    w = parse(Path(__file__).with_name("_column_orders.json").read_text())[index]
    assert sorted(w) == list(range(len(seq)))
    base = sorted(seq)
    result = [base[i] for i in w]
    heights = list(loads(result))
    return (
        max(heights),
        max(h + min(2 - i % 2, len(seq) - i) for i, h in enumerate(heights)),
        result,
    )


def dominance(policy, A):
    from ._loads import packed, parts, three

    G, E = graph(1)
    rows = []
    for tag, v in parts(G, E):
        if tag[0] == "O" and tag[1] in (0, 4):
            i = tag[1]
            L = {
                tuple(sorted(packed(z, 8) >> (12 * i) for _, _, z in u))
                for u in three(8, v)[policy]
            }
            assert len(L) in (1, 2)
            if len(L) == 2:
                p, q = sorted(L)
                assert sorted([3072 if z == 3140 else z for z in q]) == list(p)
                assert 3072 in A[i] and 3140 not in A[i]
            rows.append(sorted(L))
    return rows


def tariff_control(seq, edges):
    """Retain the original optimal order across changes in local tie-breaking."""
    import json
    from pathlib import Path

    p = json.loads(Path(__file__).with_name("_tariff_control.json").read_text())
    assert sorted(p) == list(range(len(seq)))
    base = sorted(seq)
    control = [base[i] for i in p]
    mixed = {MASK[c] << (i * 12) | MASK[c] << (j * 12) for i, j, c in edges}
    calls = [i for i, t in enumerate(control) if t in mixed]
    assert len(calls) == len(edges) and max(loads(control)) == 14
    return control, calls


def copy_prices(records, edges, deferred):
    from ._incidences import possible

    exact = []
    for policy, local, *_ in records:
        costs = []
        for c in range(5, 15):
            lower, upper = (
                deferred[c - 5]
                if policy == 2 and c < 14
                else (recompute(local, edges, v, c) for v in (False, True))
            )
            weak, bill = lower[1], upper[1]
            seq = [] if bill is None else upper[-1]
            if bill is None:
                assert weak is None and c == 5
            else:
                assert weak <= bill and max(loads(seq)) <= c
            log = {}
            if weak != bill:
                assert c == 9 and weak == 2 and bill == 3
                log["all"] = possible(local, edges, c, bill - 1)
                log["free_idle"] = possible(local, edges, c, bill - 1, False)
                assert log["all"][1] is log["free_idle"][1] is None
            costs.append([c, weak, bill, log, seq])
        exact.append(costs)
    expected = [None, 5, 5, 3, 3, 2, 2, 1, 1, 0]
    for rows in exact:
        assert [x[2] for x in rows] == expected
    return exact


def run(times, inputs):
    import subprocess
    from pathlib import Path
    from tempfile import TemporaryDirectory

    from ._batches import increments
    from ._batches import witnesses as batch_witnesses

    S, E = graph(1)
    S2, E2 = graph(2)
    records = []
    with TemporaryDirectory() as d:
        exe = str(Path(d) / "prefix")
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                exe,
            ],
            check=True,
        )
        for policy in range(3):
            A = physical(S, E, policy)
            B = physical(S2, E2, policy)
            assert B == [A[0]] * 16 + [A[4]] * 16 and A == [A[0]] * 4 + [A[4]] * 4
            alternatives = dominance(policy, A)
            if policy == 0:
                increments2, checks = increments(A[0], A[4])
                small2 = order(A, E, False, batches=increments2)
                large2 = large(exe, B, E2, False, 22, batches=increments2)
                assert small2[0][1] == 15 and large2[0][0][:3] == [22, 0, 175201]
                assert large2[0][-1][:2] == [23, 1]
                twice = {
                    "scores": [[*k, v] for k, v in sorted(increments2.items())],
                    "pairs": checks,
                    "small": small2,
                    "large": large2,
                }
            x = experiment(A, E)
            assert x[1][1] == 14
            lo = large(exe, B, E2, False, 21)
            hi = large(exe, B, E2, True, 22)
            assert lo[0][0][1] == 0 and lo[0][-1][0] == 22
            witnesses = [column(0, x[-1]), column(1, hi[-1])] if policy == 1 else []
            assert (
                [v[0] for v in witnesses] == [14, 22]
                if witnesses
                else [x[2][1], hi[0][-1][0]] == [14, 22]
            )
            records.append([policy, A, alternatives, x, lo, hi, witnesses])
        width = large(exe, B, E2, False, 3, True)
    base = records[-1][3]
    twice["upper"] = batch_witnesses(records, loads)
    cash = []
    anchor, calls = tariff_control(base[-1], E)
    H = list(loads(anchor))
    for cap in range(5, 15):
        t = experiment(A, E, cap)
        fixed = sum(max(0, H[i + j] - cap) for i in calls for j in (0, 1))
        assert t[1][0] == t[2][0] <= fixed
        cash.append([fixed, t])
    copies = [[recompute(A, E, v, c) for v in (False, True)] for c in range(5, 14)]
    return {
        "graph": E,
        "orders": records,
        "width": width,
        "spills": cash,
        "tariff_control": [calls, anchor],
        "twice": twice,
        "splits": copies,
        "exact": copy_prices(records, E, copies),
        "anchor": [table(A[i])[:2] for i in (0, 4)],
    }
