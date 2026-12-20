"""Adaptive two-leg questions on all labelled-orbit representatives of the two thin panels."""

from collections import Counter, defaultdict
from functools import cache

from ..geometry import evaluate, indices
from ..lift import coefficients, lift
from ..marked_frames import companion
from ..panels import bits
from ..rectangular import oracle, tables
from ..search import minimum_recipes


def common(options, states):
    witness = options[states[0]]
    for i in states[1:]:
        witness &= options[i]
    return witness


def minimax(family, options, questions):
    """Options are masks of complete witnesses acceptable at the hidden leaf."""
    @cache
    def choose(states):
        if common(options, states):
            return 0, -1
        moves = []
        for pos, test in enumerate(questions):
            yes = tuple(i for i in states if family[i] & test)
            if yes and len(yes) != len(states):
                no = tuple(i for i in states if not family[i] & test)
                moves.append((1 + max(choose(yes)[0], choose(no)[0]), pos))
        return min(moves)

    def decode(states, left):
        depth, pos = choose(states)
        assert depth <= left
        if pos < 0:
            answer = next(indices(common(options, states)))
            assert all(options[i] >> answer & 1 for i in states)
            return [-1, answer]
        return [pos, *[decode(tuple(i for i in states if bool(family[i] & questions[pos]) == val),
                              left-1) for val in (False, True)]]

    states = tuple(range(len(family)))
    depth = choose(states)[0]
    tree = decode(states, depth)
    return depth, tree


def menu(shape, t, recipes, cost, signed, offset):
    mode = shape.index(4)
    companions = [sorted(companion(x, shape, mode) for x in r) for r in recipes]
    labels = sorted(set().union(*companions))
    masks = [sum(1 << labels.index(x) for x in row) for row in companions]
    assert len(set(masks)) == len(masks)
    # Bound exact adaptive search by rotating a ten-question menu. All other
    # bits are disclosed before the decision. Positive marks of odd support
    # weight must remain even when a different completion is selected.
    menu = (labels[offset:] + labels[:offset])[:10]
    probes = [1 << labels.index(x) for x in menu]
    retained = sum(1 << j for j, x in enumerate(labels) if x.bit_count() & 1)
    groups = defaultdict(list)
    for i, mask in enumerate(masks):
        groups[mask & ~sum(probes)].append(i)
    fail = 1 << len(masks)
    by_name = defaultdict(list)
    for i, mask in enumerate(masks):
        required = mask & retained
        solutions = [j for j, m in enumerate(masks) if signed[j] and required & ~m == 0]
        price = min((cost[j] for j in solutions), default=-1)
        by_name["identify"].append(1 << i)
        by_name["feasible"].append(1 << bool(solutions))
        by_name["price"].append(1 << (price+1))
        by_name["common"].append(sum(1 << j for j in solutions) or fail)
        by_name["cheapest"].append(sum(1 << j for j in solutions if cost[j] == price) or fail)
        by_name["full_signed"].append(1 << signed[i])
    results, examples = [], []
    for side, ids in sorted(groups.items()):
        x = [masks[i] for i in ids]
        answers = [minimax(x, [opts[i] for i in ids], probes) for opts in by_name.values()]
        d = [v for v, _ in answers]
        assert d[1] <= d[2] <= d[4] <= d[0] and d[1] <= d[3] <= d[4] and d[5] <= d[0]
        results.append((side, len(ids), d))
        if not examples or d[4] - d[2] > examples[0]:
            examples = [d[4] - d[2], side, [tree for _, tree in answers]]
    return dict(order=menu, labels=labels, masks=masks, rows=results, example=examples)


def run(times, inputs):
    jobs = [(s, t, orbit) for s in ((2, 3, 4), (2, 4, 3)) for t, orbit in tables(s)]
    checks = oracle([(s, t) for s, t, _ in jobs])
    records, hist = [], Counter()
    for (s, t, orbit), (rank, count) in zip(jobs, checks, strict=True):
        recipes = sorted(tuple(sorted(r)) for r in minimum_recipes(s, t, rank))
        assert len(set(recipes)) == len(recipes) == count
        target = bits(s, t)
        cost, signed = [], []
        for r in recipes:
            assert evaluate(s, r) == t and len(r) == rank
            factors = lift(s, r, target)
            if factors:
                assert coefficients(s, factors) == target
            signed.append(bool(factors))
            # Independent preparation of both input forms plus output accumulation.
            cost.append(sum(x.bit_count() for term in r for x in term) - 2*rank
                        - len({k for _, _, m in r for k in indices(m)}))
        first = menu(s, t, recipes, cost, signed, 0)
        panels = [first]
        if len(first["labels"]) > 10:
            panels += [menu(s, t, recipes, cost, signed, j) for j in range(10, len(first["labels"]), 10)]
        for p in panels:
            for _, _, depth in p["rows"]:
                hist[tuple(depth)] += 1
        records.append(dict(shape=s, t=t, orbit=orbit, rank=rank, count=count,
                            signed=sum(signed), recipes=recipes, cost=cost,
                            valid=list(map(int, signed)), panels=panels))
    return dict(fields=["identify", "feasible", "price", "common", "cheapest", "full_signed"],
                counts=sorted(hist.items()), cases=records)
