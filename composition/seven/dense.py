"""One-centre sixteen-point trees. Exact distances, heuristic connected plans."""

import json
from collections import Counter
from functools import lru_cache
from random import Random
from time import perf_counter

from .. import parsimony as p
from ..six.steiner import normalize
from ..six.walsh import Program
from ..six.yields import lower_transform
from .tours import closes
from .trees import core, label, program, shapes


@lru_cache(None)
def oriented(t):
    """Allow the half-root edge. Retain both orientations of each state."""
    splits = p.clades(t)
    graph = [{x ^ s: s for s in splits if x & s in (0, s)} for x in range(256)]
    return [p.distances(graph, x) for x in range(256)]


def metric(a, b):
    u, v = oriented(a), oriented(b)

    def distance(x, y):
        left, right = u[x & 255], v[x >> 8]
        return min(left[y & 255] + right[y >> 8], left[255 - (y & 255)] + right[255 - (y >> 8)])

    return distance


def attach(splits, d, targets):
    """Join the nearest target to any built state. Follow a shortest legal path."""
    pending = dict.fromkeys(targets, (100, 0))
    path = []

    def visit(x):
        pending.pop(x, None)
        for t in pending:
            if (r := d(x, t)) < pending[t][0]:
                pending[t] = (r, x)

    visit(0)
    while pending:
        t = min(pending, key=lambda y: pending[y][0])
        distance, x = pending[t]
        for j in reversed(range(distance)):
            for s in splits:
                if x & s in (0, s):
                    y = normalize(16, x ^ s)
                    if d(y, t) == j:
                        path.append((x, y, s))
                        x = y
                        visit(x)
                        break
            else:
                raise ArithmeticError("distance")
    return path


def bound(d, targets):
    """Double the tree, shortcut in the terminal metric, delete the root.
    A tour pays at least the terminal MST plus two distinct root edges.
    """
    terminals = list(dict.fromkeys(targets))
    if 0 in terminals:
        terminals.remove(0)
    if len(terminals) < 2:
        return d(0, terminals[0]) if terminals else 0
    total = sum(sorted(d(0, x) for x in terminals)[:2])
    start = terminals.pop()
    best = {x: d(start, x) for x in terminals}
    while best:
        v = min(best, key=best.get)
        total += best.pop(v)
        for x in best:
            if (r := d(v, x)) < best[x]:
                best[x] = r
    return (total + 1) // 2


def experiment(a, b, order, times):
    t = label((a, b))
    splits = p.clades(t)[:-1]
    d = metric(label(a), label(b))
    code = tuple(sorted(normalize(16, x) for x in p.rows(16, order)))
    start = perf_counter()
    domain = range(32768)
    unary = [d(0, x) for x in domain]
    near = [min(unary[x], min(d(x, x ^ r) for r in code if r)) for x in domain]
    times["kernels"] += perf_counter() - start
    start = perf_counter()
    scores = [p.correlate(code, v) for v in (unary, near)]
    times["walsh"] += perf_counter() - start
    zs = [z for z in domain if z == min(z ^ r for r in code)]
    if len(zs) != 2048:
        raise ArithmeticError("cosets")
    start = perf_counter()
    bounds = {z: bound(d, [z ^ x for x in code]) for z in zs}
    refinements = {z: closes(d, [z ^ x for x in code]) for z in zs if bounds[z] <= 37}
    times["lower_bound"] += perf_counter() - start
    lists = {
        k: sorted(zs, key=table.__getitem__)[:64] for k, table in zip(("unary", "near"), scores)
    }
    lists["random"] = Random(707).sample(zs, 64)
    plans = {}
    for z in sorted(set().union(*lists.values())):
        targets = [z ^ r for r in code]
        if any(s[z] != sum(v[y] for y in targets) for s, v in zip(scores, (unary, near))):
            raise ArithmeticError("correlation")
        for rev in (0, 1):
            start = perf_counter()
            path = attach(splits[::-1] if rev else splits, d, targets[::-1] if rev else targets)
            times["join"] += perf_counter() - start
            start = perf_counter()
            ledger = program(t, order, z, path)
            times["ordered_replay"] += perf_counter() - start
            if len(path) < max(38, bounds[z]):
                raise ArithmeticError("lower bound")
            if z not in plans or len(path) < len(plans[z]["moves"]):
                plans[z] = dict(center=z, moves=path, ledger=ledger)

    def price(z):
        return plans[z]["ledger"]["core"]

    return dict(
        shape=t,
        order=order,
        refinements=refinements,
        lower=Counter(v + 16 for v in bounds.values()),
        tested=len(plans),
        hist={k: Counter(price(z) for z in L) for k, L in lists.items()},
        best=plans[min(plans, key=price)],
    )


def tensors(row, h):
    """Compose the saved core on disjoint axes. Postpone every output scale."""
    n = len(row["order"])
    size = n**h
    prog = Program(size)
    refs = list(range(1, size + 1))
    stride = 1
    for _ in range(h):
        for i in range(size):
            if (i // stride) % n:
                continue
            v = core(
                prog,
                row["shape"],
                [refs[i + k * stride] for k in range(n)],
                row["order"],
                row["center"],
                row["moves"],
            )
            for k, x in enumerate(v):
                refs[i + k * stride] = x
        stride *= n
    before = len(prog.ops)
    prog.outputs = [prog.scale(x, h) for x in refs]
    if before != row["ledger"]["core"] * h * (size // n) or len(prog.ops) != before + size:
        raise ArithmeticError("power cost")
    ledger = dict(prog.ledger(), core=before, growth=prog.check())
    if h == 1:
        ledger["lowered"] = lower_transform(prog)
    return ledger


def run(inputs, times):
    saved = json.loads((inputs / "trees.json").read_text())
    best = min(saved, key=lambda r: r["minimum"])
    eight = dict(best["schedules"][0], shape=best["shape"])
    runner = next(j for j, r in enumerate(saved) if r["minimum"] == 13)
    i = saved.index(best)
    counts = Counter()
    orders = [list(range(16)), [j ^ (j >> 1) for j in range(16)], Random(709).sample(range(16), 16)]
    # A linear bit permutation only renames rows. Break that equivalence.
    orders[1][1], orders[1][2] = orders[1][2], orders[1][1]
    out = [
        experiment(shapes(8)[x], shapes(8)[y], order, counts)
        for x, y in ((i, i), (i, runner), (runner, runner), (i, 0))
        for order in orders
    ]
    times.update(counts)
    winner = min(out, key=lambda r: r["best"]["ledger"]["core"])
    sixteen = dict(winner["best"], order=winner["order"], shape=winner["shape"])
    return dict(
        cases=out,
        powers={
            8: [tensors(eight, j) for j in (1, 2, 3)],
            16: [tensors(sixteen, j) for j in (1, 2)],
        },
    )
