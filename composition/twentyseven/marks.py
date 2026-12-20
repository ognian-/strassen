"""Minimum marked attachment bills after a hidden endpoint continuation."""

import json
from collections import Counter
from time import perf_counter

from ..geometry import indices
from ..twentysix import jets
from ..twentysix import marks as old
from .common import get


def bipolar(a, b, j, t):
    q = tuple(x + 6 * y for x, y in zip((a, b), t))
    finals = [tuple(x + c for x in q) for c in (6, 36)] + [tuple(x * 6 for x in q)]
    return [jets.raw(*p, j, 2, 1)[1][2] for p in finals]


def lookup():
    before = get("marks")
    strict = {
        i
        for i, v in enumerate(before["reports"])
        if v["results"][2][1][0][0] < v["results"][2][2][0][0]
    }
    selected, jobs, raw = old.tasks()
    assert len(selected) == len(before["history"])
    cases = []
    queries = []
    seen = {}
    for i, (job, r, which, outside, ids, x, y, q, proof, trial, pair, number) in enumerate(
        selected
    ):
        if job not in strict:
            continue
        history = before["history"][i]
        assert job == history["job"] and list(proof[:3]) == history["jet"][:3]
        panel = r["panels"][which]
        asks = [panel["labels"].index(x) for x in panel["order"]]
        base, one = old.prior.old.options(panel, r, r["valid"])
        choices = (y, x) if q else (x, y)
        observed = [bipolar(*proof[:3], t) for t in choices]
        assert all(set(w) == {0, 1} for w in observed)
        for bit in (0, 1):
            claims = []
            for digits, first in zip(choices, pair):
                final = base ^ (1 << asks[digits[0]]) ^ (1 << asks[digits[1]]) ^ (1 << asks[bit])
                for h, z in zip(ids, first):
                    claims.append((*z, one(panel["masks"][h] & final)[0]))
            states, digit, ends, _ = jobs[job]
            extra = old.prior.blocks([(p, m, m) for (*_, (p, f, m)) in claims])
            final = old.prior.maximal(u & v for u in ends for v in extra)
            key = (states, digit, final)
            if key not in seen:
                seen[key] = len(queries)
                queries.append(key)
            cases.append((i, job, bit, observed, seen[key], r["t"], claims))
    assert len(cases) == 154
    return cases, queries


def source(jobs):
    out = [str(len(jobs))]
    for states, digit, goals in jobs:
        words = [len(states), digit.bit_length(), len(goals), *states]
        for h in goals:
            words.extend([(h >> k) & ((1 << 64) - 1) for k in (0, 64, 128)])
        out.append(" ".join(map(str, words)))
    return "\n".join(out) + "\n"


def replay(goal, word):
    return old.replay((*goal, None), word)


def read_line(line, job):
    it = iter(map(int, line.split()))
    floor = next(it)
    paths = []
    threshold = 1000
    for depth in range(1, floor + 1):
        bill, n = next(it), next(it)
        v = [next(it) for _ in range(n)]
        assert floor <= bill <= threshold
        threshold = bill
        if bill == 1000:
            assert not v
            paths.append(None)
            continue
        stats, _ = replay(job, v)
        assert stats[0] <= depth and stats[1] <= 2 and stats[2] == bill
        paths.append([stats, v])
        if bill == floor:
            break
    assert threshold == floor
    steps, cells, cut = next(it), next(it), next(it)
    assert next(it, None) is None
    return dict(
        states=job[0],
        digit=job[1],
        goals=job[2],
        paths=paths,
        floor=floor,
        tests=steps,
        cells=cells,
        cut=cut,
    )


def controls(previous):
    rejected = []
    source = {}
    for r in get("marks", old.prior.PRIOR)["cases"]:
        valid, _, _, profile = old.prior.old.local_signs(r)
        assert valid == r["valid"]
        for i, (u, f) in enumerate(profile):
            if f is None:
                rejected.append([r["t"], i, u])
        source[r["t"]] = r
    assert len(rejected) == 24 and json.loads(json.dumps(rejected)) == previous["failed"]
    event = set()
    strict = []
    for h in previous["history"]:
        index = h["job"]
        z = previous["reports"][index]
        a, b, c = z["results"][2]
        if b[0][0] < c[0][0]:
            strict.append(index)
        for m, d in h["conflicts"]:
            event.add((h["t"], h["menu"], h["outside"], str(h["digits"]), m, d))
    assert len(event) == 2201 and len(strict) == 77
    for j in set(strict):
        t = previous["reports"][j]
        for stats, v in t["results"][2]:
            assert list(replay((t["states"], t["digit"], t["ends"]), v)[0]) == stats
    return source


def run(times, inputs):
    from pathlib import Path
    from subprocess import check_output, run
    from tempfile import TemporaryDirectory

    start = perf_counter()
    prev = get("marks")
    table = controls(prev)
    cases, jobs = lookup()
    times["controls"] = perf_counter() - start
    start = perf_counter()
    with TemporaryDirectory() as d:
        exe = Path(d) / "marks"
        run(["g++", "-O3", "-std=c++20", Path(__file__).with_suffix(".cpp"), "-o", exe], check=True)
        times["compiler"] = perf_counter() - start
        start = perf_counter()
        result = check_output([exe], text=True, input=source(jobs))
        times["solver"] = perf_counter() - start
    start = perf_counter()
    reports = [read_line(line, job) for line, job in zip(result.splitlines(), jobs, strict=True)]
    signs = {t: old.signing(table[t]) for t in sorted({v[-2] for v in cases})}
    original = dict(prev["signs"])
    for t, s in signs.items():
        assert json.loads(json.dumps(s)) == original[t]
    info = []
    hist = Counter()
    whole = []
    for i, job, bit, obs, target, t, claims in cases:
        source_row = table[t]
        sn = reports[target]
        answers = []
        for row in sn["paths"]:
            if row is None:
                answers.append(None)
                continue
            stats, tree = row
            leaves = replay(jobs[target], tree)[1]
            end = []
            for s in leaves:
                choice = []
                for q in range(3):
                    common = -1
                    price = set()
                    for pos in indices(s):
                        p, valid, ok = claims[pos][q]
                        common &= ok
                        price.add(p)
                    assert common and len(price) == 1
                    action = next(indices(common))
                    if action == len(source_row["recipes"]):
                        assert price == {-1}
                    else:
                        assert signs[t][action] and price == {source_row["cost"][action]}
                    choice.append(action)
                end.append(choice)
            answers.append(end)
        hist[bit, tuple(v[0][2] if v else -1 for v in sn["paths"])] += 1
        info.append(
            dict(history=i, old=job, bit=bit, posterior=obs, task=target, t=t, actions=answers)
        )
    for a, b in zip(info[::2], info[1::2]):
        assert a["history"] == b["history"]
        options = [reports[q["task"]]["paths"] for q in (a, b)]
        fees = [
            max(v[min(k, len(v) - 1)][0][2] if v[min(k, len(v) - 1)] else 1000 for v in options)
            for k in range(max(map(len, options)))
        ]
        whole.append([a["history"], [-1 if x == 1000 else x for x in fees]])
    times["verification"] = perf_counter() - start
    return dict(
        reports=reports,
        events=2201,
        failed=prev["failed"],
        signs=sorted(signs.items()),
        cases=info,
        hist=sorted(hist.items()),
        combined=whole,
    )
