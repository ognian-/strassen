"""Transfer only verified binary exclusions, preserving a labelled inverse."""

import json
from collections import Counter
from itertools import permutations

from ..geometry import basis, span
from ..thirteen.matrix import encode, variants


def codes(terms):
    # A row code on the ordered slots records every linear relation on that leg.
    return [
        set(span(basis([sum(((x >> j) & 1) << i for i, x in enumerate(leg)) for j in range(9)])))
        for leg in zip(*terms)
    ]


def profile(code):
    return sorted(Counter(v.bit_count() for v in code).items())


def match(a, b):
    def names(reps):
        return [[tuple(profile(v for v in c if v >> i & 1)) for c in reps] for i in range(15)]

    source = names(a)
    for perm in permutations(range(3)):
        target = [b[i] for i in perm]
        if list(map(profile, a)) != list(map(profile, target)):
            continue
        options = names(target)
        rows = [[j for j, t in enumerate(options) if t == s] for s in source]
        order = sorted(range(15), key=lambda i: len(rows[i]))
        path = [-1] * 15

        def visit(k, left):
            if k == 15:
                return path.copy()
            i = order[k]
            src = sum(1 << j for j in order[: k + 1])
            for dest in rows[i]:
                if not left >> dest & 1:
                    continue
                rem = left ^ (1 << dest)
                path[i] = dest

                def move(z):
                    return sum(1 << path[j] for j in order[: k + 1] if z >> j & 1)

                if all(
                    {move(x) for x in c if x & ~src == 0} == {y for y in d if not y & rem}
                    for c, d in zip(a, target)
                ):
                    hit = visit(k + 1, rem)
                    if hit:
                        return hit

        if all(rows):
            result = visit(0, 32767)
            if result:
                return perm, result


def run(times, inputs):
    auto = json.loads((inputs / "automatic.json").read_text())
    hard = json.loads((inputs / "uncapped.json").read_text())
    tables = {}
    for name, h in variants():
        terms = [list(map(int, l.split())) for l in encode(h).splitlines()]
        for m, d, *_ in auto[name]:
            if d:
                tables[name, m] = codes([x for i, x in enumerate(terms) if m >> i & 1])
    keys = {k: sorted(map(profile, v)) for k, v in tables.items()}
    result = []
    for (k, m), target in tables.items():
        if hard[k][:2] == [m, 1]:
            continue
        for h, (n, why, *_) in hard.items():
            if not why or keys[h, n] != keys[k, m]:
                continue
            hit = match(tables[h, n], target)
            if hit:
                perm, path = hit
                for i, c in enumerate(tables[h, n]):
                    assert {
                        sum(1 << v for j, v in enumerate(path) if x >> j & 1) for x in c
                    } == target[perm[i]]
                result.append([h, n, k, m, perm, path])
                break
    return result
