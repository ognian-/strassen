"""LVI. Client-identification price on installed count menus."""

from functools import cache
from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np

from ..fiftyfive import savedcount as lv


def covers(family):
    # Each successful set covers all pairs inside it, including clients with
    # at most one active game. Six singleton checks and 15 pair checks.
    required = [j for j in range(1, 64) if j.bit_count() <= 2]
    items = [s for s in family if not any(t != s and t & s == s for t in family)]
    by = {s: sum(1 << j for j, m in enumerate(required) if m & s == m) for s in items}

    @cache
    def best(m):
        if not m:
            return ()
        i = m & -m
        return min(
            (
                (s,) + f
                for s, b in by.items()
                if b & i and (f := best(m & ~b)) is not None
            ),
            key=len,
            default=None,
        )

    plan = best((1 << len(required)) - 1)
    return items, plan


def prepare(games):
    E, _, s = lv.pack(games)
    active = sorted({i for g in E for i in g})
    records = list(map(int, s.split()))
    pos = 1
    for _ in active:
        mask, n, k = records[pos : pos + 3]
        i = next(v[0] for j, v in enumerate(E) if len(v) == 1 and (mask >> j & 1))
        records[pos] = sum(1 << j for j in range(64) if j >> active.index(i) & 1)
        pos += 3 + n + 2 * k
    assert pos == len(records)
    return active, " ".join(map(str, records))


def solve(data):
    src = (
        Path(lv.__file__)
        .with_name("_savedcount.cpp")
        .read_text()
        .split("void table")[0]
    )
    src = (
        src.replace("using flags = uint32_t", "using flags = uint64_t")
        .replace("int bit;", "flags bit;")
        .replace(
            "constexpr flags ALL = (1u << K) - 1;", "constexpr flags ALL = ~flags(0);"
        )
    )
    src = src.replace(
        "if (v == u) {", "if (cap[v]>(u==1023?3:1))continue; if (v == u) {"
    )
    with TemporaryDirectory() as d:
        path = Path(d) / "q.cpp"
        path.write_text(src + Path(__file__).with_name("_clientmenus.cpp").read_text())
        exe = path.with_suffix("")
        check_output(["g++", "-std=c++20", "-O3", path, "-o", exe])
        val = check_output([exe], input=data, text=True)
    return np.fromstring(val, sep=" ", dtype=int).reshape(3, 11, 2, 2, 3, 64, 7)


def run(times, inputs):
    started = perf_counter()
    games = lv.build()
    active, data = prepare(games)
    V = solve(data)
    times["census"] = perf_counter() - started
    _, ok = lv.direct(games)

    def witness(key, s, a):
        h, q, f, b = key
        u, *C = V[key + (a, s)].tolist()
        C = [g for g in C if g]
        assert u >= 0 and sum(C) == (1 << min(6, u.bit_count() + 1)) - 1
        sizes = (3, 1, 0)
        fixed = 1 << q >> 1
        live = (
            [x | fixed for j in range(h + 1) for x in lv.stocks(j + 1)]
            if f
            else [fixed]
        )
        subset = [g for j, g in enumerate(active) if s >> j & 1]
        rows = []
        for block in [[g] for g in C] if b else [C]:
            legal = [
                v
                for v in range(1024)
                if v != u
                and v.bit_count() <= sizes[a]
                and all(ok(i, u, g, v) for i in subset for g in block)
            ]
            if sizes[a] == 1:
                permanent = next((v for v in legal if v & fixed == v), None)
                if permanent is not None:
                    legal = [permanent]
                else:
                    # Under up to h+1 losses h+2 distinct domains suffice.
                    by_domain = {}
                    for v in legal:
                        by_domain.setdefault((v.bit_length() - 1) // 2, v)
                    legal = list(by_domain.values())[: h + 2]
            rows.append([next(v for v in legal if v & x == v) for x in live])
        return [s, a, u, C, rows]

    details = []
    cost = []
    for key in product(range(3), range(11), range(2), range(2)):
        by = V[key][..., 0] >= 0
        prices = []
        for w in [[0], [1], [2], [0, 1, 2]]:
            items, plan = covers(np.flatnonzero(by[w].any(0)).tolist())
            prices.append(len(plan) if plan else 0)
        cost.append([*key, prices, items, plan])
        if plan and ((key[0] == 2 and key[1] > 0) or len(plan) == 1):
            details.append(
                [key, [witness(key, s, int(np.flatnonzero(by[:, s])[0])) for s in plan]]
            )
    for key, plans in details:
        if len(plans) == 1:
            h, q, f, b = key
            s, a, _u, _C, rows = plans[0]
            assert q == 7 and f and b and s == 63 and a == 1
            assert max(len(set(v)) for v in rows) == h + 2
    assert all(ok(i, 576, part, 128) for i in active for part in (1, 2, 4))
    return {
        "active": active,
        "cover": cost,
        "examples": details,
        "raw": [576, 128, 3, 4],
    }
