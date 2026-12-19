"""Learn decision messages only after the XII transfer check."""

import json
from collections import defaultdict
from functools import reduce
from itertools import combinations, product
from operator import and_
from statistics import median
from time import perf_counter
from ..geometry import indices
from ..label_pilot import hit, compiler_trial
from ..twelve.reuse import matrix, direct


def profile(w, m):
    rays = [w[i] for i in indices(m)]
    return tuple(
        tuple(reduce(and_, s).bit_count() for s in combinations(rays, j))
        for j in range(1, len(rays) + 1)
    )


def fixed(code):
    return code & -code


def message(groups, options):
    output = []
    for group in groups:
        menu = hit([options[m] for m in group])
        output.append([group, menu])
    return max(len(menu) for g, menu in output), output


def label(m, w, p):
    return sum(a for i, a in enumerate(w) if a and m >> i & 1) % p


def learn(groups, options):
    # For equal-size requests adding a constant to all coordinates
    # preserves the partition. Enumerate sparse candidates first.
    hard = [g for g in groups if len(g) > 1]
    tested = 0
    for p in (2, 3, 4, 5):
        for size in range(10):
            if size > 9 - ((9 + p - 1) // p):
                break
            for ids in combinations(range(9), size):
                for values in product(range(1, p), repeat=size):
                    w = [0] * 9
                    for i, a in zip(ids, values):
                        w[i] = a
                    if any(w.count(a) > w.count(0) for a in range(1, p)):
                        continue
                    tested += 1
                    for g in hard:
                        choices = {}
                        for m in g:
                            v = label(m, w, p)
                            choices[v] = choices.get(v, -1) & options[m]
                            if not choices[v]:
                                break
                        else:
                            continue
                        break
                    else:
                        return dict(modulus=p, weights=w, trials=tested)
    return dict(trials=tested)


def key(program, m, w, p):
    rays = [program[i] for i in indices(m)]
    sums = tuple(sum(reduce(and_, s).bit_count() for s in combinations(rays, j)) for j in (1, 2, 3))
    return (len(rays), sums, label(m, w, p))


def trial(programs, ref, times):
    w = programs[ref]
    groups = defaultdict(lambda: defaultdict(list))
    options = {}
    prices = []
    for m in range(1, 512):
        prices.append([direct(v, m) for v in programs])
        row = prices[-1]
        price = min(row)
        options[m] = sum(1 << j for j, a in enumerate(row) if a == price)
        g = profile(w, m)
        totals = tuple(map(sum, g))
        n = len(g)
        if sum((-1) ** i * a for i, a in enumerate(totals)) != row[ref]:
            raise ArithmeticError("coverage")
        for tag, z in (
            ("size", n),
            ("price", (n, row[ref])),
            ("pairs", (n, totals[:2])),
            ("triples", (n, totals[:3])),
            ("frozen", (n, totals[:3], (m >> 5 & 1) + (m >> 6 & 1))),
            ("all", totals),
            ("position", g),
        ):
            groups[tag][z].append(m)
    first = {m: fixed(code) for m, code in options.items()}
    table = {}
    for tag, buckets in groups.items():
        a, _ = message(buckets.values(), first)
        b, _ = message(buckets.values(), options)
        table[tag] = dict(
            fibres=len(buckets), largest=max(map(len, buckets.values())), first=a, any=b
        )
    a = learn(groups["triples"].values(), first)
    b = learn(groups["triples"].values(), options)
    raw = [v.bit_length() - 1 for v in first.values()]
    ledgers = {}
    for tag, learned, allowed in (("first", a, first), ("any", b, options)):
        vector = learned["weights"]
        p = learned["modulus"]
        km = [key(w, m, vector, p) for m in options]
        dispatch = {}
        for m, j in zip(options, km):
            dispatch[j] = dispatch.get(j, -1) & allowed[m]
        dispatch = {k: fixed(v).bit_length() - 1 for k, v in dispatch.items()}

        def invoke(mode):
            if mode == "raw":
                return [raw[m - 1] for m in options]
            if mode == "supplied":
                return [dispatch[k] for k in km]
            return [dispatch[key(w, m, vector, p)] for m in options]

        durations = defaultdict(list)
        for i in range(11):
            for mode in ("raw", "supplied", "built") if i % 2 else ("built", "supplied", "raw"):
                start = perf_counter()
                chosen = invoke(mode)
                elapsed = perf_counter() - start
                if any(j < 0 or not allowed[m] >> j & 1 for m, j in enumerate(chosen, 1)):
                    raise ArithmeticError("dispatch")
                if i:
                    durations[mode].append(elapsed)
        times[tag] = {k: median(v) for k, v in durations.items()}
        chosen = invoke("built")
        ledgers[tag] = dict(
            learned,
            entries=len(dispatch),
            chosen=chosen,
            hosts=len(set(chosen)),
            work=sum(r[j] for r, j in zip(prices, chosen)),
        )
    return dict(
        reference=ref,
        programs=len(programs),
        table=table,
        failures=[g for g in groups["frozen"].values() if len(g) > 1],
        dispatch=ledgers,
    )


def run(times, inputs):
    panel = json.loads((inputs / "compiler.json").read_text())
    control = compiler_trial()
    saved = json.loads((inputs / "label_pilot.json").read_text())
    if not any(json.loads(json.dumps(control)) == v for v in saved.values()):
        raise ArithmeticError("pilot")
    ids = [j for j, r in enumerate(panel["results"]) if r["fresh"]]
    report = trial(
        [matrix(panel, panel["results"][j]) for j in ids], ids.index(panel["new"]["index"]), times
    )
    return dict(control=control["table"], ids=ids, fresh=report)
