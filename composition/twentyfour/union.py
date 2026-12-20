"""Finite continuation machines on fourteen slots and a four-position ideal."""

import json
from collections import Counter
from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from zlib import decompress

from ..campaign23 import ARCHIVE
from ..nine.matrix import build
from .harmonics import slots, tables


def minimize(states, answers, transitions):
    def group(obs):
        classes = {}
        return {s: classes.setdefault(obs[s], len(classes)) for s in states}

    current = group(answers)
    sizes = [len(set(current.values()))]
    while True:
        other = group({s: (current[s], tuple(current[t] for t in transitions[s])) for s in states})
        if current == other:
            return sizes
        current = other
        sizes.append(len(set(current.values())))


def star():
    old = json.loads((ARCHIVE / "wires.json").read_text())["search"]["winner"][0]
    cells = old["cells"]
    masks = [sum(1 << j for j in v) for v, *_ in old["ideals"]]
    if len(set(masks)) != 167:
        raise ArithmeticError("ideals")
    states = list(product(masks, (0, 1)))
    controls = []
    readings = {}
    for m, z in states:
        # Alias the fourth logical arm to the third, keeping position four
        # on its zero side. Charge each physical support only once.
        cells_used = sorted(
            {(j & 3) | (4 if j & 12 else 0) if z else j for j in range(16) if m >> j & 1}
        )
        demand, capacity = [sum(cells[i][k] for i in cells_used) for k in (0, 1)]
        price = (demand + capacity - 1) // capacity
        excess = demand - 2 * capacity
        readings[m, z] = (
            price,
            excess,
            (demand, capacity),
            tuple((i, cells[i][0] - 2 * cells[i][1]) for i in cells_used),
        )
        if not z and [price, demand, capacity] != old["ideals"][masks.index(m)][2:]:
            raise ArithmeticError("star")
        if price > 2:
            controls.append([m, z, price, demand, capacity, excess])
    records = []
    for clear in (0, 1):
        up = [sum(1 << k for k in range(16) if k & j == k) for j in range(1, 16)]
        down = [sum(1 << k for k in range(16) if k & j == j) for j in range(1, 16)]
        edges = {}
        for m, z in states:
            edge = [(m | q, z) for q in up]
            if clear:
                edge.extend((m & ~q, z) for q in down)
            edges[m, z] = edge + [(m, 0), (m, 1)]
        records.append(
            [minimize(states, {s: readings[s][k] for s in states}, edges) for k in range(4)]
        )
    return dict(control=controls, states=len(states), counts=records)


def run(times, inputs):
    started = perf_counter()
    data = json.loads((inputs / "harmonics.json").read_text())
    freq = Counter(data["profile"])
    ranks = [(w, decompress(bytes.fromhex(r))) for w, r in data["ranks"]]
    assert len(freq) == len(ranks) == 12
    args = [str(len(data["menus"])), " ".join(str(freq[i]) for i in range(len(ranks)))]
    for w, r in ranks:
        args.append(str(w))
        args.append(" ".join(map(str, r)))
    for j, m in enumerate(data["menus"]):
        args.append(" ".join(map(str, m)))
        for panel in data["readings"]:
            for z in (0, 1):
                for i in panel[2 * j + z]:
                    support = {t for t, a, b in data["spectra"][i]["difference"]}
                    args.append(str(int(4369 in support) + 2 * int(8465 in support)))
    with TemporaryDirectory(prefix="xxiv-digits-") as tmp:
        result = check_output(
            [build(tmp, "union", Path(__file__).parent)], input="\n".join(args).encode()
        )
    times["solve"] = perf_counter() - started
    started = perf_counter()
    rows = []
    cache = {}
    for entry in result.decode().splitlines():
        label, *fields = entry.split()
        numbers = list(map(int, fields))
        if label == "work":
            edges = numbers[0]
            continue
        if label != "menu":
            raise ArithmeticError("output")
        rec = {
            k: numbers[4 * i : 4 * i + 4]
            for i, k in enumerate(
                ("error", "actual", "ties", "left", "rank", "retained", "labels", "collapse")
            )
        }
        rec["address"] = numbers[32:38]
        low, high, forced, keep, colors, size, *more = numbers[38:]
        k = more[size]
        rec["common"] = dict(
            lower=low,
            upper=high,
            forced=forced,
            keep=keep,
            colors=colors,
            parts=more[:size],
            clique=more[size + 1 : size + k + 1],
            graph=more[size + k + 1 : size + k + 13],
        )
        rec["separation"] = more[size + k + 13 :]
        if rec["separation"]:
            j, d, c, a, x, y, b, u, v = rec["separation"]
            if (j // 2, d) not in cache:
                cache[j // 2, d] = tables(*ranks[j // 2], d)[0]
            reading = cache[j // 2, d]
            index = slots(data["menus"][len(rows)], j % 2)
            if [x, y, u, v] != [reading[index[m | t]] for m in (a, b) for t in (4096, 8192)] or (
                abs(x) - abs(y)
            ) * (abs(u) - abs(v)) >= 0:
                raise ArithmeticError("rank control")
        rows.append(rec)
    if len(rows) != 24:
        raise ArithmeticError("menu")
    ideal = star()
    times["verify"] = perf_counter() - started
    return dict(work=edges, menus=rows, star=ideal)
