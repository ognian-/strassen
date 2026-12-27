"""Recompute the decisions made using measured LIV clocks."""

import json
from math import isfinite
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory

from ..campaign54 import ARCHIVE
from . import direct, installs, lifetimes, restarts

CHARTS = ("chartstream", "chartalternating")
MEASURED = (*CHARTS, "direct", "arrivals", "restarts", "installs", "lifetimes")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def same(left, right, message):
    # JSON scalar types matter. In particular a decision and its cost differ.
    def encode(v):
        return json.dumps(v, allow_nan=False, sort_keys=True)

    require(encode(left) == encode(right), message)


def clocks(values, count):
    require(
        len(values) == count and all(type(x) is int and x > 0 for x in values),
        f"Expected {count} positive integer readings",
    )


def host(begin, end, wall=1):
    for sample in (begin, end):
        clocks(sample[:3], 3)
        require(
            len(sample) == 6
            and all(type(x) is float and isfinite(x) and x >= 0 for x in sample[3:]),
            "Invalid host load",
        )
    require(
        end[0] - begin[0] >= wall and end[1] >= begin[1] and end[2] >= begin[2],
        "Host samples out of order",
    )


def exchange(name, data):
    host(data.pop("start"), data.pop("end"))
    for graph in data["graphs"]:
        h = graph[1]
        if name == "arrivals":
            # Distance bound, winners, lookups, installed IDs and peaks remain.
            clocks(graph[2][:1], 1)
            graph[2][0] = None
            for n, plain, skip, calendar, packed in graph[-1]:
                clocks(plain, h)
                clocks(skip, 22)
                plain.clear()
                skip.clear()
                for config in [calendar, *packed]:
                    clocks(config[1:2], 1)
                    config[1] = None
                    clocks([row[0] for row in config[2]], h - 22)
                    for row in config[2]:
                        row[0] = None
            continue
        for n, sample, plain, counts, policies in graph[-1]:
            probe, size, peak, distinct, duplicates, setup, use = sample
            clocks([probe, setup, use], 3)
            clocks(plain, 40)
            for cap, candidates in policies:
                for scheme, config, log, bills in candidates:
                    work = log if scheme == "sorted" else [row[0] for row in log]
                    clocks(work, 40)
                    clocks(config[-1:], 1)
                    predicted = direct.prior(
                        config[-1], plain, work, [duplicates, probe, setup, use]
                    )
                    same(predicted, bills, f"Incorrect {scheme} pilot or charge")
                    bills.clear()
                    config.pop()
                    if scheme == "sorted":
                        log.clear()
                    else:
                        for row in log:
                            row.pop(0)
            sample[:] = size, peak, distinct, duplicates
            plain.clear()


def display(data):
    # Executable size and host thread count depend on the machine. Preserve
    # every worker address, build identity and serialized output length.
    clocks([data.pop("threads")], 1)
    builds = data.pop("build")
    require(len(builds) == 16, "Wrong number of builds")
    for start, finish, fee, work in builds:
        clocks(work, 3)
        clocks([fee], 1)
        require(fee >= work[0] >= work[1], "Invalid compilation charges")
        host(start, finish, fee)
    last = {}
    for worker in data["workers"]:
        n, start, _serial, kind, source, fee, begin, end, wall, result = worker
        clocks([wall], 1)
        host(begin, end, wall)
        bought = kind == "cold" or (kind == "reuse" and not start)
        same(fee, builds[source][2] if bought else 0, "Invalid build fee")
        prep, load, check, forecast, previous, calls, elapsed = result
        clocks([prep, load, check, elapsed], 4)
        require(len(calls) == n, "Wrong lifetime")
        for row in calls:
            clocks(row, 5)
        require(
            wall
            >= elapsed
            >= prep + load + check + sum(row[0] + row[1] for row in calls),
            "Inconsistent call times",
        )
        same(previous, last.get((n, kind)), "Forecast was not carried forward")
        same(forecast, restarts.predict(calls[:12], load, n, fee), "Wrong first sample")
        last[n, kind] = forecast + (0 if kind == "cold" else fee)
        worker[5:] = [[r[-1] for r in calls]]


