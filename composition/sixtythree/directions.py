"""Cubic cycle sensors on individual coordinates and the one-face quotient."""

import subprocess
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from composition.sixtytwo.turns import ALL, linear

from ._write import emit


def components(directions):
    remaining = 0
    for v in directions:
        remaining |= v
    parts = []
    while remaining:
        x = (remaining & -remaining).bit_length() - 1
        word = []
        last = -1
        while remaining >> x & 1:
            remaining ^= 1 << x
            last = next(
                i for i, d in enumerate(directions) if i != last and (d >> x) & 1
            )
            word.append(last)
            x ^= 1 << last
        parts.append(word)
    return parts


def filled():
    # A null reading differs from zero by the filled square on 02.
    # All cubic sums vanish with the reference at that square.
    # Therefore the difference of the edge indicators is affine in each axis.
    flat = [[0, ALL, *linear(i)] for i in range(5)]
    # At zero the square has four vertices numbered 0,1,4,5.
    flat[0] = [x ^ 51 for x in flat[0]]
    flat[2] = [x ^ 51 for x in flat[2]]
    final = set(flat[-1])
    out = Counter()
    sample = {}
    for a in flat[0]:
        for b in flat[1]:
            for c in flat[2]:
                if a & b & c:
                    continue
                both = (a & b) | (b & c) | (a & c)
                for d in flat[3]:
                    if both & d:
                        continue
                    e = a ^ b ^ c ^ d
                    if e in final:
                        parts = components([a, b, c, d, e])
                        if len(parts) == 1:
                            n = len(parts[0])
                            out[n] += 1
                            sample.setdefault(n, parts[0])
    return {"counts": sorted(out.items()), "samples": sorted(sample.items())}


def physical():
    word = [0, 1, 0, 2, 1, 3, 2, 0, 3]
    # Start at a singleton, then alternate adjacent doubleton and singleton.
    x = 1
    vertices = []
    pairs = []
    for i in word[1:]:
        assert x not in vertices
        vertices.append(x)
        assert (x & ~(1 << i)).bit_count() == 1
        for j in range(i):
            if x >> j & 1:
                pairs.append([j, i])
        x ^= 1 << i
    assert x == 1 and len(pairs) == 4
    return {"vertices": vertices, "pairs": pairs}


def run():
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "cycles"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(exe),
            ],
            check=True,
        )
        lines = [
            list(map(int, l.split()))
            for l in subprocess.check_output([exe], text=True).splitlines()
        ]
    (cycles, partial, total, code, best), counts, surface, second, menus, *thin = lines
    assert best == 8 and counts[8] == 5 and code == 624
    examples = []
    for m, *edges in thin:
        (word,) = components(edges)
        assert m.bit_count() == 6
        examples.append(word)
    return {
        "simple": cycles,
        "before_closure": partial,
        "distinct": total,
        "representative": code,
        "success_by_price": counts,
        "six": examples,
        "face": filled(),
        "filled_search": {
            "counts": surface,
            "sample": second[-2],
            "minimum": second[-1],
            "menus": menus,
        },
        "physical": physical(),
    }


if __name__ == "__main__":
    emit(run)
