"""Eleven-slot stratified sample followed by the full binary census."""

import json
from collections import Counter
from math import comb
from pathlib import Path
from subprocess import check_output
from subprocess import run as command
from tempfile import TemporaryDirectory
from time import perf_counter

from ..eight.corrections import orbit_signature
from ..eight.matrix import encode, hosts


def build(folder, stem, source=Path(__file__).parent):
    exe = Path(folder) / stem
    command(
        ["g++", "-O3", "-std=c++17", source / (stem + ".cpp"), "-o", exe], check=True
    )
    return exe


def strata(output, cap):
    rows = {}
    masks = []
    for line in output.splitlines():
        key, *data = line.split()
        if key == "open":
            r, m = map(int, data)
            if r != 7 or m.bit_count() != 11 or m >= 1 << 23:
                raise ArithmeticError("unexpected survivor")
            masks.append(m)
        elif key == "stratum":
            r, n, k, classes, pairs, joins, checks, *hist = map(int, data)
            if k != (min(cap, n) if cap else n) or k != sum(hist) or len(hist) != 5:
                raise ArithmeticError("coverage")
            rows[r] = dict(
                size=n,
                checked=k,
                classes=classes,
                pairs=pairs,
                joins=joins,
                triples=checks,
                reasons=hist,
            )
        else:
            raise ValueError(key)
    if (
        sum(x["size"] for x in rows.values()) != comb(23, 11)
        or len(masks) != len(set(masks))
        or len(masks) != sum(x["reasons"][0] for x in rows.values())
    ):
        raise ArithmeticError("coverage")
    return rows, masks


def finish(output, masks):
    stats = Counter()
    inside = Counter()
    cases = []
    for m, line in zip(masks, output.splitlines(), strict=True):
        mask, axis, u, p, c, r, s, yes = map(int, line.split())
        if m != mask or yes:
            raise ArithmeticError(("possible shortening", m))
        stats.update(planes=p, third=c, tests=r, scans=s)
        inside[u] += 1
        cases.append((c, r, mask, axis, u))
    return dict(inside=inside, work=stats, heaviest=sorted(cases, reverse=True)[:5])


def survey(cap, times, inputs):
    sample_rows = None if cap else json.loads((inputs / "sample.json").read_text())
    out = {}
    seen = set()
    with TemporaryDirectory() as d:
        screen = build(d, "windows")
        fano = build(d, "fano")
        for name, h in hosts():
            begin = perf_counter()
            sig = orbit_signature(h)
            if sig in seen:
                raise ArithmeticError("repeated signature")
            seen.add(sig)
            data = encode(h)
            rows, masks = strata(check_output([screen, str(cap)], input=data, text=True), cap)
            if cap:
                result = finish(
                    check_output([fano], input=data + "".join(f"{m}\n" for m in masks), text=True),
                    masks,
                )
                out[name] = dict(strata=rows, masks=masks, fano=result)
            else:
                old = sample_rows[name]
                if old["masks"] != masks or any(
                    old["strata"][str(k)]["size"] != v["size"] for k, v in rows.items()
                ):
                    raise ArithmeticError("rank seven was not exhausted by sample")
                out[name] = dict(strata=rows, fano=old["fano"])
            times[name] = perf_counter() - begin
    return out


def sample(times, inputs):
    return survey(4096, times, inputs)


def run(times, inputs):
    return survey(0, times, inputs)
