"""Shared joins across components of the signed parsimony forest."""

import json
from collections import Counter
from functools import lru_cache
from itertools import combinations
from time import perf_counter

from ..campaign6 import ARCHIVE as SIX
from ..campaign7 import ARCHIVE as SEVEN
from ..cancellation import trace
from ..geometry import basis
from ..seven.forest import nested, verify
from ..shared import Circuit
from ..six.overlap import compile_host, cost
from .matrix import hosts


def variants():
    previous = json.loads((SIX / "compiler.json").read_text())
    for name, h in hosts():
        yield name, h
        if name in previous and previous[name]["winners"]:
            edit = previous[name]["winners"][0]
            trial = list(h)
            for i, t in zip(edit["slots"], edit["replacement"]):
                trial[i] = tuple(map(tuple, t))
            yield name + "-edit", tuple(trial)


def orbit_signature(host):
    """Rank of each leg of a pairwise sum survives basis changes and transpose.

    Reduce mod two to remove sign choices. Sorting each triple also
    removes arbitrary permutations of the three legs.
    """

    def matrix(v):
        return tuple(sum((x & 1) << j for j, x in enumerate(v[k : k + 3])) for k in (0, 3, 6))

    matrices = [tuple(map(matrix, term)) for term in host]
    hist = Counter()
    for a, b in combinations(matrices, 2):
        ranks = [len(basis(x ^ y for x, y in zip(v, w))) for v, w in zip(a, b)]
        hist[tuple(sorted(ranks))] += 1
    return tuple(sorted(hist.items()))


def plan(times):
    cached = json.loads((SEVEN / "compiler.json").read_text())["hosts"]
    reference_hosts = json.loads((SIX / "compiler.json").read_text())
    saved = {}
    for name, h in variants():
        start = perf_counter()
        if name in cached:
            stages = cached[name]["forest"]
            reference = reference_hosts[name]["cost"]
        else:
            stages = [nested(r, i) for i, r in enumerate(zip(*h))]
            reference = cost(compile_host(h))
        saved[name] = dict(forest=stages, reference=reference)
        times[name] = perf_counter() - start
    return saved


def decompose(stage):
    """Stop unfolding at the input letters and paid subtree sums."""
    gates = stage["gates"]
    owners = list(range(10))
    for pos, t, z in stage["forest"]:
        for i in pos:
            owners[i + 1] = pos[0] + 1
    for a, b in gates[: len(stage["sums"])]:
        if owners[abs(a)] != owners[abs(b)]:
            raise ArithmeticError("component")
        owners.append(owners[abs(a)])

    def leaves(x):
        if abs(x) < len(owners):
            return (x,)
        return tuple(v if x > 0 else -v for a in gates[abs(x) - 10] for v in leaves(a))

    return owners, {abs(x): leaves(abs(x)) for x in stage["outputs"]}


def canon(a, b):
    if abs(a) > abs(b):
        a, b = b, a
    return (a, b) if a > 0 else (-a, -b)


def options(stage):
    owners, requests = decompose(stage)
    pairs = Counter()
    for refs in requests.values():
        pairs.update(
            {canon(a, b) for a, b in combinations(refs, 2) if owners[abs(a)] != owners[abs(b)]}
        )
    return sorted(k for k, n in pairs.items() if n > 1), requests


def allocate(keys, requests):
    """For each purchased subset, take a maximum matching per residual."""
    ids = {k: j for j, k in enumerate(keys)}

    @lru_cache(None)
    def split(refs, mask):
        if len(refs) < 2:
            return (), refs
        a = refs[0]
        used, left = split(refs[1:], mask)
        best = used, (a,) + left
        for j, b in enumerate(refs[1:], 1):
            k = ids.get(canon(a, b))
            if k is None or not mask >> k & 1:
                continue
            u, v = split(refs[1:j] + refs[j + 1 :], mask)
            if 1 + len(u) > len(best[0]):
                best = (((a, b),) + u, v)
        return best

    best = -1
    for m in range(1 << len(keys)):
        choices = {j: split(refs, m) for j, refs in requests.items()}
        gain = sum(len(u) for u, v in choices.values()) - m.bit_count()
        if gain > best:
            best, plan = gain, choices
    return best, plan


def optimize(stage, rows, axis):
    keys, requests = options(stage)
    gain, plan = allocate(keys, requests)
    gates = list(map(tuple, stage["gates"][: len(stage["sums"])]))
    cache = {}
    uses = Counter()

    def add(a, b):
        gates.append((a, b))
        return 9 + len(gates)

    refs = {}
    for j, (used, left) in plan.items():
        parts = list(left)
        for a, b in used:
            key = canon(a, b)
            if key not in cache:
                cache[key] = add(*key)
            uses[key] += 1
            parts.append(cache[key] if key in ((a, b), (b, a)) else -cache[key])
        x, *rest = parts
        for y in rest:
            x = add(x, y)
        refs[j] = x
    if any(v < 2 for v in uses.values()):
        raise ArithmeticError("unused correction")
    outputs = tuple(refs[abs(x)] * (1 if x > 0 else -1) for x in stage["outputs"])
    c = Circuit(0, tuple(gates), outputs)
    wires = trace(c, rows)
    adj = c.transpose(9)
    trace(adj, tuple(zip(*rows)))
    after = len(adj.gates if axis == 2 else gates)
    if stage["after"] - after != gain:
        raise ArithmeticError("wrong savings")
    return dict(
        after=after,
        gates=gates,
        outputs=outputs,
        before=stage["after"],
        options=keys,
        corrections=[(k, v, uses[k], wires[v - 1]) for k, v in cache.items()],
    )


def compile_plans(plans):
    out = {}
    for name, h in variants():
        old = plans[name]["forest"]
        new = [optimize(s, rows, i) for i, (s, rows) in enumerate(zip(old, zip(*h)))]
        out[name] = dict(
            before=verify(old),
            after=verify(new),
            dag=plans[name]["reference"],
            pair_ranks=orbit_signature(h),
            stages=new,
        )
    if len({r["pair_ranks"] for r in out.values()}) != len(out):
        raise ArithmeticError("orbit signatures do not separate the sample")
    return out


def run(times):
    return compile_plans(plan(times))
