"""One name before seating. A second name after a first retirement."""

import json
import shutil
import subprocess
from collections import Counter
from functools import cache
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory


def source():
    src = Path(__file__).parents[1].joinpath("fiftysix/_partial.cpp").read_text()
    i = src.index("    for (guard = 1;")
    j = src.index("  }\n};", i)
    src = src[:i] + Path(__file__).with_suffix(".cpp").read_text() + src[j:]
    assert src.count("1 << g.end()") == 4
    src = src.replace("1 << g.end()", "terminal(g)")
    i = src.index("struct Game")
    return (
        src[:i]
        + """
int terminal(Plan g){
    int i=g.end()==1+g.c?0:g.end()-2-4*g.c;
    assert(i>=0&&i<5);
    unsigned bits=0;
    for(int v=0;v<32;v++)if(v>>i&1) bits|=1u<<v;
    return bits;
}
"""
        + src[i:]
    )


def price(stocks, indices):
    tasks = "".join(" ".join(map(str, stocks[i]["case"])) + "\n" for i in indices)
    with TemporaryDirectory() as d:
        path = Path(d) / "prefix"
        subprocess.run(
            [
                shutil.which("clang++") or "g++",
                "-std=c++20",
                "-O2",
                "-x",
                "c++",
                "-",
                "-o",
                path,
            ],
            input=source(),
            text=True,
            check=True,
        )
        tables = subprocess.check_output([path], text=True, input=tasks).splitlines()
    result = []
    layer = []
    for line in tables:
        if line == "END":
            result.append(layer)
            layer = []
            continue
        t, b, z, out, n, *raw = map(int, line.split())
        assert len(raw) == 6 * n
        if t == len(layer):
            layer.append([])
        layer[t].append((b, z, out, [raw[i : i + 6] for i in range(0, len(raw), 6)]))
    assert len(result) == len(indices) and not layer
    return dict(zip(indices, result, strict=True))


def old():
    return json.loads(
        Path(__file__)
        .parents[2]
        .joinpath("artifacts/campaign59/retirement.json")
        .read_text()
    )["stocks"]


def active(data):
    return [
        i
        for i, r in enumerate(data)
        if any(any(x.bit_count() > 1 for x in t["minimal"]) for t in r["hidden"])
    ]


def maxima(law):
    good = [not any(c & r == c for c in law["minimal"]) for r in range(2048)]
    assert sum(good) == 2048 - law["count"]
    pair = [r for r in [144, 640] if good[r]]
    assert [int(not good[r]) for r in [144, 640]] == law["public"]
    assert good[unions(pair)[-1]] and not law["blind_pair"]
    return [
        r
        for r, g in enumerate(good)
        if g and all(not good[r | (1 << i)] for i in range(11) if r >> i & 1 == 0)
    ]


def unions(masks):
    result = [0]
    for m in masks:
        result.extend([v | m for v in result])
    return result


def covers(cost, L=1):
    """Minimum number of blocks with success threshold <= L, plus a witness."""
    dp = [0]
    use = [()]
    for m in range(1, len(cost)):
        if cost[m] <= L:
            dp.append(1)
            use.append((m,))
            continue
        p = m & (m - 1)
        best = 99
        word = ()
        j = p
        while j:
            if cost[m ^ j] <= L and dp[j] + 1 < best:
                best = dp[j] + 1
                word = (*use[j], m ^ j)
                if best == 2:
                    break
            j = (j - 1) & p
        dp.append(best)
        use.append(word)
    return dp, use


def prices(U, cost):
    n = len(U)
    histories = []
    for b in range(1, n + 1):
        a, w = covers(cost, b)
        capped = [x if i.bit_count() <= b else 99 for i, x in enumerate(cost)]
        z, m = covers(capped, b)
        histories.append([b, a[-1], w[-1], z[-1], m[-1]])
    assert histories[0][1] == n and histories[-1][1] == histories[-1][3]
    assert all(x <= z for _, x, _, z, _ in histories)
    return histories


