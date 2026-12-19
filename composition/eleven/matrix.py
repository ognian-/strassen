"""Thirteen-slot census and stratified binary tests on all thirteen hosts."""

import json
from concurrent.futures import ThreadPoolExecutor
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..eight.corrections import orbit_signature, variants
from ..eight.matrix import encode
from ..nine.matrix import build as compile_cpp


def build(d, name):
    return compile_cpp(d, name, Path(__file__).parent)


def survey(stem, fn, times):
    with TemporaryDirectory() as d:
        exe = build(d, stem)
        hosts = list(variants())
        if len(set(orbit_signature(h) for k, h in hosts)) != 13:
            raise ArithmeticError("orbits")

        def compute(item):
            k, h = item
            start = perf_counter()
            result = fn(exe, k, encode(h))
            return k, result, perf_counter() - start

        with ThreadPoolExecutor(10) as pool:
            rows = list(pool.map(compute, hosts))
        for k, r, elapsed in rows:
            times[k] = elapsed
        return {k: r for k, r, _ in rows}


def strata(times, inputs):
    def count(exe, k, data):
        lines = check_output([exe, "256"], input=data, text=True).splitlines()
        ranks = {}
        picks = []
        for line in lines:
            key, *v = line.split()
            if key == "pick":
                picks.append(list(map(int, v)))
            else:
                ranks[key] = int(v[0])
        if sum(ranks.values()) != comb(23, 13):
            raise ArithmeticError("coverage")
        sample = dict(zip(sorted({s[-1] for s in ranks}), picks, strict=True))
        return dict(ranks=ranks, sample=sample)

    return survey("strata", count, times)


def cover(times, inputs, sample=False):
    panel = json.loads((inputs / "strata.json").read_text())

    def search(exe, k, data):
        cmd = [exe]
        if sample:
            cmd.append("sample")
            chosen = panel[k]["sample"]["9"]
            data += " ".join(map(str, chosen)) + "\n"
        rows = check_output(cmd, input=data, text=True).splitlines()
        pending = [int(x.split()[1]) for x in rows[:-1]]
        span, lines, probes, planes, *inside = map(int, rows[-1].split()[1:])
        size = (
            len(chosen) if sample else sum(n for s, n in panel[k]["ranks"].items() if s[-1] == "9")
        )
        if span + lines + len(pending) != size or sum(inside) != size:
            raise ArithmeticError("coverage")
        return dict(
            span=span, lines=lines, probes=probes, planes=planes, inside=inside, pending=pending
        )

    return survey("cover", search, times)


def sample(times, inputs):
    return cover(times, inputs, True)


def run(times, inputs):
    panel = json.loads((inputs / "strata.json").read_text())

    def search(exe, k, data):
        out = {}
        for r in sorted(panel[k]["sample"], reverse=True):
            rows = check_output([exe, r], input=data, text=True).splitlines()
            pending = [int(x.split()[1]) for x in rows[:-1]]
            v = list(map(int, rows[-1].split()[1:]))
            if v[0] != len(pending) or sum(v[:5]) != sum(
                n for s, n in panel[k]["ranks"].items() if s[-1] == r
            ):
                raise ArithmeticError("coverage")
            out[r] = dict(
                span=v[1],
                lines=v[2],
                internal=v[3],
                pairs=v[4],
                tests=v[10],
                forced=v[11],
                probes=v[12],
                planes=v[13],
                pending=pending,
            )
        return out

    return survey("fast", search, times)


def batch(hosts, pending, bucket):
    parts = []
    which = {}
    for i, (name, data) in enumerate(hosts):
        masks = []
        for r, group in pending[name].items():
            for m in group:
                if m % 13 != bucket:
                    continue
                if m.bit_count() != 13 or m >= 1 << 23 or (i, m) in which:
                    raise ArithmeticError("mask")
                which[i, m] = name, r
                masks.append(m)
        parts.append(f"{i} {len(masks)} {data}" + " ".join(map(str, masks)) + "\n")
    return "".join(parts), which


def summarize(rows, which):
    from collections import Counter

    counts = {}
    stats = dict(
        zip(
            ("unique", "hits", "cross_host", "fano", "directions", "probes", "planes"),
            map(int, rows[-1].split()[1:]),
            strict=True,
        )
    )
    for line in rows[:-1]:
        i, m, inside, reason, directions = map(int, line.split())
        name, r = which.pop((i, m))
        group = counts.setdefault((name, r), [Counter(), [], {}])
        group[0][reason] += 1
        group[0]["directions"] += directions
        if not inside:
            group[0]["empty"] += 1
        if not reason:
            group[1].append(m)
        group[2].setdefault(reason, [m, inside, directions])
    if which or sum(c["directions"] for c, _, _ in counts.values()) != stats["directions"]:
        raise ArithmeticError("incomplete projection")
    return counts, stats


def project(hosts, pending, execute):
    from collections import Counter

    def shard(j):
        data, which = batch(hosts, pending, j)
        if not which:
            return {}, {}
        return summarize(execute(j, data), which)

    out = {}
    totals = Counter()
    with ThreadPoolExecutor(5) as pool:
        for report, work in pool.map(shard, range(13)):
            totals.update(work)
            for (name, r), (counts, missing, examples) in report.items():
                group = out.setdefault(name, {}).setdefault(
                    r, dict(reasons=[0] * 6, empty=0, directions=0, open=[], examples={})
                )
                for j in range(6):
                    group["reasons"][j] += counts[j]
                for k in ("empty", "directions"):
                    group[k] += counts[k]
                group["open"].extend(missing)
                for k, v in examples.items():
                    group["examples"].setdefault(k, v)
    for name, p in pending.items():
        for r, v in p.items():
            group = out.get(name, {}).get(r)
            if len(v) != (sum(group["reasons"]) if group else 0):
                raise ArithmeticError("coverage")
    return dict(hosts=out, work=totals)


def projection(times, inputs):
    primary = json.loads((inputs / "matrix.json").read_text())
    panel = json.loads((inputs / "strata.json").read_text())
    hosts = [(k, encode(h)) for k, h in variants()]
    jobs = {
        "lower": {
            k: {r: p["pending"] for r, p in v.items() if r != "9"} for k, v in primary.items()
        },
        "nine": {k: {"9": v["9"]["pending"]} for k, v in primary.items()},
        "control": {k: {"9": v["sample"]["9"]} for k, v in panel.items()},
    }
    out = {}
    with TemporaryDirectory() as d:
        exe = build(d, "project")
        for key, pending in jobs.items():
            start = perf_counter()
            out[key] = project(
                hosts,
                pending,
                lambda j, data: check_output([exe], input=data, text=True).splitlines(),
            )
            times[key] = perf_counter() - start
    return out
