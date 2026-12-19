"""Frozen first-step decoder on extensions of the legal Walsh graph."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output
from collections import Counter
from itertools import combinations
from random import Random
from ..eight import legal as l
from ..nine.matrix import build
from ..schedule_pilot import ARCHIVE
from functools import lru_cache


def configurations():
    for config in l.configurations():
        cost, moves = l.describe(config)
        yield ("double" if config[1] else "patch", config, cost, moves)
    rng = Random(1707)
    for h in range(23):
        options = [c for c in l.configurations() if c[0] == h and not c[1]]
        for x, y in rng.sample(list(combinations(options, 2)), 8):
            moves = l.describe(x)[1] + l.describe(y)[1][-1:]
            yield ("two", (h, 0, [x[2], y[2]]), 10, moves)


def pack(t):
    return sum(x << (7 * i) for i, x in enumerate(t))


def refit_cost(differences):
    diffs = sorted(differences)
    full = (1 << len(diffs)) - 1
    span = {0: ()}
    for j in range(56):
        col = sum((d >> j & 1) << i for i, d in enumerate(diffs))
        for v, a in list(span.items()):
            if v ^ col not in span or len(span[v ^ col]) > len(a) + 1:
                span[v ^ col] = a + (j,)
    residual = min((full ^ (u | v)).bit_count() for u in span for v in span)
    if not residual:
        raise ArithmeticError("two parities suffice")
    return dict(differences=diffs, patterns=len(span), miss=residual)


def run(times, inputs):
    pilot = json.loads((inputs / "schedule_pilot.json").read_text())["trees"]
    rule = pilot["measurements"]
    masks = [sum(1 << j for j in g) for g in rule["parity"]]
    raw = sum(1 << j for j in rule["raw"])
    ps = list(l.placements())
    cfg = list(configurations())
    args = [str(len(cfg)) + " " + str(len(ps))]
    args.extend(" ".join(map(str, order)) for ts, order in ps)
    for kind, (_, y, _), cost, moves in cfg:
        args.append(" ".join(map(str, [y, len(moves), *(w for pair in moves for w in pair)])))
    with TemporaryDirectory() as d:
        result = check_output(
            [build(d, "trees", Path(__file__).parent)], input="\n".join(args) + "\n", text=True
        )
    stats = {kind: Counter(configs=n) for kind, n in Counter(r[0] for r in cfg).items()}

    def frozen(diff):
        return any((m & diff).bit_count() % 2 for m in masks)

    diffs = set()
    examples = {}
    groups = {}
    saved = {
        json.dumps(r["config"]): r["prices"]
        for r in json.loads((ARCHIVE / "campaign8/legal.json").read_text())["samples"]
    }
    for row in result.splitlines():
        k, i, j, a, b, shared = map(int, row.split())
        kind, cfg0, setup, _ = cfg[k]
        stats[kind]["pairs"] += 1
        stats[kind]["unequal"] += a != b
        stats[kind]["common"] += shared
        if json.dumps(cfg0) in saved:
            prices = saved[json.dumps(cfg0)]
            if (a + setup, b + setup) != (prices[i], prices[j]):
                raise ArithmeticError("VIII")
            stats[kind]["checks"] += 1
        if shared:
            continue
        diff = pack(ps[i][1]) ^ pack(ps[j][1])
        diffs.add(diff)
        groups.setdefault(k, []).append([i, j, a, b])
        stats[kind]["miss"] += not frozen(diff)
        stats[kind]["raw_miss"] += not (diff & raw)
        if not frozen(diff) and kind not in examples:
            example = dict(config=cfg0, ids=[i, j], changes=[a, b], difference=diff)
            if kind != "two":
                pair = [l.schedule(cfg0, ps[z][0]) for z in (i, j)]
                if [r["core"] for r in pair] != [a + setup, b + setup]:
                    raise ArithmeticError("replay")
                example["programs"] = pair
            examples[kind] = example
    rotations = []
    for j in range(8):

        def rotate(x):
            return l.normalize(8, ((x << j) | (x >> (8 - j))) & 255)

        labels = [pack(map(rotate, t)) for _, t in ps]
        rotations.append(
            sum(
                not frozen(labels[a] ^ labels[b])
                for _, _, ids in pilot["matches"]
                for a, b in combinations(ids, 2)
            )
        )

    @lru_cache(None)
    def query(items):
        if len(items) <= 1:
            return (0, None)
        best = (57, None)
        for j in range(56):
            a = tuple(w for w in items if w >> j & 1)
            b = tuple(w for w in items if not w >> j & 1)
            if a and b:
                best = min(best, (1 + max(query(a)[0], query(b)[0]), j))
        return best

    adaptive = Counter()
    for k, edges in groups.items():
        links = {}
        for i, j, a, b in edges:
            links.setdefault(i, set()).add(j)
            links.setdefault(j, set()).add(i)
        while links:
            i = next(iter(links))
            ids = links[i] | {i}
            for h in ids:
                if links.pop(h) | {h} != ids:
                    raise ArithmeticError("non-clique")
            cost, j = query(tuple(pack(ps[h][1]) for h in sorted(ids)))
            adaptive[len(ids), cost] += 1
    refit = refit_cost(set(rule["differences"]) | diffs)
    return dict(
        adaptive=[[*k, n] for k, n in sorted(adaptive.items())],
        refit=refit,
        stats=stats,
        rotations=rotations,
        examples=examples,
        differences=sorted(diffs),
        conflicts=groups,
    )
