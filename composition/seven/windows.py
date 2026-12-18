"""Nine-product cuts and sign-checked local shear walks."""

import json
import random
import subprocess
from dataclasses import asdict
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory

from ..parsimony import HOSTS, stage_rows
from ..planes import PlaneStats
from ..six.matrix import (
    SHAPE,
    TARGET,
    basis,
    coefficients,
    companions,
    evaluate,
    minimum_recipes,
    support,
)
from ..steering import _canonical, flips


def originals():
    for name, s in json.loads(HOSTS.read_text()).items():
        h = tuple(zip(*map(stage_rows, s["original"])))
        if coefficients(SHAPE, h) != TARGET:
            raise ArithmeticError("host")
        yield name, h


def walk(host, seed):
    rng = random.Random(seed)
    start = set(map(_canonical, host))

    def diff(t):
        return 23 - len(start.intersection(map(_canonical, t)))

    steps = []
    h = host
    for _ in range(15):
        links = list(flips(h))
        if not links:
            break
        rng.shuffle(links)
        slots, h = max(links, key=lambda x: diff(x[1]))
        if coefficients(SHAPE, h) != TARGET:
            raise ArithmeticError("move")
        steps.append(dict(slots=slots, terms=[h[j] for j in slots], changed=diff(h)))
        if diff(h) >= 10:
            break
    return h, steps


def screen(exe, host, k=9):
    atoms = tuple(map(support, host))
    cols = tuple(zip(*atoms))
    if len(host) != 23 or any(len(basis(companions(cols, m))) != 23 for m in range(3)):
        raise ValueError("dependent companions")
    data = str(k) + "\n" + "\n".join(" ".join(map(str, row)) for row in atoms) + "\n"
    out = subprocess.check_output([exe], input=data, text=True)
    stats = PlaneStats()
    counts = []
    masks = []
    for line in out.splitlines():
        if line.startswith("count"):
            counts.append(tuple(map(int, line.split()[1:])))
        elif line.startswith("open"):
            mask = int(line.split()[1])
            masks.append(mask)
            tensor = evaluate(SHAPE, tuple(a for i, a in enumerate(atoms) if mask >> i & 1))
            recipe = next(minimum_recipes(SHAPE, tensor, k - 1, stats), None)
            if recipe is not None:
                raise ArithmeticError(("short binary solution", mask, recipe))
    if sum(c for r, j, c in counts) != comb(23, k) or sum(c for r, j, c in counts if not j) != len(
        masks
    ):
        raise ArithmeticError("coverage")
    return dict(counts=counts, extensions=masks, stats=asdict(stats))


def run():
    report = {}
    with TemporaryDirectory() as d:
        exe = Path(d) / "screen"
        subprocess.run(
            ["g++", "-std=c++17", "-O3", Path(__file__).with_suffix(".cpp"), "-o", exe], check=True
        )
        for name, h in originals():
            row = dict(original=screen(exe, h), changed=[], escaped=[])
            seen = set()
            for seed in range(6):
                endpoint, steps = walk(h, seed)
                delta = steps[-1]["changed"] if steps else 0
                row["changed"].append(delta)
                key = frozenset(map(_canonical, endpoint))
                if delta >= 9 and key not in seen:
                    seen.add(key)
                    row["escaped"].append(dict(seed=seed, path=steps, result=screen(exe, endpoint)))
            report[name] = row
    return report
