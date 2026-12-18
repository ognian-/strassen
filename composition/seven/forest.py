"""Nested ternary parsimony with signed components, followed by DAG compilation."""

from collections import Counter
from functools import lru_cache
from itertools import product
from time import perf_counter

from .. import parsimony as p
from ..cancellation import execute, orient, trace
from ..geometry import indices
from ..shared import Circuit
from ..six.overlap import library, solve
from .orbit import orbit
from .windows import TARGET, originals


@lru_cache(None)
def trees(mask):
    if mask.bit_count() == 1:
        return (mask.bit_length() - 1,)
    parts = []
    x = (mask - 1) & mask
    while x:
        if x & (mask & -mask):
            parts.extend(product(trees(x), trees(mask ^ x)))
        x = (x - 1) & mask
    return tuple(parts)


def states(t, v):
    """Table indexed by parent value + 1. Entry is (cost, chosen state)."""
    if isinstance(t, int):
        return [(abs(v[t] - a), v[t]) for a in (-1, 0, 1)]
    x, y = [states(c, v) for c in t]
    return [
        min((abs(a - b) + x[b + 1][0] + y[b + 1][0], b) for b in (-1, 0, 1)) for a in (-1, 0, 1)
    ]


def sign(i, z):
    return -1 if (2 * z) >> i & 1 else 1


@lru_cache(None)
def prices(t, k):
    return {v: states(t, v)[1][0] for v in product((-1, 0, 1), repeat=k)}


