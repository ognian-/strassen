"""Future observations under a common word of toggles, settings and restorations."""

import json
from functools import reduce
from operator import and_
from statistics import median
from time import perf_counter

from .dispatch import ARCHIVE, indices, matrix, prune, signed


def classes(options):
    # Every toggling word translates all masks by the same element.
    # If two initial states merge, the difference must work everywhere.
    blockers = []
    periods = []
    for d in range(512):
        bad = next((x for x in range(512) if not options[x] & options[x ^ d]), None)
        if bad is None:
            periods.append(d)
        else:
            blockers.append([d, bad])
    mask = reduce(int.__or__, periods)
    # Verify a coordinate subspace and the stronger joint-intersection test.
    assert periods == [x for x in range(512) if x & ~mask == 0]
    ids = list(indices(511 ^ mask))

    def pack(m):
        return sum(((m >> i) & 1) << j for j, i in enumerate(ids))

    choices = {}
    for x in range(512):
        if x & mask:
            continue
        meet = reduce(and_, (options[x | y] for y in periods))
        assert meet
        choices[pack(x)] = next(indices(meet))
    edits = [pack(1 << j) for j in range(9)]
    for x in range(512):
        k = pack(x)
        assert options[x] >> choices[k] & 1
        for i, t in enumerate(edits):
            assert (
                pack(x ^ (1 << i)) == k ^ t
                and pack(x | (1 << i)) == k | t
                and pack(x & ~(1 << i)) == k & ~t
            )
    return dict(
        ignore=mask,
        states=len(choices),
        edits=edits,
        decision=[choices[i] for i in range(len(choices))],
        blockers=blockers,
    )


def encode(vals):
    tags = {}
    return [1 << tags.setdefault(v, len(tags)) for v in vals]


def run(times, inputs):
    t = perf_counter()
    dispatch = json.loads((inputs / "dispatch.json").read_text())
    panel = json.loads((ARCHIVE / "compiler.json").read_text())
    programs = [signed(panel, row) for row in panel["results"]]
    rays = [matrix(panel, r) for r in panel["results"]]
    prices = []
    for m in range(512):
        row = []
        for w, prog in zip(rays, programs):
            cone = reduce(int.__or__, (w[i] for i in indices(m)), 0)
            p = sum(prog["ops"][k][0] == "*" for k in indices(cone))
            row.append((cone.bit_count() - p, p))
        prices.append(row)
    times["acquire"] = perf_counter() - t
    result = {}
    for rate in [1, 2, 4, 8]:
        t = perf_counter()
        work = [[a + rate * p for a, p in line] for line in prices]
        costs = list(map(min, work))
        opts = [sum(1 << j for j, x in enumerate(line) if x == v) for line, v in zip(work, costs)]
        if rate == 1:
            assert opts[1:] == dispatch["options"]
        first = [next(indices(x)) for x in opts]

        def winner(m):
            r = prune(programs[first[m]], m)
            return tuple(map(tuple, r["ops"])), tuple(r["outputs"]), m

        observations = dict(
            value=encode(costs),
            multiplicity=encode(list(map(int.bit_count, opts))),
            witness=encode(first),
            executable=encode([winner(m) for m in range(512)]),
        )
        table = {"any": classes(opts), **{k: classes(v) for k, v in observations.items()}}
        times[f"fold{rate}"] = perf_counter() - t
        v = table["any"]

        def replay():
            k = m = 0
            output = []
            for i in range(1, 512):
                t = (i & -i).bit_length() - 1
                m ^= 1 << t
                k ^= v["edits"][t]
                output.append(v["decision"][k])
            return output

        costs_time = []
        for _ in range(21):
            t = perf_counter()
            hits = replay()
            costs_time.append(perf_counter() - t)
        times[f"scan{rate}"] = median(costs_time[1:])
        assert all(opts[i ^ (i >> 1)] >> j & 1 for i, j in enumerate(hits, 1))
        result[rate] = table
    return result
