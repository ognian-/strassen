"""Reprice signed outputs through four before applying the XVII envelope screen."""

import json
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import combinations, product

from ..seventeen import compiler as prev
from ..shared import Circuit
from ..six import overlap
from ..sixteen.compiler import ARCHIVE, library, orient


@lru_cache(None)
def alphabet(n):
    return tuple(
        tuple((1, *sign)[s.index(j)] if j in s else 0 for j in range(n))
        for k in (2, 3, 4)
        for s in combinations(range(n), k)
        for sign in product((1, -1), repeat=k - 1)
    )


def price(rows):
    width = len(rows[0])
    base = overlap.compile_rows(rows)[0]
    targets = {orient(w) for w in rows}
    units = {tuple(int(i == j) for i in range(width)) for j in range(width)}
    # If all nontrivial targets already cost one gate each no hidden
    # parent can improve the incumbent. Keep its explicit live reversal.
    if len(base.gates) == len(targets - units):
        return dict(
            gates=base.gates,
            outputs=base.outputs,
            states=0,
            reversed=len(base.gates) + len(rows) - width,
        )
    vectors = sorted(set(overlap.library(rows)) | set(alphabet(width)))
    ids = {v: i for i, v in enumerate(vectors)}
    inputs = sum(1 << ids[v] for v in units)
    required = inputs | sum(1 << ids[v] for v in targets)

    class Parents(dict):
        def __missing__(self, k):
            # For fixed child w and signed first parent a the other
            # parent has to equal w-a up to orientation.
            found = []
            w = vectors[k]
            for i, a in enumerate(vectors):
                if i == k:
                    continue
                for sign in (-1, 1):
                    t = tuple(x - sign * y for x, y in zip(w, a))
                    if max(map(abs, t)) > 1:
                        continue
                    j = ids.get(orient(t))
                    if j is not None and j > i:
                        found.append(((1 << i) | (1 << j), i, j, sign, next(x for x in t if x)))
            self[k] = found
            return found

    return overlap.close_alphabet(rows, vectors, base, 1000000, inputs, required, Parents())


@lru_cache(None)
def output(rows):
    r = price(rows)
    adj = Circuit(0, r["gates"], r["outputs"]).transpose(len(rows[0]))
    if r["reversed"] != len(adj.gates) or r["reversed"] != len(r["gates"]) + len(rows) - len(
        rows[0]
    ):
        raise ArithmeticError("reversal")
    return dict(gates=adj.gates, outputs=adj.outputs)


def compare(job):
    rows, old = job
    r = price(rows)
    return old - r["reversed"], r["states"]


def run(times, inputs):
    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    hosts, _ = library()
    tasks = {}
    bounded = 0
    for i, (h, cert) in enumerate(zip(hosts, panel["certificates"], strict=True)):
        costs = [r[-1] for r in panel["baseline"]]
        for on, off, v in cert["cubes"]:
            for m in range(1, 512):
                if m & on == on and not m & off:
                    costs[m - 1] += v[-1]
        for m, cost in enumerate(costs, 1):
            _, rows = prev.targets(h, m, [], [])
            lower = (
                len({orient(w) for w in rows if sum(map(abs, w)) > 1}) + len(rows) - m.bit_count()
            )
            if lower > cost:
                raise ArithmeticError("cost")
            if lower == cost:
                bounded += 1
                continue
            tasks.setdefault((rows, cost), []).append((i, m))
    with ProcessPoolExecutor(5) as pool:
        results = list(pool.map(compare, tasks, chunksize=4))
    gains = [(t, g) for (g, _), ts in zip(results, tasks.values()) for t in ts if g]
    if gains:
        raise ArithmeticError(("core gains", gains[:10]))
    return dict(
        core=dict(
            bounded=bounded, unique=len(tasks), states=sum(r[1] for r in results), gains=gains
        ),
        **prev.run(times, inputs, output),
    )
