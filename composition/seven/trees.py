"""All unordered binary input trees on eight leaves. Scores frozen in the VII plan."""

from collections import Counter
from functools import lru_cache
from itertools import product
from time import perf_counter

from .. import parsimony as p
from ..six.steiner import normalize, permute, tree
from ..six.walsh import Program


@lru_cache(None)
def shapes(n):
    if n == 1:
        return (0,)
    return tuple(
        (a, b)
        for i in range(1, n // 2 + 1)
        for a, b in product(shapes(i), shapes(n - i))
        if 2 * i < n or str(a) <= str(b)
    )


def label(t, start=0):
    if t == 0:
        return start
    a = label(t[0], start)
    return a, label(t[1], p.clades(a)[-1].bit_length())


def bare(t):
    return 0 if isinstance(t, int) else tuple(map(bare, t))


def symmetries(t):
    if isinstance(t, int):
        return [(t,)]
    pairs = list(product(*map(symmetries, t)))
    return [a + b for a, b in pairs] + (
        [b + a for a, b in pairs] if bare(t[0]) == bare(t[1]) else []
    )


def depth(t):
    return 0 if isinstance(t, int) else 1 + max(map(depth, t))


def core(prog, t, x, order, z, moves):
    """Compile the tree program, returning Hx/2 up to signed wiring."""
    n = len(x)
    sums = {1 << i: (-x[j] if z >> i & 1 else x[j]) for i, j in enumerate(order)}

    def build(t):
        if isinstance(t, int):
            return 1 << t
        a, b = map(build, t)
        sums[a | b] = prog.add(sums[a], sums[b])
        return a | b

    forms = {0: prog.scale(sums[build(t)], -1)}
    for a, b, s in moves:
        if b in forms or a & s not in (0, s) or normalize(n, a ^ s) != b:
            raise ArithmeticError("patch")
        y = prog.add(forms[a], sums[s] if a & s else -sums[s])
        forms[b] = y if a ^ s == b else -y
    out = []
    for r in p.rows(n, order):
        target = z ^ r
        key = normalize(n, target)
        out.append(forms[key] if key == target else -forms[key])
    return out


def program(t, order, z, moves):
    prog = Program(len(order))
    out = core(prog, t, range(1, len(order) + 1), order, z, moves)
    before = len(prog.ops)
    prog.outputs = [prog.scale(i, 1) for i in out]
    growth = prog.check()
    return dict(prog.ledger(), core=before, growth=growth)


def bucket(code, values):
    table = [None] * len(values)
    for z in range(len(values)):
        if table[z] is not None:
            continue
        total = sum(values[z ^ c] for c in code)
        for c in code:
            table[z ^ c] = total
    return table


def metrics(results, key):
    best = min(r["moves"] for r in results)
    score = min(r[key] for r in results)
    ties = [r["moves"] for r in results if r[key] == score]
    return dict(
        score=score,
        count=len(ties),
        prices=Counter(ties),
        optimal=ties.count(best),
        best_regret=min(ties) - best,
        worst_regret=max(ties) - best,
        total_regret=sum(ties) - best * len(ties),
    )


def census(t, times):
    n = 8
    syms = symmetries(t)
    splits = p.clades(t)[:-1]
    edges = p.graph(n, splits)
    start = perf_counter()
    d = [p.distances(edges, x) for x in range(128)]
    times["distances"] += perf_counter() - start
    polynomials = p.change_polynomials(n, splits)
    if any(
        p.fitch(t, x)[1] != d[0][x] or next(j for j, c in enumerate(poly) if c) != d[0][x]
        for x, poly in enumerate(polynomials)
    ):
        raise ArithmeticError("distance")
    cases = []
    for code, order in p.spaces(n).items():
        start = perf_counter()
        near = [min(d[0][x], min(d[x][x ^ r] for r in code if r)) for x in range(128)]
        times["kernel"] += perf_counter() - start
        start = perf_counter()
        scores = [p.correlate(code, v) for v in (near, d[0])]
        times["walsh"] += perf_counter() - start
        start = perf_counter()
        check = [bucket(code, v) for v in (near, d[0])]
        times["buckets"] += perf_counter() - start
        if scores != check:
            raise ArithmeticError("bucket disagreement")
        for z in range(128):
            targets = tuple(sorted(z ^ r for r in code))
            if z == targets[0]:
                cases.append(
                    dict(
                        order=order,
                        center=z,
                        near=scores[0][z],
                        unary=scores[1][z],
                        targets=targets,
                    )
                )

    cache = {}
    start = perf_counter()
    solves = 0
    witnesses = {}
    for c in cases:
        ts = c["targets"]
        if ts not in cache:
            path = tree(edges, ts)
            solves += 1
            for a in syms:
                image = tuple(sorted(permute(a, x) for x in ts))
                cache[image] = len(path)
            witnesses[ts] = path
        c["moves"] = cache[ts]
    times["steiner"] += perf_counter() - start
    if len(cases) != len(cache) or len(cache) != 480:
        raise ArithmeticError("missing placement")
    opt = min(c["moves"] for c in cases)
    winners = [c for c in cases if c["moves"] == opt]
    # One explicit schedule per optimal orbit. Placement symmetries preserve live count
    # only if the corresponding order of evaluations is transported too.
    programs = []
    for c in winners:
        if c["targets"] in witnesses:
            moves = witnesses[c["targets"]]
            ledger = program(t, c["order"], c["center"], moves)
            programs.append(dict(order=c["order"], center=c["center"], moves=moves, ledger=ledger))
    hist = Counter((c["unary"], c["near"], c["moves"]) for c in cases)
    return dict(
        shape=t,
        depth=depth(t),
        group=len(syms),
        solves=solves,
        unary=metrics(cases, "unary"),
        near=metrics(cases, "near"),
        minimum=opt,
        winners=len(winners),
        prices=Counter(c["moves"] for c in cases),
        schedules=programs,
        placement_prices=[c["moves"] for c in cases],
        histogram=[(*k, v) for k, v in sorted(hist.items())],
    )


def run(times):
    cost = Counter()
    t0 = perf_counter()
    p.spaces.cache_clear()
    p.spaces(8)
    cost["spaces"] = perf_counter() - t0
    out = []
    for s in shapes(8):
        t = label(s)
        row = census(t, cost)
        row["pilot"] = depth(t) in (3, 7)
        out.append(row)
    if len(out) != 23 or sum(r["pilot"] for r in out) != 2:
        raise ArithmeticError("shape mismatch")
    times.update(cost)
    return out
