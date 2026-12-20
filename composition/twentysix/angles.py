"""Freeze a split by edit location, actual clade use and angle direction."""

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentythree.angles import a, check, counts, score
from .common import get


def fresh(position):
    pairs = list(a.cases())
    for i, shape in enumerate(a.shapes(6)[:12]):
        v = (0, 1)
        w = (2, (3, (4, 5)))
        x = (6, (7, (8, 9)))
        y = a.label(shape, 10)
        before = (v, w), (x, y)
        after = [
            (((v, w), x), y),
            ((v, ((2, 3), (4, 5))), (x, y)),
            ((v, w), (((6, 7), (8, 9)), y)),
        ][position]
        gs = [set(a.p.clades(t)[:-1]) for t in (before, after)]
        assert all(len(g) == 30 for g in gs) and len(gs[0] ^ gs[1]) == 2
        _, p, q, _ = pairs[i]
        yield i, p, q, *gs


def run(times, inputs):
    panel = get("angles")
    with ProcessPoolExecutor(max_workers=2) as pool:
        runs = [pool.submit(evaluate, bool(i), list(fresh(i))) for i in range(3)]
        data = [v.result() for v in runs]
    reports = []
    for group in data:
        learn = defaultdict(Counter)
        cases = group.pop("cases")
        for i, z, key, f, rule in cases:
            if i % 2 == 0:
                learn[key][f] += 1
        misses = []
        tally = Counter()
        for i, z, key, f, rule in cases:
            if i % 2:
                p = int(learn[key][1] > learn[key][0])
                tally[f, rule, p] += 1
                if f != p or f != rule:
                    misses.append([i, z, key, f, rule, p])
        reports.append(
            dict(
                train=[[k, v[0], v[1]] for k, v in sorted(learn.items())],
                table=sorted(tally.items()),
                errors=misses,
                **group,
            )
        )
    return dict(
        control={
            k: [a["pairs"], a["rule"], len(a["misses"])]
            for k, a in panel["hold"].items()
        },
        runs=reports,
    )


def evaluate(local, graphs0):
    # XXII's midpoint for the first squared angle, rounded to three decimal places.
    threshold = Fraction(97, 1000)
    cases = []
    groups = defaultdict(Counter)
    labels = Counter()
    strata = defaultdict(Counter)
    predictions = Counter()
    errors = []
    samples = []
    no_variance = 0
    with TemporaryDirectory() as d:
        exe = a.build(d, "angles", Path(__file__).parent.parent / "twentythree")
        for i, p, q, left, r in graphs0:
            left, r = set(left), set(r)
            lost, added = next(iter(left - r)), next(iter(r - left))
            graphs = [left, r, left & r]
            text = "".join(
                " ".join(map(str, [p, q, len(g), *sorted(g)])) + "\n" for g in graphs
            )
            lines = check_output([exe], input=text, text=True).splitlines()
            assert len(lines) == 7350
            samples.append([i, p, q, sorted(left), sorted(r)])
            for j in range(2450):
                rows = [list(map(int, s.split())) for s in lines[j::2450]]
                z = rows[0][0]
                assert all(t[0] == z for t in rows)
                paths = [
                    check(p, q, z, g, [t[k : k + 2] for k in range(2, len(t), 2)])
                    for g, t in zip(graphs[:2], rows)
                ]
                a0, b0, c0 = [u[1] for u in rows]
                assert c0 >= max(a0, b0)
                canonical = int(set(map(tuple, paths[0])) != set(map(tuple, paths[1])))
                if a0 != b0:
                    labels["price"] += 1
                    continue
                forced = int(c0 > a0)
                assert not forced or canonical
                cones = []
                for path, g in zip(paths, graphs):
                    v = counts(g, path)
                    cones.append([v[k] | g for k in [0, p, q, z]])
                x, y, h = zip(*((len(s), len(t), len(s & t)) for s, t in zip(*cones)))
                value = score(x, y, h)
                no_variance += score(x, x, x) is None
                assert value is not None
                use = (
                    sum(e[2] == lost for e in paths[0]),
                    sum(e[2] == added for e in paths[1]),
                )
                groups[x, y][h, forced, canonical] += 1
                strata[x, y, lost.bit_count(), added.bit_count(), canonical, use][
                    value, forced
                ] += 1
                rule = int(local and canonical and min(use) > 0 and value <= threshold)
                cases.append(
                    [i, z, (*use, canonical, int(value <= threshold)), forced, rule]
                )
                predictions[rule, forced] += 1
                assert not forced or min(use) > 0
                prediction = int(value > threshold)
                labels[f"{forced}/{canonical}/{prediction}"] += 1
                if prediction != forced:
                    errors.append([i, z, a0, c0])
    concord = discord = tie = 0
    out = []
    for (x, y), table in groups.items():
        scores = defaultdict(Counter)
        for (h, f, c), n in table.items():
            scores[f][score(x, y, h)] += n
        for high, s in scores[1].items():
            for low, t in scores[0].items():
                concord += s * t * (high > low)
                discord += s * t * (high < low)
                tie += s * t * (high == low)
        out.append(
            [x, y, [[*tag, n, str(score(x, y, tag[0]))] for tag, n in table.items()]]
        )
    split = Counter()
    for (_, _, left, r, t, u), tab in strata.items():
        for (v, f), n in tab.items():
            for (w, k), m in tab.items():
                if f > k:
                    split[left, r, t, u, (v > w) - (v < w)] += m * n
    assert samples
    return dict(
        graphs=samples,
        cases=cases,
        split=sorted(split.items()),
        rule=sorted(predictions.items()),
        labels=labels,
        groups=out,
        zero_control=no_variance,
        pairs=[concord, discord, tie],
        misses=errors,
    )
