"""One chart-only commitment followed by row-only recourse, with a faulty reading."""

from functools import reduce
from itertools import combinations
from operator import and_
from pathlib import Path
from subprocess import check_output
from subprocess import run as invoke
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twentyseven import packing as old
from .common import XXVI, get

F = old.old.FULL


def meet(s, v):
    return reduce(and_, (x for i, x in enumerate(v) if s >> i & 1))


def block(probes, a):
    # A shortest incompatible family inside one chart. Test all replies.
    for i, t in enumerate(probes[:6]):
        if meet(t, a):
            continue
        cells = {v: j for j, v in enumerate(a) if t >> j & 1}
        for n in range(2, len(cells) + 1):
            for z in combinations(sorted(cells), n):
                if not reduce(and_, z):
                    return [i, [cells[v] for v in z]]
        raise AssertionError
    return None


def prepare(audit=True):
    work, traces, extra, exact = old.prepare()
    previous = get("packing")
    if audit:
        assert (
            previous["controls"] == traces
            and previous["extra"] == extra
            and previous["exact"] == exact
        )
        for (probes, values), r in zip(work, previous["reports"], strict=True):
            for mode, (fixed, adaptive) in enumerate(zip(r["fixed"], r["adaptive"])):
                v, m, _n, q, l = fixed
                assert (v, q, l) == old.fixed(probes, values, m, mode)
                v, m, q, l = adaptive
                assert (v, q, l) == old.audit(probes, values, m, mode)
        assert (
            old.describe(previous["reports"], [j for i, j, cost in extra])
            == previous["all_pairs"]
        )
        assert [previous["all_pairs"][t][-1][0] for t in ("adaptive", "fixed")] == [
            150875,
            776051,
        ]
    jobs = []
    observed = {}
    rejections = []

    def add(i, j, both, full):
        if j < 0:
            assert i < 0
            return -1
        probes, v = work[j]
        a = work[i][1] if i >= 0 else (1,) * 44
        if both and not full:
            a = tuple(old.old.first(v))
        key = both, full, probes, a, v
        if key in observed:
            return observed[key]
        fail = block(probes, a)
        if fail:
            rejections.append([i, j, both, full, fail])
            idx = -1 - len(rejections)
        else:
            idx = len(jobs)
            jobs.append(key)
        observed[key] = idx
        return idx

    addresses = []
    count = 0
    before = get("packing", XXVI)
    for (joint, t, ids), row in zip(traces, before["rows"], strict=True):
        if joint:
            count += dict(row["tasks"][0]["shape"]).get(3, 0)
        out = []
        for j, k in enumerate(ids):
            both = bool(j & 2)
            full = bool(j & 1)
            out.append(add(ids[j & ~2], k, both, full))
        addresses.append([joint, t, ids, out])
    assert count == 195
    all_pairs = [[i, j, add(-1, j, True, False)] for i, j, h in extra]
    assert len(all_pairs) == 1890
    return jobs, addresses, all_pairs, rejections, previous["reports"]


def source(jobs):
    return (
        str(len(jobs))
        + "\n"
        + "\n".join(
            " ".join(map(str, (int(x), int(y), *t, *a, *v))) for x, y, t, a, v in jobs
        )
        + "\n"
    )


def replay(job, mode, word):
    both, full, probes, first, last = job
    it = iter(int(x, 16) for x in word)

    def visit(s, c, f, p):
        op = next(it)
        if op == 0:
            assert p >= 0
            assert meet(s, last) & (511 if p == 3 else 7 << (3 * p))
            return 0, 0, 0, 1
        if op >= 12:
            assert p < 0 and meet(s, first)
            if not both or full:
                assert op == 15
            else:
                assert op != 15 and meet(s, first) & (1 << (op - 12))
            return visit(s, c, f, op - 12)
        assert (p < 0) == (op <= 6)
        a = s & probes[op - 1]
        b = s ^ a
        assert a and b
        q = min(old.old.fee(a, probes), old.old.fee(b, probes))
        if f == 2:
            children = [visit(u | c, u & c, f, p) for u in (a, b)]
        else:
            children = [visit(u, 0, f, p) for u in (a, b)]
            if f:
                children.append(visit(s, 0, 0, p))
        return (
            q + max(z[0] for z in children),
            int(p < 0) + max(z[1] for z in children),
            int(p >= 0) + max(z[2] for z in children),
            sum(z[3] for z in children),
        )

    data = visit(F, F, mode, -1)
    assert next(it, None) is None
    return data


def decode(job, line):
    values = line.split()
    assert len(values) == 9
    traces = []
    for f in range(3):
        q = int(values[2 * f])
        word = values[2 * f + 1]
        z, early, late, leaves = replay(job, f, word)
        assert z == q
        traces.append([q, word, early, late, leaves])
    a, b, c = (v[0] for v in traces)
    assert a <= b <= c <= 3 * a and b <= 2 * a
    return {"traces": traces, "states": list(map(int, values[6:]))}


def summary(pairs, out, before):
    result = []
    for mode in range(3):
        opt = []
        low = []
        for i, j in pairs:
            if j < -1:
                continue
            opt.append(out[j]["traces"][mode][0] if j >= 0 else 0)
            low.append(before[i]["adaptive"][mode][0] if i >= 0 else 0)
        result.append(
            [
                len(opt),
                sum(opt),
                max(opt, default=0),
                sum(low),
                sum(x == y for x, y in zip(opt, low)),
            ]
        )
    return result


def run(times, inputs):
    begin = perf_counter()
    jobs, addresses, all_pairs, rejected, before = prepare()
    times["controls"] = perf_counter() - begin
    with TemporaryDirectory() as d:
        path = Path(d) / "switch"
        begin = perf_counter()
        invoke(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                path,
            ],
            check=True,
        )
        times["compiler"] = perf_counter() - begin
        begin = perf_counter()
        lines = check_output([path], text=True, input=source(jobs)).splitlines()
        times["search"] = perf_counter() - begin
    begin = perf_counter()
    out = [decode(job, line) for job, line in zip(jobs, lines, strict=True)]
    profiles = [
        [
            joint,
            k,
            summary(
                [(a[k], b[k]) for J, t, a, b in addresses if J == joint], out, before
            ),
        ]
        for joint in (True, False)
        for k in range(8)
    ]
    allp = summary([(j, h) for i, j, h in all_pairs], out, before)
    times["audit"] = perf_counter() - begin
    return {
        "reports": out,
        "ids": addresses,
        "rejected": rejected,
        "profiles": profiles,
        "all_pairs": all_pairs,
        "extended": allp,
    }
