"""Fresh display workers with precommitted tariffs. Physical readings live in --seconds."""

import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from ..fiftyfour import restarts
from ..fiftyfour._repeat import ARCHIVE, REPEAT, VERIFY
from ..fiftyfour._repeat_physical import quotes
from ..fortyseven.common import past

# Contract in ms. None means withdrawn. Action 0 defers, 1 rents, 2 rebuilds.
MENUS = [(3000, 10000), (1000, 16000), (None, 3000), (12000, 8000)]
LENGTHS = (36, 96, 288)
RULES = ("fixed", "limited", "every", "unlimited")
COST = 100


def values(n, offer):
    v = 50 * n - 1
    return [0, *[v - p if p is not None else -(10**6) for p in offer]]


def choose(n, offer):
    v = values(n, offer)
    return v.index(max(v))


def risk(n, avail, action):
    # Max of affine pairwise losses is convex and attains a maximum at a corner.
    assert avail or action != 1
    return max(
        max(v) - v[action]
        for v in (
            values(n, p)
            for p in product((1000, 12000) if avail else (None,), (3000, 16000))
        )
    )


def plan(n, avail, rule, state):
    r, b, paid = state
    action = choose(n, (r, b) if avail or rule == "fixed" else (None, b))
    if not avail and action == 1:
        action = 0
    worst = risk(n, avail, action)
    ask = rule == "every" or (
        rule in ("limited", "unlimited")
        and worst > COST
        and (rule != "limited" or paid + COST <= 300)
    )
    return [int(ask), action, worst]


def decide(n, prior, state, read):
    ask, pick, worst = prior
    r, b, paid = state
    if ask:
        assert read
        t, b = read
        r = t if t is not None else r
        paid += COST
        action = choose(n, read)
    else:
        assert read is None
        action = pick
    return [action, COST if ask else worst, [r, b, paid]]


def schedule(fetch):
    state = {name: [*MENUS[0], 0] for name in RULES}
    for j in range(len(MENUS)):
        for n in LENGTHS:
            avail = MENUS[j][0] is not None
            before = [plan(n, avail, name, state[name]) for name in RULES]
            offer = fetch(j) if any(q[0] for q in before) else None
            assert tuple(offer) == MENUS[j]
            after = []
            v = values(n, offer)
            for name, p in zip(RULES, before, strict=True):
                a, cap, state[name] = decide(n, p, state[name], offer if p[0] else None)
                loss = max(v) - v[a] + p[0] * COST
                assert loss <= cap
                after.append([*p, a, cap, state[name], loss])
            yield [j, n, offer, after]


def legacy():
    paths = [ARCHIVE, REPEAT, VERIFY / "a", VERIFY / "b"]
    cuts = quotes(paths)
    data = []
    for p in paths:
        s = json.loads((p / "lifetimes.json").read_text())["series"]
        data.append(
            {
                (n, kind, r[0]): (r[3] + r[7], r[7])
                for (n, kind), ws, *_ in s
                for r in ws
            }
        )

    def classes(scale):
        g = [{}, {}]
        for i in range(4):
            diag = []
            full = []
            for key in sorted(data[i]):
                v, f = data[i][key]
                diag.append(v > scale * f)
                for d in data:
                    u, h = d[key]
                    full.extend([v > scale * h, u > scale * f])
            for m, k in zip(g, (tuple(diag), tuple(full)), strict=True):
                m.setdefault(k, []).append(i)
        return [list(z.values()) for z in g]

    a = classes(1)
    b = classes(Fraction(cuts["upper_open"][0]))
    assert [len(a[0]), len(a[1]), len(b[1])] == [2, 3, 4]
    return [cuts["upper_open"], a, b]


def observe(*args):
    begin = restarts.system()
    wall, data = restarts.child(*args)
    end = restarts.system()
    if args[0] == "trial":
        prep, setup, comparison, _, _, bill, worker = data
        assert wall >= worker >= prep + setup + comparison and len(bill) == args[3]
        data = [prep, setup, comparison, bill, worker]
    return [begin, end, wall, data]


def expected():
    return [s for _, _, lengths in past(53, "display")["orders"][0][1] for s in lengths]


def run(times, inputs):
    log = []
    sizes = expected()
    times.update(threads=os.cpu_count(), read=[], build=[], workers=[])
    with TemporaryDirectory() as d:
        path = Path(d) / "quote"
        ready = Path(d) / "installed.so"
        times["build"].append(observe("build", ready))

        def fetch(j):
            path.write_text(json.dumps(MENUS[j]))
            t = perf_counter_ns()
            s = check_output(
                [
                    sys.executable,
                    "-B",
                    "-c",
                    "import json,sys; print(json.dumps(json.load(open(sys.argv[1]))))",
                    str(path),
                ]
            )
            result = json.loads(s)
            times["read"].append(perf_counter_ns() - t)
            return result

        for i, row in enumerate(schedule(fetch)):
            j, n, _, _ = row
            # Freeze every answer before launching a cold build or worker.
            log.append(row)
            path2 = Path(d) / f"new{i}.so"
            times["build"].append(observe("build", path2))

            def trial(target, n=n):
                return observe("trial", target, 0, n, 0, None)

            order = [ready, path2] if j < 2 else [path2, ready]
            if i % 2:
                with ThreadPoolExecutor(max_workers=2) as pool:
                    pair = list(pool.map(trial, order))
            else:
                pair = list(map(trial, order))
            if j >= 2:
                pair.reverse()
            for item in pair:
                assert [z[-1] for z in item[-1][3]] == sizes[:n]
            times["workers"].append(pair)
            path2.unlink()
    return {"past": legacy(), "lengths": sizes, "schedule": log, "rules": RULES}
