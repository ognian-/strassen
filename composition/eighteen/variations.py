"""Realize independent private charges at fixed failure sets."""

from string import ascii_lowercase
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from ..nine.matrix import build
from .profiles import j, rows, vector


def elimination(exe, table):
    data = [str(len(table))]
    for row in table.values():
        data.append(" ".join([str(len(row)), *(f"{k} {x}" for k, x in row.items())]))
    return tuple(map(int, check_output([exe], input="\n".join(data) + "\n", text=True).split()))


def quotient(row, moves):
    # At each T ignore movable singleton prices. Anchor at an immovable label.
    out = {}
    for t in {k // 16 for k in row}:
        fixed = t & ~moves[t]
        if not fixed:
            continue
        ref = row.get(t * 16 + fixed.bit_length() - 1, 0)
        for i in j.indices(fixed):
            v = row.get(t * 16 + i, 0) - ref
            if v:
                out[t * 16 + i] = v
    return out


def expand(g, roots, groups, cal, panel, movable, table):
    candidates = {}
    for f, q in panel.items():
        d = dict(zip(ascii_lowercase, q))
        if f & 1024 and not f & 16:
            v = dict(d, o=d["o"] + 2**2048)
            candidates[f | 16, "both"] = tuple(v.values())
        for letter in "exm":
            k = g.nodes.index(("load", letter))
            support = sum(1 << i for i, t in enumerate(roots) if g.support[t] >> k & 1)
            if not support & ~f:
                v = dict(d)
                v[letter] += 2**2048
                candidates[f, letter] = tuple(v.values())
    projected = dict(table)
    keys = list(candidates)
    for start in range(0, len(keys), 128):
        current = keys[start : start + 128]
        qs = [candidates[k] for k in current]
        masks, _, _ = j.t.compile_batch(g, roots, qs)
        if j.failures(masks, len(qs)) != [f for f, label in current]:
            raise ArithmeticError("mask")
        cost, _ = j.e.charge(g, [dict(zip(ascii_lowercase, q)) for q in qs], cal)
        for key, z in zip(current, cost):
            projected[key] = quotient(
                vector(key[0], {u: sum(z[i] for i in ids) for u, ids in groups.items()}), movable
            )
    return projected


def run(times, inputs):
    panel = rows()
    g, roots, _ = j.p.graph()
    cal = j.calibration()
    # Select one input per singleton owner, first in alphabet order.
    letters = {}
    for k, (op, name, *_) in enumerate(g.nodes):
        if op != "load" or not isinstance(name, str):
            continue
        mask = sum(1 << i for i, t in enumerate(roots) if g.support[t] >> k & 1)
        if mask.bit_count() == 1:
            letters.setdefault(mask, name)
    tables = {"width": {}, "calibrated": {}}
    moves = {k: {} for k in tables}
    changes = 0
    for start in range(0, len(panel), 128):
        masks = list(panel)[start : start + 128]
        qs = [panel[f] for f in masks]
        for f in masks:
            d = dict(zip(ascii_lowercase, panel[f]))
            for bit, name in letters.items():
                if f & bit:
                    d[name] += 2**2048
                    changes += 1
            qs.append(tuple(d.values()))
        flags, w, width = j.t.compile_batch(g, roots, qs)
        if j.failures(flags, len(qs)) != masks * 2:
            raise ArithmeticError("changed failures")
        cost, _ = j.e.charge(g, [dict(zip(ascii_lowercase, q)) for q in qs], cal)
        groups = j.grouped(w)
        for mode, charges in zip(tables, (width, cost)):
            for f, base, altered in zip(masks, charges, charges[len(masks) :]):
                prices = {u: sum(base[i] for i in ids) for u, ids in groups.items()}
                diff = [u for u, ids in groups.items() if prices[u] != sum(altered[i] for i in ids)]
                if any(u not in letters or not f & u for u in diff):
                    raise ArithmeticError("nonprivate")
                moves[mode][f] = sum(diff)
                tables[mode][f] = vector(f, prices)
    result = {}
    for mode, t in tables.items():
        movable = moves[mode]
        forced = sum(min(v.bit_count(), f.bit_count() - 1) for f, v in movable.items())
        residual = {f: quotient(row, movable) for f, row in t.items()}
        with TemporaryDirectory() as d:
            rank, width = elimination(build(d, "rank", Path(__file__).parent), residual)
        result[mode] = dict(
            nonzero=sum(v.bit_count() for v in movable.values()),
            private=forced,
            columns=width,
            residual=rank,
            lower=forced + rank,
        )
        if mode == "calibrated":
            expanded = expand(g, roots, groups, cal, panel, movable, residual)
            with TemporaryDirectory() as d:
                rank, width = elimination(build(d, "rank", Path(__file__).parent), expanded)
            result[mode]["expanded"] = [len(expanded), rank, forced + rank]
    return dict(letters=letters, changes=changes, results=result)
