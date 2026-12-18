"""Twelve-slot census and stratified binary tests on all thirteen hosts."""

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

        with ThreadPoolExecutor(4) as pool:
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
        if sum(ranks.values()) != comb(23, 12):
            raise ArithmeticError("coverage")
        sample = dict(zip(sorted({s[-1] for s in ranks}), picks, strict=True))
        return dict(ranks=ranks, sample=sample)

    return survey("strata", count, times)


def planes(times, inputs):
    panel = json.loads((inputs / "strata.json").read_text())

    def search(exe, k, data):
        survivors, stats = check_output([exe], input=data, text=True).splitlines()
        masks = list(map(int, survivors.split()))
        n, low, excluded, classes, pairs, joins, checks = map(int, stats.split())
        if len(masks) != n or n + low + excluded != sum(
            v for r, v in panel[k]["ranks"].items() if r[-1] == "9"
        ):
            raise ArithmeticError("coverage")
        return dict(
            open=masks,
            low=low,
            excluded=excluded,
            classes=classes,
            pairs=pairs,
            joins=joins,
            triples=checks,
        )

    return survey("planes", search, times)


def lines(times, inputs, sample=False):
    from collections import Counter

    panel = json.loads((inputs / "strata.json").read_text())

    def search(exe, k, data):
        inside, results, remaining = {}, Counter(), []
        chosen = panel[k]["sample"]["8"]
        if sample:
            data += " ".join(map(str, chosen)) + "\n"
        for row in check_output([exe, str(int(sample))], input=data, text=True).splitlines():
            key, *v = row.split()
            if key == "trial":
                results["".join(v)] += 1
            if key == "open":
                remaining.append(tuple(map(int, v)))
            if key == "inside":
                inside[int(v[0])] = int(v[1])
            if key == "work":
                n, probes = map(int, v)
        expected = (
            len(chosen) if sample else sum(v for r, v in panel[k]["ranks"].items() if r[-1] == "8")
        )
        if n != expected or sum(inside.values()) != n:
            raise ArithmeticError("rank eight")
        return dict(n=n, inside=inside, lines=probes, across=results, remaining=remaining)

    return survey("lines", search, times)


def sample(times, inputs):
    return lines(times, inputs, True)


def run(times, inputs):
    panel = json.loads((inputs / "strata.json").read_text())
    lines = json.loads((inputs / "lines.json").read_text())

    def search(exe, k, data):
        r = panel[k]["ranks"]
        small = panel[k]["sample"].get("7", [])
        if len(small) != sum(n for a, n in r.items() if a[-1] == "7"):
            raise ArithmeticError("rank seven")
        masks = [*small, *(m for m, u in lines[k]["remaining"])]
        out = check_output([exe], input=data + " ".join(map(str, masks)) + "\n", text=True)
        result = {"7": [], "8": []}
        for m, row in zip(masks, out.splitlines(), strict=True):
            v = list(map(int, row.split()))
            if v[0] != m:
                raise ArithmeticError("projection")
            result["7" if m in small else "8"].append(v)
        return result

    return survey("project", search, times)
