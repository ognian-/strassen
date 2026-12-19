"""Finite signed subform optimization, including cycles in the rule graph."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product

from ..cancellation import compile_rows, execute, next_layer, orient, trace
from ..geometry import indices
from ..lift import coefficients
from ..recovery import SHAPE, TARGET
from ..shared import Circuit
from ..steering import flips
from .matrix import hosts


def library(rows):
    vectors = set()
    for v in rows:
        active = [i for i, x in enumerate(v) if x]
        for mask in range(1, 1 << len(active)):
            sub = [0] * len(v)
            for i in indices(mask):
                j = active[i]
                sub[j] = v[j]
            vectors.add(orient(sub))
    return sorted(vectors, key=lambda x: (sum(map(abs, x)), x))


def solve(rows, cap=200000, extra=()):
    """Minimize the number of additions over a closed alphabet, including internal overlaps."""
    base = compile_rows(rows)[0]
    vectors = library(rows)
    vectors += sorted(set(extra) - set(vectors))
    return optimize_alphabet(rows, vectors, base, cap)


def optimize_alphabet(rows, vectors, base, cap):
    """Close a signed alphabet starting from a feasible incumbent circuit."""
    width = len(rows[0])
    ids = {v: i for i, v in enumerate(vectors)}
    inputs = sum(1 << j for j, v in enumerate(vectors) if sum(map(abs, v)) == 1)
    if inputs.bit_count() != width:
        raise ValueError("all letters must be live")
    required = inputs
    for v in rows:
        required |= 1 << ids[orient(v)]
    rules = [[] for _ in vectors]
    for i, j in combinations(range(len(vectors)), 2):
        a, b = vectors[i], vectors[j]
        for sign in (-1, 1):
            t = tuple(u + sign * v for u, v in zip(a, b))
            if max(map(abs, t)) > 1:
                continue
            k = ids.get(orient(t))
            if k is None:
                continue
            e = next(x for x in t if x)
            rules[k].append(((1 << i) | (1 << j), i, j, e, sign * e))

    return close_alphabet(rows, vectors, base, cap, inputs, required, rules)


def close_alphabet(rows, vectors, base, cap, inputs, required, rules):
    """Search a signed alphabet with eager or on-demand parent lists."""
    width = len(rows[0])
    ids = {v: i for i, v in enumerate(vectors)}

    def closure(state):
        available = inputs
        order = []
        while True:
            prev = available
            for k in indices(state & ~available):
                for pair, i, j, p, q in rules[k]:
                    if not pair & ~available:
                        order.append((k, i, j, p, q))
                        available |= 1 << k
                        break
            if prev == available:
                return order, state & ~available

    best = base
    seen = set()

    def visit(state):
        nonlocal best
        if state.bit_count() - width >= len(best.gates) or state in seen or len(seen) >= cap:
            return
        seen.add(state)
        order, missing = closure(state)
        if not missing:
            refs = {j: vectors[j].index(1) + 1 for j in indices(inputs)}
            gates = []
            for k, i, j, p, q in order:
                gates.append((p * refs[i], q * refs[j]))
                refs[k] = width + len(gates)
            outputs = tuple(refs[ids[orient(v)]] * next(x for x in v if x) for v in rows)
            best = Circuit(0, tuple(gates), outputs)
            trace(best, rows)
            return
        # Every gate with no available parent pair even ignoring cycles needs
        # some new parents. Disjoint families give an additive lower bound.
        choices = []
        for k in indices(missing):
            opts = {p & ~state for p, *_ in rules[k]}
            if not opts:
                return
            if 0 not in opts:
                choices.append(opts)
        if choices:
            used = 0
            bound = state.bit_count() - width
            choices.sort(key=len)
            for opts in choices:
                pool = 0
                for x in opts:
                    pool |= x
                if not pool & used:
                    bound += min(map(int.bit_count, opts))
                    used |= pool
            if bound >= len(best.gates):
                return
            branches = choices[0]
        else:
            # Cycles: the first currently missing gate produced in a live
            # completion uses no other currently missing gate.
            branches = {
                p & ~state for k in indices(missing) for p, *_ in rules[k] if not p & missing
            }
        for add in sorted(branches, key=lambda x: (x.bit_count(), x)):
            if add:
                visit(state | add)

    visit(required)
    if len(seen) >= cap:
        raise ArithmeticError(("unclosed alphabet", len(vectors), len(best.gates)))
    # An optimum is live. Check all gate and input uses before reversal.
    wires = trace(best, rows)
    adj = best.transpose(width)
    trace(adj, tuple(zip(*rows)))
    overlap, depths, levels = [], [0] * width, [0] * width
    for k, (i, j) in enumerate(best.gates):
        a, b = abs(i) - 1, abs(j) - 1
        cancel = any(x * y for x, y in zip(wires[a], wires[b]))
        if cancel:
            overlap.append(width + k + 1)
        depths.append(1 + max(depths[a], depths[b]))
        levels.append(int(cancel) + max(levels[a], levels[b]))
    return dict(
        gates=best.gates,
        outputs=best.outputs,
        wires=wires,
        core=len(base.gates),
        alphabet=len(vectors),
        states=len(seen),
        depth=max(depths),
        overlapping=overlap,
        successive=max(levels),
        reversed=len(adj.gates),
    )


@lru_cache(maxsize=2048)
def price(rows, axis):
    stage = solve(rows)
    return dict(stage, after=stage["reversed"] if axis == 2 else len(stage["gates"]))


def compile_host(host):
    if coefficients(SHAPE, host) != TARGET:
        raise ArithmeticError("incorrect product")
    stages = [price(tuple(rows), axis) for axis, rows in enumerate(zip(*host))]
    units = [tuple(int(i == j) for j in range(9)) for i in range(9)]
    if tuple(x for a, b in product(units, repeat=2) for x in execute(stages, a, b)) != TARGET:
        raise ArithmeticError("incorrect compiled circuit")
    return stages


def cost(stages):
    return sum(s["after"] for s in stages)


def run(cache):
    results = {}
    for name, h in hosts(cache):
        old = compile_host(h)
        best = cost(old)
        wins = []
        counts = Counter()
        for pair, trial in flips(h):
            new = compile_host(trial)
            counts[cost(new)] += 1
            if cost(new) <= best:
                if cost(new) < best:
                    best = cost(new)
                    wins = []
                wins.append(dict(slots=pair, replacement=[trial[i] for i in pair], stages=new))
        second = Counter()
        improved = None
        for trial in next_layer(h):
            new = compile_host(trial)
            second[cost(new)] += 1
            if cost(new) < (cost(improved["stages"]) if improved else best):
                improved = dict(host=trial, stages=new)
        results[name] = dict(
            original=old,
            cost=cost(old),
            best=best,
            edits=counts,
            winners=wins,
            second=second,
            improved=improved,
        )
    return results
