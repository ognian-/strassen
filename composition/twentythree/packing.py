"""Repair the original ordered chart decision without reselecting its left flag."""

from collections import Counter
from functools import cache
from itertools import combinations, product
from time import perf_counter

from ..eleven.digits import layers
from ..twentytwo.packing import flag, pair
from ..twentytwo.rdic import LITERAL, dataset
from .rdic import CRITICAL, Pricing


def summary(p, prices):
    """The first two rules disclose the reveal and just the context, respectively."""
    branch = p.branch
    weighted = [tuple(z * w for z in row) for row, (_, _, w) in zip(prices, branch, strict=True)]
    informed = sum(map(min, weighted))
    contexts = sorted({h for h, b, w in branch})
    contextual = sum(
        min(map(sum, zip(*(v for v, (c, _, _) in zip(weighted, branch) if c == h))))
        for h in contexts
    )
    totals = tuple(map(sum, zip(*weighted)))
    common = min(totals)
    assert informed <= contextual <= common
    return (informed, contextual, common), totals


def oracle(p, drops, joint):
    """No incremental flag or price cache. Rebuild integer witness eliminations."""

    @cache
    def fresh(bases):
        raw = [v for i in bases for j, v in enumerate(p.rows[i]) if (i, j) not in drops]
        if joint or len(bases) == 1:
            return flag(layers(raw, p.n)[0])
        return flag([sum(cut, ()) for cut in zip(*(fresh((i,)) for i in bases))])

    return tuple(
        tuple(pair(fresh((i, h)), fresh((j, h, b)), p.n)[0] for i, j in p.pairs)
        for h, b, w in p.branch
    )


def audit(results, single):
    """All triple repairs use only child prices. Include noncritical triples."""
    data = {drops: values for drops, values, *_ in results}
    keys = sorted({k for pair in data for k in pair})
    assert all(v[2] == max(0, -v[3]) for v in single.values())
    omitted = [[pair, v] for pair, v in data.items() if v[2] > max(0, -v[3])]
    hist = Counter()
    errors = []
    for drops in combinations(keys, 3):
        children = {k: data[tuple(x for x in drops if x != k)] for k in drops}
        choice = min(children, key=lambda x: (-children[x][3], x))
        loss = children[choice][2] - min(y[2] for y in children.values())
        hist[loss] += 1
        if loss:
            errors.append([drops, choice, loss, [children[k] for k in drops]])
    return dict(omitted=omitted, histogram=sorted(hist.items()), errors=errors)


def run(times, inputs):
    p = Pricing()
    assert p.n == 46 and sum(w for _, _, w in p.branch) == 276
    all_keys = tuple(dataset())
    assert len(all_keys) == 50 and set(p.keys) <= set(all_keys)
    tables = []
    for joint in (True, False):
        start = perf_counter()

        @cache
        def state(drops):
            return summary(p, p.prices(drops, joint))

        def assess(drops):
            return state(tuple(sorted(k for k in drops if k in p.keys)))

        _, base = assess(())
        winner, rival = sorted(range(len(base)), key=lambda j: (base[j], j))[:2]
        gap = base[rival] - base[winner]
        assert gap > 0

        def record(drops):
            values, totals = assess(drops)
            return [
                values,
                [i for i, t in enumerate(totals) if t == min(totals)],
                totals[winner] - min(totals),
                totals[rival] - totals[winner],
            ]

        single = {k: record((k,)) for k in all_keys}

        def priority(k):
            # Smallest surviving gap means largest damage by dropping this row.
            return single[k][3], k

        results, count = [], Counter()
        for drops in combinations(sorted(p.keys), 2):
            first, second = sorted(drops, key=priority)
            both, repaired = record(drops), single[second]
            natural = single[drops[1]]
            best = min(single[first][2], single[second][2])
            assert best <= repaired[2]
            count["lost"] += both[2] > 0
            count["restored"] += both[2] > 0 and not repaired[2]
            count["created"] += not both[2] and repaired[2] > 0
            count["reversed"] += drops[0] != first
            count["misses"] += repaired[2] > best
            count["natural_misses"] += natural[2] > best
            count["regret"] += repaired[2] - best
            count["natural_regret"] += natural[2] - best
            count["minimum"] += best
            count["context_gap"] += both[0][2] > both[0][1]
            count["reveal_gap"] += both[0][1] > both[0][0]
            results.append([drops, both, first, repaired[2] - best, natural[2] - best])
        histories = []
        for literal, critical in product(LITERAL, CRITICAL):
            final = [[k, record((k, critical))] for k in all_keys if k != critical]
            histories.append(
                [
                    literal,
                    critical,
                    single[literal],
                    record((literal, critical)),
                    single[critical],
                    final,
                ]
            )
        times[str(joint) + "_decisions"] = perf_counter() - start
        challenge = Counter()
        examples = {}
        start = perf_counter()
        # A third erasure leaves exactly the already-computed two-erasure
        # children after one repair. Also measure the unrepaired decision.
        for drops in combinations(sorted(p.keys), 3):
            if not set(drops).intersection(CRITICAL):
                continue
            costs = p.costs(drops, joint)
            choices = {k: record(tuple(x for x in drops if x != k)) for k in drops}
            target = min(row[2] for row in choices.values())
            challenge["trials"] += 1
            challenge["lost"] += costs[winner] != min(costs)
            challenge["irreparable"] += target > 0
            challenge["unavoidable"] += target
            for name, first in (
                ("lex", drops[0]),
                ("frozen", min(drops, key=priority)),
                ("gap", min(drops, key=lambda k: (-choices[k][3], k))),
            ):
                penalty = choices[first][2] - target
                challenge[name + "_miss"] += penalty > 0
                challenge[name + "_excess"] += penalty
                if penalty and name not in examples:
                    examples[name] = [drops, first, [choices[k] for k in drops], costs]
        times[str(joint) + "_triples"] = perf_counter() - start
        start = perf_counter()
        checks = [
            (),
            *((k,) for k in CRITICAL),
            *[tuple(sorted((k, l))) for k, l in product(CRITICAL, LITERAL)],
        ]
        for drops in checks:
            assert oracle(p, drops, joint) == p.prices(drops, joint)
        times[str(joint) + "_direct"] = perf_counter() - start
        tables.append(
            dict(
                joint=joint,
                costs=base,
                winner=winner,
                rival=rival,
                gap=gap,
                single=[[k, single[k]] for k in sorted(all_keys, key=priority)],
                counts=count,
                pairs=results,
                histories=histories,
                checked=checks,
                challenge=challenge,
                examples=examples,
                audit=audit(results, single),
            )
        )
        state.cache_clear()
    return dict(order=p.pairs, branches=p.branch, tables=tables)
