"""Colouring on two compatible owner blocks and insertion policies."""

from collections import Counter, defaultdict
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..nine.matrix import build


from ..twentysix import union as old
from .common import HERE, XXV, get


def input_(menus):
    a = get("union", XXV)["rows"]
    lines = [old.arguments()[1], str(len(menus))]
    for j in menus:
        r = a[j]
        w = old.decode(r["clique"])
        e = {y: (v.bit_count(), z) for y, z, v in r["extra"]}
        units = [(y, *e.get(y, (k, -1))) for y, k in zip(w[::2], w[1::2])]
        assert sum(k for y, k, z in units) == r["lower"]
        lines.append(f"{j} {len(units)}")
        lines.extend(" ".join(map(str, row)) for row in units)
        t, g = old.partition(r)
        for m, v in enumerate(t):
            lines.append(str(v))
            if m == v:
                lines.append(
                    " ".join(
                        str(next(x for x in g[m] if x >> i & 1)) for i in range(12)
                    )
                )
    return "\n".join(lines) + "\n"


def positions(n):
    while n:
        x = n & -n
        yield x.bit_length() - 1
        n -= x


def residual(pairs, cap):
    # Project states onto the sixteen labelled histories. The search
    # remembers all previously selected states, including overlaps.
    qs = (0, 1, 4, 8, 5, 9, 12, 13)
    sets = [0]
    for i, adj in enumerate(pairs):
        sets += [x | 1 << i for x in sets if not x & adj]
    sets = sorted(sets[1:], key=int.bit_count, reverse=True)
    mask = (1 << len(sets)) - 1
    covers = {x: sum(1 << j for j, y in enumerate(sets) if not x & ~y) for x in sets}

    def image(x, d):
        ans = 0
        for i in positions(x):
            q = qs[i // 2]
            j = i % 2
            if d <= 0:
                j = -d
            else:
                q |= d
            ans |= 1 << (2 * qs.index(q) + j)
        return ans

    future = [set(covers[image(x, d)] for d in (0, -1, 1, 4, 8)) for x in sets]
    visits = Counter()

    def rec(asks, avail, chosen):
        n = chosen.bit_count()
        visits[n] += 1
        if not asks:
            return chosen
        if n == cap:
            return None
        # A collection of disjoint candidate lists costs at least its length.
        options = sorted({x & avail for x in asks}, key=lambda x: (x.bit_count(), x))
        used = 0
        for x in options:
            if not x:
                return None
            if not used & x:
                n += 1
                used |= x
        if n > cap:
            return None
        for i in positions(options[0]):
            avail ^= 1 << i
            pick = chosen | 1 << i
            more = {x for x in asks | future[i] if not x & pick}
            if (v := rec(more, avail, pick)) is not None:
                return v
        return None

    ans = rec({covers[1 << i] for i in range(16)}, mask, 0)
    return dict(
        cap=cap,
        compatible=len(sets),
        visits=sorted(visits.items()),
        answer=None if ans is None else [sets[i] for i in positions(ans)],
    )


def cells(data):
    a, b, pairs = data[:16], data[16:32], data[32]
    assert a == b
    graph = [int(f"{x:016b}"[::-1], 2) for x in a]
    tight = [residual(graph, k) for k in (7, 8)]
    assert tight[0]["answer"] is None and len(tight[1]["answer"]) == 8
    return dict(
        separated=pairs,
        sides=2,
        cells_per_side=56,
        patterns=3,
        price=18,
        graph=graph,
        residual=tight,
    )


def validate(t, g, move, rules):
    rep = {}
    for m, colors in g.items():
        v = {min(positions(x)): min(positions(x)) for x in colors}
        for k, r in move.get(m, {}).items():
            assert k in v and r in v
            v[k] = r
        rep[m] = tuple(
            next(v[min(positions(x))] for x in colors if x >> i & 1) for i in range(12)
        )
        assert all(rep[m][j] == j for j in v.values())
    carried = [{} for _ in t]
    left, right = defaultdict(int), defaultdict(int)
    steps = extra = 0
    for m, r in enumerate(t):
        C = carried[m]
        for i, k in enumerate(rep[r]):
            C[k] = C.get(k, 0) | 1 << i
        extra += sum(v.bit_count() for v in C.values()) - 12
        a, b = rules[m]
        for k, v in C.items():
            assert rep[r][k] == k
            for i in positions(v):
                left[r, k] |= a >> (2 * i) & 3
                right[r, k] |= b >> (2 * i) & 3
            assert not left[r, k] & right[r, k]
        for d in range(14):
            z = m | 1 << d
            assert t[z] == t[r | 1 << d]
            for k, v in C.items():
                target = rep[t[z]][k]
                D = carried[z]
                D[target] = D.get(target, 0) | v
        # Resets always go directly to the primary state at this mask.
        steps += 26 * len(C)
    return len(left), extra, steps


def run(times, inputs):
    started = perf_counter()
    prev = get("union")["rows"]
    roots = get("union", XXV)["rows"]
    menus = [8, *[j for j in range(24) if j != 8]]
    with TemporaryDirectory() as d:
        raw = check_output([build(d, "union", HERE)], input=input_(menus), text=True)
    times["scan"] = perf_counter() - started
    started = perf_counter()
    it = iter(raw.splitlines())
    rows = []
    for menu in menus:
        j, used, tests, n0, n1, distinct, n = map(int, next(it).split())
        assert j == menu
        evidence = [list(map(int, next(it).split())) for _ in range(n)]
        row = dict(
            menu=j,
            colorings=tests,
            static=n0,
            conditional=n1,
            locations=distinct,
            disjoint=evidence,
        )
        if j == 8:
            row["cells"] = cells(list(map(int, next(it).split())))
        count, trials, applied, *changes = map(int, next(it).split())
        work = list(map(int, next(it).split()))
        probes = work.pop()
        assert used <= probes <= 2_000_000_000
        row["probes"] = probes
        rules = list(zip(work[::2], work[1::2]))
        assert len(rules) == 16384
        t, g = old.partition(roots[j])
        before = prev[j]
        assert (
            old.verify(t, g | dict(before["changes"]), before["extra"], rules)
            == before["upper"]
        )
        if j == 2:
            simple, sinks = old.menu2(roots[j], t, g)
            assert old.verify(t, g | simple, sinks, rules) == 17216
            row["previous"] = [len(simple), len(sinks)]
        move = defaultdict(dict)
        for r, i, k in zip(changes[::3], changes[1::3], changes[2::3]):
            move[r][i] = k
        size, extra, steps = validate(t, g, move, rules)
        assert size + len(changes) // 3 == roots[j]["upper"]
        row["overlay"] = dict(
            candidates=count,
            trials=trials,
            applied=applied,
            states=size,
            extra=extra,
            steps=steps,
            moves=changes,
        )
        lower = max(before["lower"], roots[j]["lower"] + n)
        if j == 8:
            lower = 2 * (56 * 18 + 8)
        row["lower"] = lower
        row["upper"] = min(size, before["upper"])
        assert lower <= row["upper"]
        rows.append(row)
    assert next(it, None) is None
    rows.sort(key=lambda x: x["menu"])
    times["verify"] = perf_counter() - started
    return dict(
        rows=rows,
        old=[sum(r[k] for r in prev) for k in ("lower", "upper")],
        bounds=[sum(r[k] for r in rows) for k in ("lower", "upper")],
    )
