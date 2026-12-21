"""One delayed coefficient, with its predecessor charged through release."""

import json
from collections import Counter
from pathlib import Path
from subprocess import check_output
from subprocess import run as invoke
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twentyseven import marks as prior
from .common import XXVI, get


def prepare():
    cases, jobs = prior.lookup()
    unique = {}
    trials = []
    refs = []
    for a, b in zip(cases[::2], cases[1::2]):
        i, _j, bit, _obs, q, _t, requests = a
        assert bit == 0 and b[0] == i
        M, mask, goals = jobs[q]
        other = jobs[b[4]][2]
        both = prior.old.prior.maximal(u & v for u in goals for v in other)
        first = prior.old.prior.blocks([(x, c, c) for ((x, f, c), *_) in requests])
        row = tuple((M, mask, s) for s in (goals, other, both, first))
        if row not in unique:
            unique[row] = len(trials)
            trials.append(row)
        refs.append((unique[row], (a, b)))
    return refs, trials


def encode(trials):
    data = prior.source([v for t in trials for v in t])
    return f"{len(trials)}\n" + data.split("\n", 1)[1]


def compile_solver(path):
    exe = Path(path) / "delayed"
    header, _ = Path(prior.__file__).with_suffix(".cpp").read_text().split("int main()")
    (Path(path) / "base_marks.hpp").write_text(header)
    invoke(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-march=native",
            "-I",
            path,
            Path(__file__).with_suffix(".cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    return exe


def audit(trial, phase, hold, tree):
    states, digit = trial[0][:2]
    it = iter(tree)
    events = []
    paths = []

    def visit(s, p, on, used, d, r, bill, life):
        w = next(it)
        if w == -2:
            assert p == 2 and any(s & ~v == 0 for v in trial[3][2])
            events.append((s, 2, d))
            for z in range(2):
                visit(s, z, on, used, d, r, bill, life)
            return
        if w == -3:
            assert on == 1
            visit(s, p, 2, used, d, r, bill, life)
            return
        if w == 0:
            assert p < 2 and any(s & ~v == 0 for v in trial[p][2])
            events.append((s, p, d))
            paths.append((d, r, bill + life, bill, life))
            return
        assert w > 0 and (on != 2 or not w & digit)
        fresh = bool(w & used)
        children = Counter()
        for i, k in enumerate(states):
            if s >> i & 1:
                children[(w & k).bit_count()] |= 1 << i
        assert len(children) >= 2
        for z in sorted(children):
            visit(
                children[z],
                p,
                on,
                w if fresh else w | used,
                d + 1,
                r + fresh,
                bill + w.bit_count(),
                life + (on == 1),
            )

    visit((1 << len(states)) - 1, phase, hold, 0, 0, 0, 0, 0)
    assert next(it, None) is None
    return list(map(max, zip(*paths))), events


def decode(trial, line):
    it = iter(map(int, line.split()))
    data = []
    for p, mode in ((2, 0), (0, 1), (1, 1), (2, 1)):
        floor = next(it)
        outcomes = []
        best = 1000
        while True:
            d = len(outcomes) + 1
            v = next(it)
            words = [next(it) for _ in range(next(it))]
            stop = next(it)
            assert floor <= v <= best
            best = v
            if words:
                stats, _events = audit(trial, p, mode, words)
                assert stats[0] <= d and stats[1] <= 2 and stats[2] == v
                outcomes.append([stats, words])
            else:
                assert v == 1000
                outcomes.append(None)
            if stop:
                assert v <= d or v == floor
                break
        data.append({"floor": floor, "paths": outcomes})
    counts = list(it)
    assert len(counts) == 3
    return {"panels": data, "counts": counts}


def cost(v, d):
    t = v[min(len(v) - 1, d)]
    return t[0][2] if t else 1000


def check(trial, report, pair):
    data = []
    for n, (p, m) in enumerate(((2, 0), (0, 1), (1, 1), (2, 1))):
        proof = []
        for r in report["panels"][n]["paths"]:
            if r is None:
                proof.append(None)
                continue
            events = audit(trial, p, m, r[1])[1]
            replies = []
            for subset, z, d in events:
                actions = []
                for k in [0] if z == 2 else range(1 if p == 2 else 0, 3):
                    claims = pair[min(z, 1)][-1]
                    price = set()
                    live = -1
                    for i, h in enumerate(claims):
                        if subset >> i & 1:
                            x, _f, c = h[k]
                            price.add(x)
                            live &= c
                    assert live and len(price) == 1
                    actions.append([next(iter(price)), (live & -live).bit_length() - 1])
                replies.append(actions)
            proof.append(replies)
        data.append(proof)
    return data


def run(times, inputs):
    begin = perf_counter()
    before = get("marks")
    previous = get("marks", XXVI)
    table = prior.controls(previous)
    for t, s in before["signs"]:
        assert json.loads(json.dumps(prior.old.signing(table[t]))) == s
    for item in before["reports"]:
        for row in item["paths"]:
            if not row:
                continue
            stats, tree = row
            assert (
                list(
                    prior.replay((item["states"], item["digit"], item["goals"]), tree)[
                        0
                    ]
                )
                == stats
            )
    assert len(before["failed"]) == 24 and before["events"] == 2201
    refs, jobs = prepare()
    times["controls"] = perf_counter() - begin
    with TemporaryDirectory() as d:
        begin = perf_counter()
        exe = compile_solver(d)
        times["compiler"] = perf_counter() - begin
        begin = perf_counter()
        result = check_output([exe], text=True, input=encode(jobs))
        times["search"] = perf_counter() - begin
    begin = perf_counter()
    reports = [decode(t, l) for t, l in zip(jobs, result.splitlines(), strict=True)]
    rec = []
    for (m, pair), (i, old) in zip(refs, before["combined"], strict=True):
        assert i == pair[0][0]
        r = reports[m]
        bills = [t["paths"] for t in r["panels"]]
        depth = max(len(old), *map(len, bills))
        levels = []
        for d in range(depth):
            base = old[min(d, len(old) - 1)]
            a, b, c, f = [cost(v, d) for v in bills]
            row = [1000 if base < 0 else base, a, max(b, c), f]
            assert row[0] <= min(row[1:]) and row[-1] >= max(row)
            levels.append([z if z < 1000 else -1 for z in row])
        actions = check(jobs[m], r, pair)
        rec.append({"history": i, "trial": m, "bills": levels, "actions": actions})
    times["verification"] = perf_counter() - begin
    return {
        "cases": rec,
        "reports": reports,
        "events": before["events"],
        "rejected": before["failed"],
    }
