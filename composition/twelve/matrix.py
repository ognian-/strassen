"""Fourteen-slot census and stratified binary tests on all thirteen hosts."""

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

        with ThreadPoolExecutor(10 if stem != "sieve" else 4) as pool:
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
        if sum(ranks.values()) != comb(23, 14):
            raise ArithmeticError("coverage")
        sample = dict(zip(sorted({s[-1] for s in ranks}), picks, strict=True))
        return dict(ranks=ranks, sample=sample)

    return survey("strata", count, times)


def sample(times, inputs):
    panel = json.loads((inputs / "strata.json").read_text())

    def search(exe, k, data):
        out = {}
        for rank, masks in panel[k]["sample"].items():
            text = check_output([exe], input=data + " ".join(map(str, masks)) + "\n", text=True)
            out[rank] = [list(map(int, line.split())) for line in text.splitlines()]
            if [r[0] for r in out[rank]] != masks:
                raise ArithmeticError("sample coverage")
        return out

    return survey("project", search, times)


def run(times, inputs):
    panel = json.loads((inputs / "strata.json").read_text())

    def search(exe, k, data):
        selected = {m: r for r, v in panel[k]["sample"].items() for m in v}
        lines = check_output(
            [exe], input=data + " ".join(map(str, selected)) + "\n", text=True
        ).splitlines()
        bins = {}
        picks = {}
        for line in lines[:-1]:
            kind, *fields = line.split()
            if kind == "pick":
                m, r, u = fields
                if selected.pop(int(m)) != r:
                    raise ArithmeticError("rank")
                picks[int(m)] = int(u)
            else:
                r, u, n, m = fields
                bins.setdefault(r, {})[u] = [int(n), int(m)]
        if selected or sum(v[0] for b in bins.values() for v in b.values()) != comb(23, 14):
            raise ArithmeticError("coverage")
        return dict(bins=bins, picks=picks, tests=int(lines[-1].split()[1]))

    return survey("sieve", search, times)
