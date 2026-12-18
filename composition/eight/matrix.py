"""Ten-slot search. Finish the exceptional six-dimensional cuts in active spaces."""

import json
import subprocess
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory

from ..campaign7 import ARCHIVE
from ..geometry import basis, evaluate, outer, unfold
from ..planes import _coset, column_space
from ..seven.windows import SHAPE, TARGET, coefficients, companions, originals, support
from ..steering import flips


def hosts():
    saved = json.loads((ARCHIVE / "matrix.json").read_text())
    for name, h in originals():
        yield name, h
        for path in saved[name]["escaped"]:
            current = h
            for edit in path["path"]:
                v = list(current)
                for j, t in zip(edit["slots"], edit["terms"]):
                    v[j] = tuple(map(tuple, t))
                if not any(w == tuple(v) for _, w in flips(current)):
                    raise ArithmeticError("shear")
                current = tuple(v)
            yield name + "-" + str(path["seed"]), current


def buckets(cuts, m):
    descending = sorted(basis(cuts[m]), reverse=True)
    table = defaultdict(list)
    for x, y in product(column_space(cuts[(m + 1) % 3]), column_space(cuts[(m + 2) % 3])):
        point = outer(x, y, 9)
        table[_coset(point, descending)].append(point)
    return dict(table)


def fano(table, r=6):
    """First two occupied cosets by dimension, then the first outside their plane."""
    inside = table.get(0, [])
    d = len(basis(inside))
    weight = {k: len(basis(inside + block)) - d for k, block in table.items() if k}
    keys = sorted(weight, key=lambda k: (-weight[k], k))
    n = len(keys)
    pos = {x: i for i, x in enumerate(keys)}
    need = r + 3 - d
    stats = Counter()

    def rank(ks):
        return len(basis(inside + [v for k in ks for v in table.get(k, [])]))

    if d == r:
        return True, stats
    for i, a in enumerate(keys):
        if weight[a] == need - 2:
            return True, stats
        if 7 * weight[a] < need:
            break
        paired = None
        for j in range(i + 1, n):
            b = keys[j]
            ab = a ^ b
            if weight[a] + 6 * weight[b] < need:
                break
            if pos.get(ab, n) < j:
                continue
            base = (a, b, ab)
            total = weight[a] + weight[b] + weight.get(ab, 0)
            if total >= need - 1 and rank(base) == r + 2:
                return True, stats
            if total + 4 * weight[b] < need:
                continue
            # If four more singletons are necessary, c and a+c must both
            # occur. Build their incidence list once for this first class.
            if weight[b] == 1 and total + 4 == need:
                if paired is None:
                    paired = [j for j, x in enumerate(keys) if x ^ a in pos]
                candidates = paired
            else:
                candidates = range(j + 1, n)
            for k in candidates:
                if k <= j:
                    continue
                c = keys[k]
                if total + 4 * weight[c] < need:
                    break
                if c == ab:
                    continue
                stats["tried"] += 1
                ac, bc, abc = a ^ c, b ^ c, ab ^ c
                if min(pos.get(ac, n), pos.get(bc, n), pos.get(abc, n)) < k:
                    continue
                if (
                    total + weight[c] + weight.get(ac, 0) + weight.get(bc, 0) + weight.get(abc, 0)
                    < need
                ):
                    continue
                stats["rank_tests"] += 1
                if rank((*base, c, ac, bc, abc)) == r + 3:
                    return True, stats
    return False, dict(stats, inside=d, weights=Counter(weight.values()))


def finish(atoms, mask):
    cuts = unfold(SHAPE, evaluate(SHAPE, tuple(x for j, x in enumerate(atoms) if mask >> j & 1)))
    ranks = list(map(lambda c: len(basis(c)), cuts))
    if max(ranks) != 6:
        raise ArithmeticError(("unexpected cut", mask, ranks))
    options = {j: buckets(cuts, j) for j in range(3) if ranks[j] == 6}
    m = min(options, key=lambda j: len(basis(options[j].get(0, []))))
    yes, stats = fano(options[m])
    if yes:
        raise ArithmeticError(("possible shortening", mask))
    return dict(mask=mask, ranks=ranks, axis=m, **stats)


def encode(h):
    atoms = tuple(map(support, h))
    if len(h) != 23 or coefficients(SHAPE, h) != TARGET:
        raise ArithmeticError("host")
    if any(len(basis(companions(tuple(zip(*atoms)), m))) != 23 for m in range(3)):
        raise ArithmeticError("coordinates")
    return "\n".join(" ".join(map(str, row)) for row in atoms) + "\n"


def parse(h, output):
    results = []
    counts = []
    stats = None
    for line in output.splitlines():
        cmd, *numbers = line.split()
        row = list(map(int, numbers))
        if cmd == "count":
            counts.append(row)
        elif cmd == "catalogue":
            stats = dict(
                zip(
                    (
                        "rank_two",
                        "productive",
                        "planes",
                        "three_productive",
                        "one_short",
                        "completed",
                        "single_checks",
                    ),
                    row,
                    strict=True,
                )
            )
        elif cmd == "open":
            if row[0] != 6:
                raise ArithmeticError(("binary solution", row))
            results.append(finish(tuple(map(support, h)), row[1]))
        else:
            raise ValueError(cmd)
    if (
        stats is None
        or sum(n for r, j, n in counts) != comb(23, 10)
        or sum(n for r, j, n in counts if not j) != len(results)
    ):
        raise ArithmeticError("coverage")
    return dict(counts=counts, catalogue=stats, three_spaces=results)


def run():
    with TemporaryDirectory() as d:
        exe = Path(d) / "planes"
        subprocess.run(
            ["g++", "-std=c++17", "-O3", Path(__file__).with_name("planes.cpp"), "-o", exe],
            check=True,
        )

        def search(item):
            name, h = item
            return name, parse(h, subprocess.check_output([exe], text=True, input=encode(h)))

        with ThreadPoolExecutor(5) as pool:
            return dict(pool.map(search, hosts()))
