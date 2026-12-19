"""Third ordered Walsh output, with parity decoding and exact move trees."""

from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path
from random import Random
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..eighteen import trees as v
from ..nine.matrix import build
from ..seven.trees import label, p, shapes
from ..six.steiner import normalize


def cases():
    rng = Random(1916)
    for h, x, m in v.cases():
        y = rng.choice([z for z in range(1, 32768) if (x ^ z).bit_count() == 8])
        yield h, x, y, label(shapes(16)[h])


def solve(panel, mode, explicit=False):
    with TemporaryDirectory() as d:
        exe = build(d, "trees", Path(__file__).parent)

        def work(chunk):
            raw = "".join(
                " ".join(
                    map(
                        str,
                        [len(tree), x, y, *tree]
                        if explicit
                        else [mode, x, y, *p.clades(tree)[:-1]],
                    )
                )
                + "\n"
                for h, x, y, tree in chunk
            )
            return [
                list(map(int, line.split()))
                for line in check_output([exe], input=raw, text=True).splitlines()
            ]

        with ThreadPoolExecutor(5) as pool:
            return sum(pool.map(work, [panel[k : k + 8] for k in range(0, len(panel), 8)]), [])


def encode(x, y, z):
    # Normalize relative to p. One parity in each octet, plus complement.
    out = []
    flip = ((x ^ z) >> 15) & 1
    for bit in (0, 1):
        ids = [i for i in range(16) if ((x ^ y) >> i & 1) == bit]
        out.extend(((x ^ z) >> k & 1) ^ flip for k in ids if k != 15 and k != ids[0])
    return sum(v << i for i, v in enumerate(out))


def decode(x, y, code):
    w = 0
    for bit in (0, 1):
        ids = [i for i in range(16) if ((x ^ y) >> i & 1) == bit]
        count = 0
        for k in ids[1:]:
            if k != 15:
                count += code & 1
                w |= (code & 1) << k
                code >>= 1
        w |= (count % 2) << ids[0]
    if code or w.bit_count() != 8 or (x ^ y ^ w).bit_count() != 8:
        raise ValueError("invalid code")
    return normalize(16, x ^ w)


def verify(tree, targets, edges):
    seen = {0}
    left = list(map(tuple, edges))
    clades = p.clades(tree)[:-1]
    while left:
        for i, j in left:
            if (i in seen) != (j in seen):
                break
        else:
            raise ArithmeticError("not a tree")
        if not any((i & m in (0, m)) and normalize(16, i ^ m) == j for m in clades):
            raise ArithmeticError("illegal move")
        seen.update((i, j))
        left.remove((i, j))
    if not set(targets) <= seen:
        raise ArithmeticError("terminals")


def run(times, inputs):
    panel = list(cases())
    logs = []
    diffs = [set(), set()]
    for idx, ((h, x, y, t), data) in enumerate(zip(panel, solve(panel, 0), strict=True)):
        shared, *rest = data
        groups = defaultdict(list)
        for i in range(0, 9800, 4):
            z, d, a, c = rest[i : i + 4]
            if decode(x, y, encode(x, y, z)) != z:
                raise ArithmeticError("codec")
            groups[d, a].append((z, c))
        z, *pairs = rest[9800:]
        edges = list(zip(pairs[::2], pairs[1::2], strict=True))
        verify(t, (x, y, z), edges)
        pairs = unequal = 0
        for group in groups.values():
            for (a, b), (c, d) in combinations(group, 2):
                pairs += 1
                unequal += b != d
                diffs[int(idx >= 8)].add(a ^ c)
        if shared:
            raise ArithmeticError("common optimum")
        logs.append(
            dict(
                shape=h,
                first=x,
                second=y,
                classes=len(groups),
                pairs=pairs,
                unequal=unequal,
                shared=shared,
                maximum=max(map(len, groups.values())),
                third=z,
                edges=edges,
            )
        )
    fitted = v.fixed(sorted(diffs[0]))
    return dict(
        records=logs,
        fitted=fitted,
        held_out=v.fixed(sorted(diffs[1])),
        missed_differences=sum(not d & sum(1 << j for j in fitted) for d in diffs[1]),
        bits=13,
    )
