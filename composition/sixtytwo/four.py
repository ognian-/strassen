"""Vulnerable four-sets and their repairs on the signed ADVANCED installation."""

import subprocess
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory

from composition.sixtyone.triples import ADVANCED, PANEL, checks

from ._write import emit


def indices(h):
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "four"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++17",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(exe),
            ],
            check=True,
        )
        s = str(len(h)) + "\n" + "\n".join(" ".join(map(str, row)) for row in h) + "\n"
        bad = subprocess.check_output([exe], input=s, text=True)
    return [tuple(map(int, s.split())) for s in bad.splitlines()]


def read():
    old = PANEL[1] + " o0135"
    h, m = checks(ADVANCED, old)
    return old, h, m


def obligations(h, bad):
    from itertools import product

    import numpy as np

    from composition.sixtyone.triples import ROLES, STATES, base, jones

    o, _, l, _ = base(ADVANCED)
    words = ["o" + w for w in STATES] + ROLES
    assert 561 * max(map(abs, l)) < 2**62
    r = np.array(o.col_join(jones(ROLES)).tolist(), dtype=np.int64) @ np.array(
        l.tolist(), dtype=np.int64
    )
    total = 0
    cuts = [0] * len(words)
    for p in (2, 3, 5):
        incidence = []
        for *t, g in bad:
            assert g in (2, 3, 4, 5)
            if g % p:
                continue

            def satisfies(v, t=t, p=p):
                return all(sum(row[i] * a for i, a in zip(t, v)) % p == 0 for row in h)

            if p == 2:
                v = (1, 1, 1, 1)
                assert satisfies(v)
            else:
                solutions = [
                    (1,) + w
                    for w in product(range(1, p), repeat=3)
                    if satisfies((1,) + w)
                ]
                assert len(solutions) == 1
                v = solutions[0]
            line = [0] * 72
            for i, a in zip(t, v):
                if i < 72:
                    line[i] = a
            incidence.append(line)
        meets = (
            (r % p).astype(np.int16) @ np.array(incidence, dtype=np.int16).T
        ) % p != 0
        packed = np.packbits(meets, axis=1, bitorder="little")
        for i, b in enumerate(packed):
            cuts[i] |= int.from_bytes(b.tobytes(), "little") << total
        total += len(incidence)
    assert total == len(bad)
    return dict(zip(words, cuts, strict=True)), r


def cover(cuts, n):
    choices = []
    rest = (1 << n) - 1
    while rest:
        w = max(cuts, key=lambda w, rest=rest: (cuts[w] & rest).bit_count())
        assert rest & cuts[w]
        rest &= ~cuts[w]
        choices.append((w, rest.bit_count()))
    return choices


def multiplicity(h):
    cols = [sum((x & 1) << j for j, x in enumerate(v)) for v in zip(*h, strict=True)]
    assert len(set(cols)) == len(cols)
    counts = Counter(a ^ b for a, b in combinations(cols, 2))
    peak = max(counts.values())
    key = min(x for x in counts if counts[x] == peak)
    return [
        [i, j] for i, j in combinations(range(len(cols)), 2) if cols[i] ^ cols[j] == key
    ]


def run():
    old, h, m = read()
    bad = indices(h)
    cuts, r = obligations(h, bad)
    sets = cover(cuts, len(bad))
    binary = sum(1 for *_, g in bad if not g % 2)
    assert binary == sum(1 for *_, g in bad if g in [2, 4])
    ids = [list(cuts).index(w) for w, _ in sets]
    peak = max(int(abs(r[ids, :]).max()), max(abs(j) for row in h for j in row))
    n = 81 + len(sets)
    return {
        "old": old,
        "histogram": sorted(Counter(g for *_, g in bad).items()),
        "binary_cover": cover(cuts, binary),
        "integer_cover": sets,
        "multiplicity": multiplicity(h),
        "tested": comb(81, 4),
        "n": n,
        "section": m,
        "peak": peak,
        "height": 2 * m + 13824 * m * comb(n - 71, 3) * peak**6,
    }


if __name__ == "__main__":
    emit(run)
