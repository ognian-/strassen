"""Physical retention through all two-row losses, with and without ties."""

import json
from collections import defaultdict
from itertools import combinations
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..campaign23 import ARCHIVE
from ..nine.matrix import build
from ..twentythree import rdic as previous


def optimum(v):
    return sum(1 << j for j, x in enumerate(v) if x == min(v))


def repairs(prices):
    # Restoring a missing row removes its address. All optima are retained.
    groups = [defaultdict(list), defaultdict(list)]
    for m, p in prices.items():
        if m.bit_count() != 2:
            continue
        regrets = {
            i: prices[m ^ (1 << i)][0] - min(prices[m ^ (1 << i)]) for i in previous.prev.indices(m)
        }
        winners = sum(1 << i for i, v in regrets.items() if v == min(regrets.values()))
        for g, key in zip(groups, ((p[0], p[9]), (p[9] - p[0],))):
            g[key].append([m, winners, sorted(regrets.items())])
    rows = []
    for group in groups:
        incompatible = 0
        example = None
        for key, panel in group.items():
            for a, b in combinations(panel, 2):
                if not a[1] & b[1]:
                    incompatible += 1
                    if example is None or bool(a[0] & b[0]) > bool(example[1][0] & example[2][0]):
                        example = [key, a, b]
        rows.append([len(group), incompatible, example])
    return rows


def spanning(pricing, forced, accepted):
    # Post-panel question from the common support calculation in packing.
    # Require the full row spans at both primes even after two losses.
    rows = [pricing.rows[b][i] for b, i in pricing.keys]
    parity = [sum((x & 1) << j for j, x in enumerate(v)) for v in rows]

    def binary(m):
        piv = {}
        for i, x in enumerate(parity):
            if m >> i & 1:
                continue
            while x:
                k = x & -x
                if k not in piv:
                    piv[k] = x
                    break
                x ^= piv[k]
        return len(piv)

    ternary = [tuple(sum((x % 3 == t) << j for j, x in enumerate(v)) for t in (1, 2)) for v in rows]

    def three(m):
        piv = {}
        for i, (a, b) in enumerate(ternary):
            if m >> i & 1:
                continue
            while a | b:
                t = (a | b) & -(a | b)
                if b & t:
                    a, b = b, a
                if t not in piv:
                    piv[t] = (a, b)
                    break
                c, d = piv[t]
                x, y = ~(a | b), ~(c | d)
                # (one mask,two mask) for the ternary row difference.
                a, b = (a & y) | (b & c) | (x & d), (b & y) | (a & d) | (x & c)
        return len(piv)

    ranks = {}
    edges = {}
    for h in range(4):
        for d in combinations(range(47), h):
            m = sum(1 << j for j in d)
            ranks[m] = binary(m)
            for j in d:
                if ranks[m] < ranks[m ^ 1 << j]:
                    edges.setdefault(j, m ^ 1 << j)
    needed = forced | sum(1 << j for j in edges)
    other = [j for j in range(47) if not needed >> j & 1]
    if len(other) > 8:
        raise ArithmeticError("support")
    full = (1 << 47) - 1
    tests = [d for d in ranks if d.bit_count() <= 2]
    targets = {d: three(d) for d in tests}
    checks = []
    for h in range(len(other), -1, -1):
        for missing in combinations(other, h):
            m = sum(1 << j for j in missing)
            mode = accepted.get(full ^ m, 0)
            bad = next((d for d in tests if binary(m | d) != ranks[d]), None)
            if bad is not None:
                checks.append([m, mode, 2, bad])
            elif mode:
                fail = next((d for d in tests if three(m | d) != targets[d]), None)
                checks.append([m, mode, 3 if fail is not None else 0, fail])
            else:
                checks.append([m, mode, 0, None])
        if any(s == 2 and f == 0 for m, s, f, d in checks):
            break
    return dict(
        binary=sorted(edges.items()),
        required=needed,
        ranks=[ranks[0], targets[0]],
        eligible=other,
        cases=checks,
    )


def run(times, inputs):
    started = perf_counter()
    pricing = previous.Pricing()
    base = json.loads((ARCHIVE / "rdic.json").read_text())
    old = base["physical"]["mask"]
    forced = base["levels"][1]["one"]["mask"]
    if forced.bit_count() != 28:
        raise ArithmeticError("forced")
    args = previous.packed(pricing) + f"{forced} {old}\n"
    with TemporaryDirectory(prefix="xxiv-digits-") as tmp:
        result = check_output([build(tmp, "rdic", Path(__file__).parent)], input=args, text=True)
    times["search"] = perf_counter() - started
    started = perf_counter()
    prices = {}
    panels = []
    sizes = []
    accepted = {}
    for row in result.splitlines():
        label, *fields = row.split()
        x, *v = map(int, fields)
        if label == "full":
            prices[x] = v
        elif label == "adequate":
            accepted[x] = v[0]
        elif label == "size":
            if sum(v[::2]) != comb(19, x - 28):
                raise ArithmeticError("coverage")
            sizes.append([x, *v])
        elif label == "mask":
            keep = x
            checks = []
            panels.append(dict(keep=keep, rows=keep.bit_count(), cases=checks))
        elif label == "test":
            checks.append([x, *v])
        elif label == "work":
            work = [x, *v]
        else:
            raise ArithmeticError("output")
    winners = {m: optimum(p) for m, p in prices.items()}
    if winners != {m: w for m, w in base["winners"] if m.bit_count() <= 2}:
        raise ArithmeticError("XXIII")
    for item in base["levels"][1]["one"]["forced"]:
        i, m = item
        if winners[m] & winners[m ^ (1 << i)]:
            raise ArithmeticError("edge witness")
    if len(accepted) != sum(v[3] + v[5] for v in sizes):
        raise ArithmeticError("adequate")
    robust = spanning(pricing, forced, accepted)
    times["support"] = perf_counter() - started
    started = perf_counter()
    cache = {}
    direct = set()
    for i, panel in enumerate(panels):
        by_key = {}
        keep = panel["keep"]
        wrong = extra = 0
        for m, w, v in panel["cases"]:
            key = keep & ~m
            if key not in cache:
                costs = pricing.costs([x for j, x in enumerate(pricing.keys) if not key >> j & 1])
                cache[key] = optimum(costs), min(costs)
            if cache[key] != (w, v):
                raise ArithmeticError("integer check")
            direct.add(key)
            wrong += int(not winners[m] & w)
            extra += int(w != winners[m])
            by_key[key] = by_key.get(key, w) & w & winners[m]
        panel.update(
            wrong=wrong,
            altered=extra,
            readings=len(by_key),
            empty=sum(t == 0 for t in by_key.values()),
        )
        if (i and panel["empty"]) or (i == 2 and panel["altered"]):
            raise ArithmeticError("policy")
    times["verify"] = perf_counter() - started
    return dict(
        forced=forced,
        work=work,
        rows=sizes,
        results=panels,
        direct=len(direct),
        repairs=repairs(prices),
        spanning=robust,
    )