def spectrum(rows, t):
    """Group rows by support, then convolve their sign populations with movement cost."""
    k = len(rows[0])
    table = prices(t, k)
    n = 1 << k
    cost = [0] * n
    for supp in sorted({tuple(map(abs, r)) for r in rows}):
        f = [0] * n
        for r in rows:
            if tuple(map(abs, r)) == supp:
                f[sum(1 << j for j, x in enumerate(r) if x < 0)] += 1
        g = [table[tuple(-x if z >> j & 1 else x for j, x in enumerate(supp))] for z in range(n)]
        cost = [c + a * b for c, a, b in zip(cost, p.walsh(f), p.walsh(g))]
    values = p.walsh(cost)
    if any(v % n for v in values):
        raise ArithmeticError("nonintegral cost")
    return [v // n for v in values[::2]]


def optimize(forms, limit):
    width = len(forms[0])
    choices = {}
    trials = 0
    for mask in range(1, 1 << width):
        k = mask.bit_count()
        if k < 2 or k > limit:
            continue
        pos = tuple(indices(mask))
        rows = [tuple(r[j] for j in pos) for r in forms]
        raw = sum(sum(map(abs, r)) for r in rows)
        signed = [
            [tuple(sign(i, z) * x for i, x in enumerate(r)) for r in rows]
            for z in range(1 << (k - 1))
        ]
        best = 0
        for t in trees((1 << k) - 1):
            table = prices(t, k)
            costs = [sum(table[r] for r in rr) for rr in signed]
            trials += len(costs)
            gain = raw - min(costs) - k + 1
            if gain > best:
                best = gain
                choice = (pos, t, costs)
        if best > 0:
            pos, t, costs = choice
            if spectrum(rows, t) != costs:
                raise ArithmeticError("Walsh pricing")
            choices[mask] = (best, (pos, t, costs.index(min(costs))))

    @lru_cache(None)
    def dp(mask):
        if not mask:
            return 0, ()
        first = mask & -mask
        best = dp(mask ^ first)
        for m, (v, c) in choices.items():
            if m & first and not m & ~mask:
                rest, plan = dp(mask ^ m)
                if v + rest > best[0]:
                    best = v + rest, (c,) + plan
        return best

    gain, forest = dp((1 << width) - 1)
    # Outside the winning partition, even a profitable local root can
    # involve cancellation against all demands. Offer up to twelve new ones.
    base = set(library(forms))
    proposals = {}
    for score, (pos, t, z) in choices.values():
        u = [0] * width
        for i, j in enumerate(pos):
            u[j] = sign(i, z)
        if tuple(u) not in base:
            proposals[tuple(u)] = score
    return gain, forest, trials, sorted(proposals, key=lambda u: (-proposals[u], u))[:12]


def nested(rows, axis, limit=5):
    forms = sorted(set(map(orient, rows)))
    return assemble(rows, axis, *optimize(forms, limit))


def assemble(rows, axis, gain, forest, trials=0, other=()):
    """Emit the signed forest once the component choices are fixed."""
    forms = sorted(set(map(orient, rows)))
    width = len(forms[0])
    gates = []

    def add(a, b):
        gates.append((a, b))
        return width + len(gates)

    uncovered = set(range(width))
    subtrees = []
    for pos, t, z in forest:
        uncovered.difference_update(pos)
        wires = {}

        def build(u):
            wires[u] = sign(u, z) * (pos[u] + 1) if isinstance(u, int) else add(*map(build, u))
            return wires[u]

        build(t)
        subtrees.append((pos, t, z, wires))
    built = len(gates)
    refs = {}
    for r in forms:
        parts = [r[j] * (j + 1) for j in sorted(uncovered) if r[j]]
        for pos, t, z, wires in subtrees:
            v = [sign(i, z) * r[j] for i, j in enumerate(pos)]

            def emit(u, parent):
                b = states(u, v)[parent + 1][1]
                delta = b - parent
                parts.extend([wires[u] if delta > 0 else -wires[u]] * abs(delta))
                if not isinstance(u, int):
                    for c in u:
                        emit(c, b)

            emit(t, 0)
        a, *rest = parts
        for b in rest:
            a = add(a, b)
        refs[r] = a
    if sum(sum(map(abs, r)) - 1 for r in forms) - gain != len(gates):
        raise ArithmeticError("cost")
    outputs = tuple(refs[orient(r)] * next(x for x in r if x) for r in rows)
    program = Circuit(0, tuple(gates), outputs)
    wires = trace(program, rows)
    adj = program.transpose(width)
    trace(adj, tuple(zip(*rows)))
    fan = Counter(abs(x) for pair in gates for x in pair)
    fan.update(map(abs, outputs))
    return dict(
        local=other,
        trials=trials,
        gain=gain,
        forest=forest,
        gates=gates,
        outputs=outputs,
        after=len(adj.gates if axis == 2 else gates),
        sums=wires[width : width + built],
        fanout=[fan[width + i + 1] for i in range(built)],
    )


def forward(rows, axis, policy):
    proposed = set(map(orient, policy["sums"]))
    missing = (proposed | set(policy["local"])) - set(library(rows))
    stage = solve(rows, extra=missing)
    uses = Counter(abs(x) for pair in stage["gates"] for x in pair)
    uses.update(map(abs, stage["outputs"]))
    kept = [(j, uses[j]) for j, v in enumerate(stage["wires"], 1) if orient(v) in proposed]
    return dict(
        stage,
        new_uses=[(j, uses[j]) for j, v in enumerate(stage["wires"], 1) if orient(v) in missing],
        extra=sorted(missing),
        kept=kept,
        after=stage["reversed"] if axis == 2 else len(stage["gates"]),
    )


def verify(stages):
    units = [tuple(int(i == j) for j in range(9)) for i in range(9)]
    if tuple(x for a, b in product(units, repeat=2) for x in execute(stages, a, b)) != TARGET:
        raise ArithmeticError("ordered coefficients")
    return sum(s["after"] for s in stages)


def run(times):
    t0 = perf_counter()
    report = dict(laderman=orbit(), hosts={})
    times["basis"] = perf_counter() - t0
    for name, h in originals():
        start = perf_counter()
        stages = [nested(r, i) for i, r in enumerate(zip(*h))]
        mid = perf_counter()
        dag = [forward(r, i, stages[i]) for i, r in enumerate(zip(*h))]
        end = perf_counter()
        report["hosts"][name] = dict(
            tree_cost=verify(stages), dag_cost=verify(dag), forest=stages, dag=dag
        )
        times[name] = dict(tree=mid - start, dag=end - mid, replay=perf_counter() - end)
    return report