def split(layer, r, id, g):
    law = r["hidden"][id]
    U = maxima(law)
    E = unions(U)
    n = len(E)
    v = law["price"]

    @cache
    def branch(c, mask):
        observed = [((u >> (1 + c)) & 1) | (((u >> (3 + 4 * c)) & 15) << 1) for u in E]
        costs = [99 if mask >> s & 1 else 1 for s in observed]
        return covers(costs)[0]

    future = {}
    policy = {}
    for t, seats in reversed(list(enumerate(layer))):
        policy[t] = {}
        current = {}
        for back, z, out, calls in seats:
            if t == len(layer) - 1:
                tail = [99 if (u & 1) and v == 0 else 0 for u in E]
            else:
                if out not in future:
                    continue
                tail = future[out]
            if any(row[2 + 2 * id] > v for row in calls):
                continue
            tight = {(row[0], row[3 + 2 * id]) for row in calls if row[2 + 2 * id] == v}
            cost = list(tail)
            for args in sorted(tight):
                f = branch(*args)
                cost = [max(x, y) for x, y in zip(cost, f, strict=True)]
            policy[t][z] = cost
            if back in current:
                current[back] = [
                    min(x, y) for x, y in zip(current[back], cost, strict=True)
                ]
            else:
                current[back] = cost
        future = current
    f = future[0]
    assert all(f[1 << j] <= 1 for j in range(len(U)))
    opening = [
        [z, [i for i in range(len(U)) if cost[1 << i] <= 1], cost[-1]]
        for z, cost in sorted(policy[0].items())
    ]
    assert set(law["seat_full"]) == {z for z, m, _ in opening if len(m) == len(U)}
    hist = prices(U, f)
    # First obstruction to joint disclosure. Compare cheapest service when the
    # suffix is public only at the first retirement, versus at the original seat.
    sets = [sum(1 << j for j in m) for _, m, _ in opening]
    post = covers([1 if any(i | s == s for s in sets) else 99 for i in range(n)])[0][-1]
    result = {
        "maximal": U,
        "seat": opening,
        "afterseat": post,
        "late": hist,
        "profiles": sorted(Counter(f[1:]).items()),
    }
    if g in (0, 7):
        result["trail"] = []
        # Per early group, choose one legal layout thread before any first loss.
        seen = set()
        for b, _, family, _, _ in hist:
            for names in family:
                if names in seen:
                    continue
                seen.add(names)
                target = f[names]
                track = []
                prev = 0
                for t, seats in enumerate(layer):
                    _, z, nextword, calls = next(
                        item
                        for item in seats
                        if item[0] == prev
                        and item[1] in policy[t]
                        and policy[t][item[1]][names] <= target
                    )
                    responses = []
                    for row in calls:
                        charge, mask = row[2 + 2 * id : 4 + 2 * id]
                        if charge == v:
                            c = row[0]
                            costs = branch(c, mask)
                            groups = covers(costs)[1][names]
                            assert len(groups) <= target
                            responses.append([*row[:2], mask, groups])
                    track.append([z, responses])
                    prev = nextword
                result["trail"].append([names, target, track])
    return result


def run(snapshot=None):
    data = old()
    panels = snapshot if snapshot is not None else price(data, active(data))
    out = []
    tariff = Counter()
    for g, r in enumerate(data):
        row = []
        for mode, id in product(["hidden", "told"], range(2)):
            law = r[mode][id]
            U = maxima(law)
            n = len(U)
            if mode == "hidden" and n > 1:
                item = split(panels[g], r, id, g)
            else:
                item = {
                    "maximal": U,
                    "late": [
                        [
                            b,
                            n,
                            [1 << i for i in range(n)],
                            n,
                            [1 << i for i in range(n)],
                        ]
                        for b in range(1, n + 1)
                    ],
                }
            row.append(item)
            tariff[mode, id, n, item["late"][-1][1]] += 1
        out.append([g, r["case"], row])
    return {"records": out, "types": sorted([*k, v] for k, v in tariff.items())}
