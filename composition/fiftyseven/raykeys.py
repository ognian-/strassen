"""What do exact odd moments, or just their signs, determine?"""

from collections import Counter, defaultdict
from math import gcd

from ..fiftysix import rayorders as r
from ..fortyseven.common import past


def series(w, step=7):
    n = 4 * len(w) + 1
    assert gcd(step, n) == 1
    E = r.energy(w)
    return [E[(step * i + 4) % n] - E[(step * i + 3) % n] for i in range(n)]


def antisym(a):
    indices = {abs(i) for i in a if i}
    return sorted(
        (i, a.get(i, 0) - a.get(-i, 0)) for i in indices if a.get(i, 0) != a.get(-i, 0)
    )


def moments(D, h=4):
    return [sum(c * i**d for i, c in D) for d in range(1, 2 * h, 2)]


def entries():
    old = past(56, "rayorders")
    for n, rows in old["cases"]:
        for w, _, _, components in rows:
            for j, (total, cls, local) in enumerate(components):
                a = r.trace(r.sequence(w, j))
                D = antisym(a)
                M = moments(D)
                assert r.local(a) == local
                near = next((r.sign(v) for v in M if v), 0)
                end = r.sign(D[-1][1]) if D else 0
                assert [near, end] == cls[1:3]
                yield [w, j, M, [near, end], local]


def collate(data, keys, observer):
    groups = defaultdict(dict)
    for w, j, M, ends, local in data:
        k = (len(w), j, *keys(M))
        result = observer(ends, local)
        groups[k].setdefault(result, [w, j, M, ends, local])
    clashes = [list(g.values()) for k, g in sorted(groups.items()) if len(g) >= 2]
    return [
        len(groups),
        len(clashes),
        Counter(len(g) for g in groups.values()),
        clashes[:1],
    ]


def tally(R):
    answers = {}
    for name, key in (
        ("signs", lambda M: map(r.sign, M[1:3])),
        ("third", lambda M: M[1:2]),
        ("fifth", lambda M: M[1:3]),
        ("withfirst", lambda M: M[:3]),
        ("seventh", lambda M: M),
    ):
        answers[name] = {
            name1: collate(R, key, response)
            for name1, response in (
                ("reversal", lambda e, l: e[0] != e[1]),
                ("before_two", lambda e, l: e[0] != l[-3]),
                ("common", lambda e, l: l[-3]),
                ("actual", lambda e, l: l[-2]),
                ("primitive", lambda e, l: l[-1]),
                ("content", lambda e, l: tuple(l[2:4])),
            )
        }
    return answers


def run(times, inputs):
    data = list(entries())
    return {
        "single": tally([x for x in data if len(x[0]) < 12]),
        "components": tally([x for x in data if len(x[0]) == 12]),
        "first": tally(data[:7]),
        "data": data,
    }
