"""Evaluate the XXII gamma statistic conditional on both complete cone sizes."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentytwo.angles import GammaLaw, W, Z, counts
from ..twentytwo.rotations import a, check, extra, jobs


@cache
def score(x, y, z):
    law = GammaLaw(x, y, z)
    xx, yy, xy = [sum(law.degree_terms(u, v)) for u, v in [(Z, Z), (W, W), (Z, W)]]
    return xy * xy / Fraction(xx * yy) if xx and yy else None


def fresh(local=False):
    old = {frozenset(s) for row in [*jobs(), *extra()] for s in row[3:5]}
    pairs = list(a.cases())
    for i in range(16):
        v, w, x, y = [a.label(a.shapes(4)[i >> j & 1], 4 * j) for j in range(4)]
        l, r = [set(a.p.clades(t)[:-1]) for t in (((v, w), (x, y)), (((v, w), x), y))]
        if local:
            v = ((0, 1), 2)
            v1 = (0, (1, 2))
            u = w, (x, y)
            l, r = [set(a.p.clades(((t, 3), u))[:-1]) for t in (v, v1)]
            if i % 2:
                v = (0, 1)
                l, r = [
                    set(a.p.clades((t, u))[:-1]) for t in ((v, (2, 3)), ((v, 2), 3))
                ]
        if frozenset(l) in old or frozenset(r) in old:
            continue
        assert len(l - r) == len(r - l) == 1
        _, p, q, _ = pairs[i]
        yield i, p, q, l, r


def run(times, inputs):
    return {k: evaluate(k == "local") for k in ["root", "local"]}


def evaluate(local):
    # XXII's midpoint for the first squared angle, rounded to three decimal places.
    threshold = Fraction(97, 1000)
    groups = defaultdict(Counter)
    labels = Counter()
    errors = []
    samples = []
    no_variance = 0
    with TemporaryDirectory() as d:
        exe = a.build(d, "angles", Path(__file__).parent)
        for i, p, q, l, r in fresh(local):
            graphs = [l, r, l & r]
            text = "".join(
                " ".join(map(str, [p, q, len(g), *sorted(g)])) + "\n" for g in graphs
            )
            lines = check_output([exe], input=text, text=True).splitlines()
            assert len(lines) == 7350
            samples.append([i, p, q, sorted(l), sorted(r)])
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
                groups[x, y][h, forced, canonical] += 1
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
    assert samples
    return dict(
        graphs=samples,
        labels=labels,
        groups=out,
        zero_control=no_variance,
        pairs=[concord, discord, tie],
        misses=errors,
    )
