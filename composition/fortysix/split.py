"""Recompress locally after two exchanges on the shared three-test family."""

from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..twentyeight.double import exchange, freeze, tensor
from .common import get, past


def run(times, inputs):
    seeds = [
        freeze([(t & 511, t >> 9 & 511, t >> 18) for t in s])
        for s in get("large")["short"]["19"]
    ]
    i, a, v, _, (_, _, T) = next(r for r in past(44, "lift") if r[:2] == [19, 0])
    tests = next(q[5] for q in get("duals") if q[:2] == [19, 0])
    assert v == 16
    M = 0
    for x, y, z in T:
        if x & v:
            M ^= sum(z << (9 * j) for j in range(9) if y >> j & 1)
    q = freeze([(x & ~v, y, z) for x, y, z in T if x & ~v])
    large = [q]
    seen = {q}
    for r in large:
        for _, w in exchange(r):
            t = freeze(w)
            if t not in seen:
                seen.add(t)
                large.append(t)
        if len(large) >= 128:
            break
    seeds += large[:128]
    data = [z for x in [M, *tests] for z in divmod(x, 1 << 64)]
    for s in seeds:
        assert tensor(s) == tensor(q)
        data += [len(s)] + [x for t in s for x in t]
    with TemporaryDirectory() as d:
        exe = Path(d) / "moves"
        check_call(
            [
                "g++",
                "-O3",
                "-march=native",
                "-std=c++20",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ]
        )
        out = check_output([exe], input=" ".join(map(str, data)), text=True)
    records = []
    examples = []
    for j, (s, line) in enumerate(zip(seeds, out.splitlines(), strict=True)):
        r = list(map(int, line.split()))
        records.append([len(s), *r[:7]])
        if r[4]:
            z = freeze([r[k : k + 3] for k in range(18, len(r), 3)])
            assert tensor(z) == tensor(s)
            examples.append([j, s, r[7:18], z])
    return dict(
        records=records,
        examples=examples,
        totals=[
            list(map(sum, zip(*(r[1:] for r in records if r[0] == m))))
            for m in (13, 14)
        ],
    )
