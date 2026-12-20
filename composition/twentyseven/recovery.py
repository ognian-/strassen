"""Two commitments, an orientation disclosed late, and one retained address."""

from collections import defaultdict, Counter
from itertools import combinations
import json
from time import perf_counter

from .common import get, XXV
from ..twentysix import recovery as r


def incidence(charts):
    # A chart address consists of an axis, slot and letter. Reading it before
    # a commitment costs one bit if its membership can vary on this family.
    groups = defaultdict(list)
    for d, groups0 in enumerate(charts[0][3]):
        for j in range(len(groups0)):
            for a in range(1, 7):
                for b in range(1, 7):
                    k = sum(
                        1 << h for h, c in enumerate(charts) if [a, b] in c[3][d][j]
                    )
                    groups[min(k, 63 ^ k)].append([d, j, a, b])
    return dict(groups)


def split(mask, p):
    return [v for v in [mask & p, mask & ~p] if v]


def restricted(mask, bits):
    return sorted({min(mask & p, mask & ~p) for p in bits})


def choices(mask, bits):
    options = []
    for p in restricted(mask, bits):
        parts = split(mask, p)
        informed = [m for v in parts for m in r.branch(v)]
        options.append([p, r.maximum(parts), r.maximum(informed)])
    return options


def minima(rows):
    # Only the separate b=0,1 slots may improve. Fused b=0 is identical.
    result = []
    for j in (1, 2):
        for b in (0, 1):
            values = [r[j][0][b] for r in rows]
            low = min(values)
            result.append(
                [low, [row[0] for row, cost in zip(rows, values) if cost == low]]
            )
    return result


def universal(p):
    # One Y instruction per allowance and upper bound on the wire size.
    # Any address in any cheaper chart must also fit this fixed menu.
    total = 0
    witnesses = []
    for prog in p["menus"]:
        b, s = prog["b"], prog["s"]
        legal = [r for r in p["cases"] if r["common"][0][b] <= s]
        masks = sorted({m for r in legal for m, _ in r["addresses"]})
        for m in masks:
            i = next(i for i, (q, bank) in enumerate(prog["X"]) if m & q == m)
            assert m == sum(1 << j for j, _ in prog["X"][i][1] if m >> j & 1)
            total += 1
        witnesses.append([b, s, len(legal), len(masks)])
    return witnesses, total


def lower(mask, p):
    # At allowance one a single chart, or a pair with opposite assignments,
    # already realizes the whole capacity bound with X fixed.
    charts = r.old.choices(mask)
    price = p[mask - 1]["common"][0][1]
    for n in (1, 2):
        for ids in combinations(charts, n):
            v = sum(1 << i for i in ids)
            case = p[v - 1]
            if case["common"][0][1] != price:
                continue
            if n == 1:
                return v
            if (v & r.YES) and (v & r.NO):
                assert case["lower"]
                assert all(row[1] == price - 1 for row in case["lower"])
                return v
    raise AssertionError(mask)


def universal_address(cases, bits):
    # Post hoc stronger question. The reader is now installed before
    # learning which family will be active.
    physical = sorted(k for k in bits if k)
    assert physical == [3, 12, 21]
    good = []
    missed = [[] for _ in range(32)]
    for w in cases:
        m = w["mask"]
        allowed = set.intersection(*(set(q[1]) for q in w["all_min"]))
        for k, failures in enumerate(missed):
            if min(k & m, ~k & m) not in allowed:
                failures.append(m)
        opts = [k for k in physical if m not in missed[k]]
        assert opts
        good.append(opts)
        full = r.maximum([1 << i for i in range(6) if m >> i & 1])
        for a, b in combinations(physical, 2):
            parts = [u for v in split(m, a) for u in split(v, b)]
            assert r.maximum(parts) == full
    clique = [1, 3, 4]
    for a, b in combinations(clique, 2):
        joint = r.maximum([(1 << a) | (1 << b)])
        separate = r.maximum([1 << a, 1 << b])
        assert joint[0][0] > separate[0][0]
    return dict(
        physical=physical, optimal=good, missed=missed, clique=clique, symbols=3
    )


def faulty_address(cases):
    # Post hoc transfer of the clock distance argument to readers
    # installed before the family is selected.
    def single(m):
        return r.maximum([1 << j for j in range(6) if m >> j & 1])

    edges = []
    for i, j in combinations(range(6), 2):
        m = (1 << i) | (1 << j)
        if r.maximum([m]) != single(m):
            edges.append([i, j])
    for w in cases:
        m = w["mask"]
        compatible = all(not (m >> i & 1 and m >> j & 1) for i, j in edges)
        if compatible:
            assert r.maximum([m]) == single(m)
    designs = []
    for k in (1, 2, 3):
        tests = ([3, 12, 21] * 2)[: (3 * k + 1) // 2]
        words = [sum((q >> j & 1) << i for i, q in enumerate(tests)) for j in range(6)]
        assert min((words[i] ^ words[j]).bit_count() for i, j in edges) == k
        read = []
        for answer in range(1 << len(tests)):
            for erase in range(len(tests)) if k == 2 else (None,):
                free = 0 if erase is None else 1 << erase
                m = sum(
                    1 << j
                    for j, x in enumerate(words)
                    if ((x ^ answer) & ~free).bit_count() <= (k - 1) // 2
                )
                if m:
                    assert r.maximum([m]) == single(m)
                    read.append([answer, erase, m])
        designs.append([k, tests, words, read])
    return dict(edges=edges, designs=designs)


def run(times, inputs):
    started = perf_counter()
    p = get("recovery")
    orig = get("recovery", XXV)
    r.replay(orig)
    menus = r.compile_all(orig)
    assert json.loads(json.dumps(menus)) == p["menus"]
    assert p["letters"] == [list(q) for q in r.FULL]
    for row in p["cases"]:
        mask = row["mask"]
        assert row["common"] == r.prices(r.canonical(mask))
        assert row["lower"] == r.obstruction(mask, row["common"], row["informed"])
    special = [row["mask"] for row in p["cases"] if any(a[3] for a in row["lower"])]
    assert len(special) == 8
    times["newton"] = perf_counter() - started
    started = perf_counter()
    groups = incidence(orig["charts"])
    fits, checks = universal(p)
    answer = []
    tally = Counter()
    for row in p["cases"]:
        mask = row["mask"]
        common, informed = row["common"], row["informed"]
        proof = lower(mask, p["cases"])
        physical = choices(mask, groups)
        arbitrary = choices(mask, range(32))
        a, b = minima(physical), minima(arbitrary)
        if a != b:
            assert all(x[0] >= y[0] for x, y in zip(a, b))
        # Capacity with a physical bit before committing X. Retaining it
        # only at Y or Z leaves the no-address cost unchanged.
        prices = common[0][:2] + informed[0][:2]
        tally[tuple(c - t[0] for c, t in zip(prices, a))] += 1
        answer.append(
            dict(
                mask=mask,
                certificate=proof,
                XY=common[0],
                XZ=common[0],
                YZ=informed[0],
                X_fused=common[1],
                physical=physical,
                all=arbitrary,
                physical_min=a,
                all_min=b,
            )
        )
    install = universal_address(answer, groups)
    faults = faulty_address(answer)
    times["address"] = perf_counter() - started
    return dict(
        special=special,
        charts=[[i, q] for i, q in sorted(groups.items())],
        universal=fits,
        masks=checks,
        installation=install,
        faults=faults,
        gaps=[[k, n] for k, n in sorted(tally.items())],
        cases=answer,
    )
