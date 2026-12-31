"""Prospective reuse with a multistage sign and hereditary clade loss."""

from functools import cache
from pathlib import Path
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import process_time
from unittest.mock import patch

from ..fiftyeight.choicesreuse import cohort58, lv
from ..fiftyseven.choicespilots import SEQUENCE, bill, pilot
from ..fiftyseven.rightsets import read
from ..fiftysix.anglepick import expose, fit


def fresh():
    choices = cohort58()
    used = {tuple(x) for i, x in choices}
    gen = Random(592021)
    i = 0
    while len(choices) < 106:
        z = list(range(16))
        gen.shuffle(z)
        if tuple(z) not in used and lv._angles.eligible(z):
            choices.append((i, z))
            used.add(tuple(z))
        i += 1
    plan = []
    data = []
    with patch.object(lv._angles, "choices", return_value=choices):
        for j in range(450, 454):
            for i, (z, items) in enumerate(lv.sectors.read(j)):
                ((k, (_, (_, b))),) = [
                    (k, v) for k, v in enumerate(items) if v[1][0] == lv._angles.KEY
                ]
                assert z[5 + k] == items[k][0][3][-1] == z[35 + k]
                data.append(" ".join(map(str, [*z[:2], 3 + k, *z[2:]])))
                plan.append([j, i, k, b])
    with TemporaryDirectory() as d:
        src = Path(__file__).parents[1] / "fiftyeight" / "_choicessector.cpp"
        exe = Path(d) / "contrast"
        check_output(["g++", "-std=c++20", "-O2", str(src), "-o", str(exe)])
        result = check_output(
            [str(exe)], input="\n".join(data) + "\n", text=True
        ).splitlines()
    out = {j: [[] for _ in range(5)] for j in range(450, 454)}
    audit = []
    for row, line in zip(plan, result, strict=True):
        j, i, k, b = row
        a, c, v = map(int, line.split())
        assert 0 <= c <= a <= 2450 and a
        out[j][b].append((v > 0) - (v < 0))
        audit.append([*row, a, c, v])
    assert len(audit) == 56
    return choices[-2:], list(out.items()), audit


def training(ordered, even):
    if even:
        ordered = [(i, [z[::2] + z[1::2] for z in chart]) for i, chart in ordered]
    train = [expose(ordered[:64], r) for r in range(2)]
    fits = []
    for group in (train[0] + train[1], *train):
        fits.append([fit([x[q] for x in group], 7, 1) for q in range(5)])

    def tag(chart):
        data = []
        for i in range(12):
            g, j = divmod(i, 4)
            values = [fits[g][k](x, j) for k, (x, z) in enumerate(chart)]
            fee = int(j >= 2) + sum(a[1] for a in values)
            reuse = sum(
                1 << l for l, (k, t) in enumerate(SEQUENCE) if t and values[k][1]
            )
            data.append((bill((fee, [a[0] for a in values]), chart, 7), reuse))
        return pilot(chart), data

    observed = list(map(tag, train[0] + train[1]))
    held = [
        list(map(tag, expose(ordered[k:l], r)))
        for k, l in ((64, 96), (96, None))
        for r in range(2)
    ]

    def price(s, i, mask, reuse):
        x, b = s[1][i]
        refund = (b & mask).bit_count() if reuse else 0
        return x + mask.bit_count() - refund, refund

    @cache
    def grow(ids, mask, left, reuse):
        stop, choice = min(
            (sum(price(observed[u], i, mask, reuse)[0] for u in ids), i)
            for i in range(12)
        )
        leaf = {"stop": choice, "cost": stop}
        if left:
            for j in range(10):
                if mask >> j & 1:
                    continue
                groups = {}
                for u in ids:
                    groups.setdefault(observed[u][0][j], []).append(u)
                if len(groups) == 1:
                    continue
                branches = {
                    k: grow(tuple(g), mask | 1 << j, left - 1, reuse)
                    for k, g in groups.items()
                }
                cost = sum(z["cost"] for z in branches.values())
                if cost < leaf["cost"]:
                    leaf = {
                        "stop": choice,
                        "cost": cost,
                        "ask": j,
                        "branches": branches,
                    }
        return leaf

    def deploy(s, t, reuse):
        mask = missing = blank = 0
        while "ask" in t:
            j = t["ask"]
            mask |= 1 << j
            key = s[0][j]
            blank += int(key == ".")
            if key not in t["branches"]:
                missing += 1
                break
            t = t["branches"][key]
        cost, refund = price(s, t["stop"], mask, reuse)
        return [cost, mask.bit_count(), refund, blank, missing]

    def trial(k, r):
        tree = grow(tuple(range(len(observed))), 0, k, r)
        assert tree["cost"] == sum(deploy(s, tree, r)[0] for s in observed)
        return [
            k,
            r,
            tree,
            [
                list(map(sum, zip(*(deploy(s, tree, r) for s in panel), strict=True)))
                for panel in held
            ],
        ]

    rows = [trial(k, r) for k in range(4) for r in (False, True)]
    grow.cache_clear()
    return rows


def quotient():
    tree = ((1, (2, 4)), (8, (16, 32)))
    inf = 1000
    clades = []

    def union(t):
        m = t if isinstance(t, int) else sum(map(union, t))
        if m != 63:
            clades.append(m)
        return m

    union(tree)

    def distance(t, dead):
        if isinstance(t, int):
            h = inf if t in dead else 1
            return t, {(0, 0): 0, (t, t): 0, (t, 0): h, (0, t): h}
        l, x = distance(t[0], dead)
        r, y = distance(t[1], dead)
        z = {
            (a + c, b + d): min(inf, h + k)
            for (a, b), h in x.items()
            for (c, d), k in y.items()
        }
        m = l + r
        if m != 63 and m not in dead:
            z = {
                (a, b): min(h, z[a, 0] + 1 + z[m, b], z[a, m] + 1 + z[0, b])
                for (a, b), h in z.items()
            }
        return m, z

    def actual(dead):
        _, val = distance(tree, dead)
        matrix = []
        for i in range(32):
            d = [inf] * 32
            d[i] = 0
            queue = [i]
            for a in queue:
                for m in set(clades) - dead:
                    if a & m in (0, m):
                        b = min(a ^ m, a ^ m ^ 63)
                        if d[b] == inf:
                            d[b] = d[a] + 1
                            queue.append(b)
            assert all(d[j] == min(val[i, j], val[i, 63 ^ j]) for j in range(32))
            matrix.extend([d[j] for j in range(i)])
        return matrix

    initial = actual(set())

    def change(a, b):
        assert all(x <= y for x, y in zip(a, b, strict=True))
        return [
            sum(x < y < inf for x, y in zip(a, b, strict=True)),
            sum(x < y == inf for x, y in zip(a, b, strict=True)),
            sum(y - x for x, y in zip(a, b, strict=True) if y < inf),
        ]

    data = []
    for k in clades:
        direct = actual({k})
        closure = actual({m for m in clades if not m & ~k})
        data.append(
            [
                k,
                change(initial, direct),
                change(initial, closure),
                change(direct, closure),
            ]
        )
    return data


def run(times=None, inputs=None):
    t = process_time()
    seed, data, audit = fresh()
    z = read("angleseries")["ordered"][:64] + read("choicesreuse", 58)["extra"] + data
    assert len(z) == 100
    table = [training(z, b) for b in (False, True)]
    if times is not None:
        times["angles"] = process_time() - t
    return {
        "draw": seed,
        "audit": audit,
        "fresh": data,
        "policy": table,
        "closures": quotient(),
    }
