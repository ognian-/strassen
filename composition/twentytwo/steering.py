"""Evaluate the frozen incidence and alignment scores with no pruning."""

import json
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations
from time import perf_counter

from ..thirteen.matrix import encode, variants
from .compiler import library, live, menus, output, p


@cache
def alignment(x, y):
    return Fraction(
        sum(a * b for a, b in zip(x, y)) ** 2, sum(a * a for a in x) * sum(b * b for b in y)
    )


def signature(h, m):
    legs = list(zip(*(t for j, t in enumerate(h) if m >> j & 1)))
    freq = tuple(sum(sum(map(abs, x)) for x in leg) for leg in legs)
    return freq, sum(alignment(x, y) for leg in legs for x, y in combinations(leg, 2))


def summary(scores, lower=True):
    # Each row has an incidence stratum, a prediction and a measured price.
    sets = defaultdict(list)
    for i, (tag, s, c) in enumerate(scores):
        sets[tag].append((s, i, c if lower else -c))

    def evaluate(groups):
        count = ties = gap = missed = below = 0
        pair = None
        errors = []
        baseline = 0
        for k, v in groups.items():
            if len(v) < 2:
                continue
            count += 1
            top, i, a = min(v, key=lambda x: (-x[0], x[1]))
            _, j, b = min(v, key=lambda x: x[2])
            ties += sum(s == top for s, i, c in v) > 1
            baseline += v[0][2] - b
            if a != b:
                errors.append([i, [h for _, h, c in v if c < a]])
            missed += a != b
            gap += a - b
            below += sum(c < a for _, _, c in v)
            if a != b and not pair:
                pair = [i, j, str(top), str(scores[j][1]), a, b]
        return dict(
            groups=count,
            ties=ties,
            gap=gap,
            wrong=missed,
            missed=below,
            pair=pair,
            errors=errors,
            archive_regret=baseline,
        )

    return dict(conditioned=evaluate(sets), all=evaluate({0: sum(sets.values(), [])}))


def tensor(t):
    v = [0] * 9
    for x, y, z in t:
        m = sum(z << (9 * j) for j in range(9) if y >> j & 1)
        for i in range(9):
            if x >> i & 1:
                v[i] ^= m
    return v


def completion(terms, path):
    # Check a constructive upper bound. Combine only terms sharing two
    # whole factors. A failure to compress leaves completion open.
    rows = list(map(list, terms))
    for leg, u in path:
        for row in rows:
            if row[leg] & (u & -u):
                row[leg] ^= u
    target = tensor(rows)
    while True:
        before = len(rows)
        rows = [r for r in rows if all(r)]
        for i in range(3):
            groups = {}
            for term in rows:
                a, b, c = term[i:] + term[:i]
                groups[b, c] = groups.get((b, c), 0) ^ a
            rows = [[a, b, c][-i:] + [a, b, c][:-i] for (b, c), a in groups.items() if a]
        if len(rows) == before:
            break
    assert tensor(rows) == target
    return rows


def covers(inputs):
    out = {}
    examples = {}
    for k, h in variants():
        host = [list(map(int, l.split())) for l in encode(h).splitlines()]
        z = {}
        for panel in ["matrix", "nine", "deeper"]:
            data = json.loads((inputs / (panel + ".json")).read_text())[k]
            counts = Counter()
            for row in data:
                m = row[0]
                t = [r for j, r in enumerate(host) if m >> j & 1]
                if panel == "matrix":
                    _, reason, i, *_ = row
                    if reason or not row[8]:
                        continue
                    path = [((i + 1) % 3, row[8]), ((i + 2) % 3, row[9])]
                elif panel == "nine":
                    if not row[4]:
                        continue
                    reason = row[3]
                    path = list(zip(row[5:9:2], row[6:9:2]))
                else:
                    if not row[4]:
                        continue
                    reason = row[1]
                    path = list(zip(row[6:12:2], row[7:12:2]))
                result = completion(t, path)
                counts[len(result), int(bool(reason))] += 1
                assert not reason or len(result) > 14 - len(path)
                if len(result) <= 14 - len(path):
                    examples.setdefault(panel, [k, m, path, result])
            z[panel] = sorted(counts.items())
        out[k] = z
    return dict(hosts=out, examples=examples)


def dots(times):
    start = perf_counter()
    hosts, _ = library()
    lib, options = menus()
    # A single retained output and the adjacent dot, comparing the
    # first two addresses of each of the first five repeated margins.
    buckets = defaultdict(list)
    for j, keys, need in options[1]:
        tag = tuple(sum(sum(map(abs, e[i])) for e in keys) for i in [0, 1])
        buckets[tag].append((j, keys, need))
    menu = [
        (tag, *a)
        for tag, b in [(k, g) for k, g in buckets.items() if len(g) >= 2][:5]
        for a in b[:2]
    ]
    times["library"] = perf_counter() - start
    out = []
    times["alignment"] = times["direct"] = 0
    for h, host in enumerate(hosts):
        slots, _ = p.targets(host, 1, [], [])
        log = []
        scores = []
        for tag, j, keys, need in menu:
            t = perf_counter()
            hit = len(keys & slots.keys())
            angle = sum(
                (max(alignment(v, k[i]) for k in slots) for i, v in sorted(need)), Fraction(0)
            )
            times["alignment"] += perf_counter() - t
            t = perf_counter()
            r = p.program(host, 3, 1, [(1, j)], lib, output)
            times["direct"] += perf_counter() - t
            cost = r["adds"] + r["products"]
            assert r["products"] == len(slots) + 4 - hit
            scores.append((tag, hit * 10 + angle, cost))
            log.append([tag, j, hit, str(angle), cost, live(r)])
        out.append(dict(h=h, rows=log, **summary(scores)))
    return out


def run(times, inputs):
    t = perf_counter()
    panel = json.loads((inputs / "nine.json").read_text())
    masks = {}
    for k, h in variants():
        rows = []
        log = []
        for m, tag, prior, why, *_ in panel[k]:
            if not prior:
                a, s = signature(h, m)
                rows.append((a, s, int(bool(why))))
                log.append([m, a, str(s), why])
        masks[k] = dict(
            n=len(rows), rows=log, hits=sum(x[-1] for x in rows), **summary(rows, False)
        )
    times["mask_scores"] = perf_counter() - t
    t = perf_counter()
    cert = covers(inputs)
    times["completion"] = perf_counter() - t
    return dict(masks=masks, dots=dots(times), covers=cert)
