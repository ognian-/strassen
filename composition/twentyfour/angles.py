"""Freeze a split by edit location, actual clade use and angle direction."""

from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentythree.angles import a, check, counts, score
from ..twentythree.angles import fresh as previous
from .common import get


def fresh(local=False, uneven=False):
    old = {frozenset(s) for row in [*previous(), *previous(True)] for s in row[3:5]}
    pairs = list(a.cases())
    for i in range(16):
        v, w, x, y = [a.label(a.shapes(4)[(i >> j & 1)], 4 * j) for j in range(4)]
        if uneven:
            # Use all shapes with 4,4,3,5 leaves rather than four equal blocks.
            if i >= 12:
                break
            x = a.label(a.shapes(3)[0], 8)
            y = a.label(a.shapes(5)[i // 4], 11)
        left, r = [
            set(a.p.clades(t)[:-1]) for t in (((v, w), (x, y)), (((v, w), x), y))
        ]
        if local:
            v = ((0, 1), 2)
            v1 = (0, (1, 2))
            u = w, (x, y)
            left, r = [set(a.p.clades(((t, 3), u))[:-1]) for t in (v, v1)]
            if i % 2:
                v = (0, 1)
                left, r = [
                    set(a.p.clades((t, u))[:-1]) for t in ((v, (2, 3)), ((v, 2), 3))
                ]

        def swap(s):
            return s ^ 96 if (s & 96) in (32, 64) else s

        if not uneven:
            left, r = ({swap(s) for s in g} for g in (left, r))
        if frozenset(left) in old or frozenset(r) in old:
            continue
        assert len(left - r) == len(r - left) == 1
        _, p, q, _ = pairs[i]
        yield i, p, q, left, r


def run(times, inputs):
    old = get("angles")
    pending = {}
    with ProcessPoolExecutor(max_workers=6) as pool:
        for k in ["root", "local"]:
            local = k == "local"
            pending[k] = dict(
                train=pool.submit(evaluate, local, old[k]["graphs"]),
                hold=pool.submit(evaluate, local),
                uneven=pool.submit(evaluate, local, list(fresh(local, True))),
            )
        out = {
            k: {s: t.result() for s, t in jobs.items()} for k, jobs in pending.items()
        }
    for k, item in out.items():
        train = item["train"]
        assert train["pairs"] == old[k]["pairs"] and train["labels"] == old[k]["labels"]
        assert len(item["uneven"]["graphs"]) == 12
    return out


def evaluate(local, graphs0=None):
    # XXII's midpoint for the first squared angle, rounded to three decimal places.
    threshold = Fraction(97, 1000)
    groups = defaultdict(Counter)
    labels = Counter()
    strata = defaultdict(Counter)
    predictions = Counter()
    errors = []
    samples = []
    no_variance = 0
    with TemporaryDirectory() as d:
        exe = a.build(d, "angles", Path(__file__).parent.parent / "twentythree")
        for i, p, q, left, r in graphs0 or fresh(local):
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
        split=sorted(split.items()),
        rule=sorted(predictions.items()),
        labels=labels,
        groups=out,
        zero_control=no_variance,
        pairs=[concord, discord, tie],
        misses=errors,
    )
