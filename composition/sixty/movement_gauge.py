"""Last informative phase and exact switch prices at the eight physical links."""

import json
from argparse import ArgumentParser
from functools import cache
from itertools import pairwise
from pathlib import Path
from subprocess import check_output

from ..fiftyseven.rightsets import read


def history():
    cuts = read("jacobi", 59)["eight"]["cuts"]
    out = []
    for h, v in enumerate(cuts):
        a, b = [sum(p[t] == 0 for p in v) for t in (0, 1)]
        assert a == 1 and b == h
        for i in range(8):
            for s in (1, -1):
                row = [r for j in range(8) for r in v[(i + s * j) % 8]]
                out.append([h, row[::2].index(0), *row])
    return out


def verify(table, field, cap, d, policy):
    # Recompute normalized updates for every actual row and allowed answer.
    choices = {(a, b, tuple(z)): q for a, b, q, *z in policy}
    bylabel = {row[field] for row in table}
    masks = [
        sum(1 << j for j, row in enumerate(table) if row[field] == h) for h in bylabel
    ]
    zeros = [
        sum(1 << j for j, row in enumerate(table) if row[q + 2] == 0) for q in range(16)
    ]

    @cache
    def step(p, q, y):
        return sum(
            1 << j
            for j, row in enumerate(table)
            if p == 16 or row[p + 2] * y % 17 == row[q + 2]
        )

    @cache
    def shift(a, offset):
        return sum(
            1 << (16 * h + 2 * ((i + s * offset) % 8) + t)
            for h in range(2)
            for i in range(8)
            for t, s in enumerate((1, -1))
            if (a >> (16 * h + 2 * i + t)) & 1
        )

    seen = set()

    def descend(n, p, z):
        if any(z[0] & ~mask == 0 for mask in masks):
            return
        assert n
        if p < 16 and p >= 2:
            z = tuple(shift(a, p // 2) for a in z)
            p %= 2
        key = n, p, z
        if key in seen:
            return
        seen.add(key)
        q = choices[key]
        descend(n - 1, p, tuple(a & zeros[q] for a in z[:-1]))
        for y in range(1, 17 if p < 16 else 2):
            m = step(p, q, y)
            t = tuple((z[i + 1] | (z[i] & m)) & ~zeros[q] for i in range(n))
            descend(n - 1, q, t)

    descend(d, 16, tuple(0xFFFFFFFF if i <= cap else 0 for i in range(d + 1)))
    assert seen == set(choices) and len(choices) == len(policy)
    return len(seen)


def fixed(table, f, w, s=2):
    for i, a in enumerate(table):
        for b in table[:i]:
            if a[f] == b[f]:
                continue
            if any(bool(a[j + 2]) != bool(b[j + 2]) for j in w):
                continue
            ratios = [a[j + 2] * pow(b[j + 2], -1, 17) % 17 for j in w if a[j + 2]]
            assert sum(x != y for x, y in pairwise(ratios)) > 2 * s


def run(exe, index):
    table = history()
    body = "".join(" ".join(map(str, row)) + "\n" for row in table)

    def ask(f, s, d):
        return check_output(
            [exe, str(f), str(s), str(d)], text=True, input=body
        ).splitlines()

    cases = [
        [(0, 0, 3), (0, 1, 4), (1, 0, 3), (1, 1, 4), (0, 2, 6), (1, 2, 5), (0, 3, 7)],
        [(1, 3, 6)],
        [],
    ][index]
    out = []
    for f, s, d in cases:
        for a in [d - 1, d]:
            head, *rows = ask(f, s, a)
            record = list(map(int, head.split()))
            assert (record[3] >= 0) == (a == d)
            tree = [list(map(int, k.split()[1:])) for k in rows]
            assert bool(tree) == (a == d)
            out.append([record, tree])
    if index == 2:
        for f, d in [(0, 7), (1, 6)]:
            (head,) = ask(f, 4, d)
            record = list(map(int, head.split()))
            assert record[3] == -1
            out.append([record, []])
    tape = []
    if index == 0:
        for f, t in [(0, 7), (1, 6)]:
            for d in [t - 1, t]:
                (line,) = ask(f, -2, d)
                z = list(map(int, line.split()[1:]))
                assert z[4] == (t == d)
                if z[4]:
                    fixed(table, f, z[5:])
                tape.append(z)
    return {"adaptive": out, "fixed": tape}


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--bin", required=True)
    p.add_argument("--index", required=True, type=int, choices=range(3))
    a = p.parse_args()
    Path(a.out).write_text(
        json.dumps(run(a.bin, a.index), sort_keys=True, separators=(",", ":")) + "\n"
    )
