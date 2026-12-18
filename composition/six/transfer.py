"""Width-aware scheduling on fresh batches of the fourteen JSWW equalities."""

from fractions import Fraction
from random import Random
from string import ascii_lowercase
from time import perf_counter

from ..eml import bits
from ..geometry import indices
from ..ownership import unions
from ..residuals import almost, constraints, graph, replay

RAW = tuple(range(14))


def population(seed, width=4, n=128, exclude=()):
    """Mixture of conditioned points, perturbations of two controls and box samples."""
    rng = Random(seed)
    near = [almost(False), almost(True)]
    rows = []
    seen = set(exclude)
    for _ in range(max(1, 100 * n)):
        if len(rows) >= n:
            break
        i = len(rows)
        if i % 4 in (0, 1):
            a = dict(zip(ascii_lowercase, near[i % 4]))
            a[rng.choice(ascii_lowercase)] += 1 + rng.getrandbits(width)
        else:
            a = {k: rng.getrandbits(width) for k in ascii_lowercase}
            if i % 4 == 2:
                a.update(k=0, n=2, f=17)
                a["z"] = (2 * a["g"] + 1) * (a["h"] + a["j"]) + a["h"]
                a["q"] = a["w"] * a["z"] + a["h"] + a["j"]
                a["e"] = 4 + a["p"] + a["q"] + a["z"]
        row = tuple(a[k] for k in ascii_lowercase)
        if row not in seen:
            rows.append(row)
            seen.add(row)
    if len(rows) != n:
        raise ValueError("could not sample enough distinct tuples")
    return rows


def price(op, x, y=0):
    return bits(x) * bits(y) if op == "*" else max(bits(x), bits(y))


def compile_batch(g, roots, rows):
    work = [g.support[r] | (1 << (len(g.nodes) + j)) for j, r in enumerate(roots)]
    masks = [0] * len(roots)
    prices = []
    for i, row in enumerate(rows):
        values = g.run(dict(zip(ascii_lowercase, row)))
        if tuple(values[r] for r in roots) != constraints(row):
            raise ArithmeticError("wrong residual")
        charges = []
        for j, (op, *args) in enumerate(g.nodes):
            charges.append(
                price(op, values[j]) if op == "load" else price(op, *(values[k] for k in args))
            )
        for j, r in enumerate(roots):
            charges.append(bits(values[r]))
            if values[r]:
                masks[j] |= 1 << i
        prices.append(charges)
    return masks, work, prices


def optimize(batch, mode, greedy=False):
    """Subset dynamic program. The surviving population depends only on the prefix set."""
    masks, work, prices = batch
    n, m = len(prices), len(masks)
    paid, rejected = unions(work), unions(masks)
    full = (1 << n) - 1
    cache = {}
    additions = 0
    transitions = 0

    def delta(s, j):
        nonlocal additions, transitions
        transitions += 1
        survivors = full ^ rejected[s]
        fresh = work[j] & ~paid[s]
        if mode == "unit":
            return survivors.bit_count()
        if mode == "nodes":
            return survivors.bit_count() * fresh.bit_count()
        if not survivors:
            return 0
        key = survivors, fresh
        if key not in cache:
            charges = list(indices(fresh))
            additions += len(charges) * survivors.bit_count()
            cache[key] = sum(prices[i][q] for i in indices(survivors) for q in charges)
        return cache[key]

    if greedy:
        order = ()
        cost = s = 0
        while len(order) < m:

            def ratio(i):
                weight = delta(s, i)
                return (Fraction((masks[i] & ~rejected[s]).bit_count(), weight or 1), -i)

            j = max(indices(((1 << m) - 1) ^ s), key=ratio)
            cost += delta(s, j)
            order += (j,)
            s |= 1 << j
    else:
        states = [(0, ())]
        for s in range(1, 1 << m):

            def step(i):
                prev = s ^ (1 << i)
                cost, order = states[prev]
                return cost + delta(prev, i), order + (i,)

            states.append(min(map(step, indices(s))))
        cost, order = states[-1]
    return dict(order=order, cost=cost, transitions=transitions, charged_terms=additions)


def lazy(g, roots, row, order):
    env = dict(zip(ascii_lowercase, row))
    seen = {}
    cost = tests = 0

    def read(i):
        nonlocal cost
        if i not in seen:
            op, *args = g.nodes[i]
            if op == "load":
                key = args[0]
                value = env[key] if isinstance(key, str) else key
                cost += bits(value)
            else:
                x, y = map(read, args)
                cost += price(op, x, y)
                value = x + y if op == "+" else x - y if op == "-" else x * y
            seen[i] = value
        return seen[i]

    for j in order:
        value = read(roots[j])
        tests += 1
        cost += bits(value)
        if value:
            return (0, tests, tests + len(seen), cost)
    return (1, tests, tests + len(seen), cost)


def run(times):
    g, roots, _ = graph()
    prior = {}
    seen = set()
    out = []
    for seed, width in ((601, 4), (602, 4), (603, 4), (604, 16), (605, 64)):
        rows = population(seed, width, exclude=seen)
        seen.update(rows)
        t = times[seed] = {}
        start = perf_counter()
        batch = compile_batch(g, roots, rows)
        t["profile"] = perf_counter() - start
        plans = {}
        for name in ("unit", "nodes", "width", "greedy"):
            start = perf_counter()
            plans[name] = optimize(batch, name, greedy=name == "greedy")
            t["plan_" + name] = perf_counter() - start
        orders = dict(printed=RAW, **prior, **{k: v["order"] for k, v in plans.items()})
        costs = {}
        for name, order in orders.items():
            start = perf_counter()
            values = [lazy(g, roots, row, order) for row in rows]
            t["run_" + name] = perf_counter() - start
            total = dict(zip(("hits", "unit", "nodes", "width"), map(sum, zip(*values))))
            if total["nodes"] != sum(
                replay(g, roots, dict(zip(ascii_lowercase, row)), order)[1] for row in rows
            ):
                raise ArithmeticError("lazy cost disagreement")
            if total["hits"] != sum(not any(constraints(row)) for row in rows):
                raise ArithmeticError("positivity changed")
            if (
                name in plans
                and total["width" if name == "greedy" else name] != plans[name]["cost"]
            ):
                raise ArithmeticError("planning cost disagreement")
            costs[name] = total
        if not prior:
            prior = {"trained_" + k: v["order"] for k, v in plans.items()}
        out.append(
            dict(
                seed=seed,
                width=width,
                n=len(rows),
                max_input_bits=max(bits(x) for r in rows for x in r),
                plans=plans,
                costs=costs,
            )
        )
    return out