def checked(folder):
    """Check all seven ledgers. Return just the stable records and counters."""
    if not __debug__:
        raise RuntimeError("The billing routines require assertions")
    with TemporaryDirectory() as tmp:
        working = Path(tmp)
        for key in ("restarts", "direct", "arrivals", "obligations"):
            name = key + ".json"
            source = folder / name
            # The repeat archives store the measured files only.
            if key == "obligations" and not source.exists():
                source = ARCHIVE / name
            (working / name).symlink_to(source.resolve(strict=True))
        stable = {}
        for name in MEASURED:
            data = json.loads((folder / (name + ".json")).read_bytes())
            if name in CHARTS:
                for job, counts, times in data["rows"]:
                    clocks(times, 3)
                    times.clear()
            elif name == "restarts":
                display(data)
            elif name in ("arrivals", "direct"):
                exchange(name, data)
            else:
                module = installs if name == "installs" else lifetimes
                same(data, module.run({}, working), f"Invalid {name} bill")
                continue
            stable[name] = data
    return stable


def metrics(folder):
    """Run after checking. Preserve unrounded numbers for report tables."""

    def read(name):
        return json.loads((folder / (name + ".json")).read_bytes())

    installs = read("installs")
    series = read("lifetimes")["series"]
    rows = read("chartstream")["rows"]
    medians = {tuple(key): median(t) for key, counts, t in rows}
    return {
        "early_wins": {
            name: [
                sum(r[i] for k, n, r in installs["early"] if k[-1] == name)
                for i in (4, 5, 6)
            ]
            for name in ("sorted", "install", "wait")
        },
        "late_ns": installs["standalone"],
        "calendar_wins": sum(r[6] for _, _, r in installs["late"]),
        "calendar_group_wins": sum(r[2] < r[1] for _, _, r in installs["late"]),
        "display_correct": [
            sum(column) for column in zip(*(x[-1] for x in series), strict=True)
        ],
        "display_288_saving_ns": {
            kind: r[0] - r[1] for (n, kind), workers, r, diag in series if n == 288
        },
        "cache_wins": [
            sum(
                t < medians[lane, 0, 0, 0, 0, 1, 0]
                for (l, mode, c, *_), t in medians.items()
                if l == lane and c
            )
            for lane in (1, 2)
        ],
    }


def quotes(folders):
    """Cross observed pilots with observed fees at the same worker address."""
    from fractions import Fraction

    rows = []
    meetings = []
    for folder in folders:
        series = json.loads((folder / "lifetimes.json").read_bytes())["series"]
        rows.append(
            {
                (n, treatment, w[0]): (w[3] + w[7], w[7])
                for (n, treatment), workers, _, _ in series
                for w in workers
            }
        )
        bills = json.loads((folder / "installs.json").read_bytes())["bills"]
        meetings.append([b[2] < b[1] for _, fee, group in bills for b in group])
    require(
        len(rows[0]) == 36 and all(r.keys() == rows[0].keys() for r in rows),
        "Mismatched display workers",
    )
    switches = []
    cuts = []
    for key in sorted(rows[0]):
        cells = []
        for i, left in enumerate(rows):
            answer = ""
            value = left[key][0]
            for j, right in enumerate(rows):
                fee = right[key][1]
                answer += "+" if value > fee else "-"
                if fee and value > 0:
                    cuts.append((Fraction(value, fee), key, i, j))
            cells.append(answer)
        if len(set("".join(cells))) > 1:
            switches.append([list(key), cells])

    def boundary(test, pick):
        found = pick((c for c in cuts if test(c[0])), default=None)
        if found is None:
            return None
        q, key, i, j = found
        return [str(q), list(key), i, j]

    return {
        "varying_signs": switches,
        "lower_closed": boundary(lambda x: x <= 1, max),
        "upper_open": boundary(lambda x: x > 1, min),
        "calendar_always_wins": sum(map(all, zip(*meetings, strict=True))),
    }
