"""One common hidden term, with all signed splits and both opening orders."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven._outstock import combine
from .choicesbase import emit
from .choicesstock import alphabet, data, fringe, params, s


def catalogue():
    (I, P, T), _, S, _ = params()
    P = set(P)
    B = set(I) | P | S | {t for r in T for t in r[1:]}
    active = sorted(B - P)
    # Sole algebraic way to create a debt on B minus S using B operands.
    tail = [
        (x, y, u)
        for x, y in combinations(active, 2)
        if (u := combine(x, y, 1)) in B - S
    ]
    assert tail == [(71454, 2162974, 2164254)]
    last = set(tail[0])
    assert not last.intersection(I)
    assert [(i, r) for i, r in enumerate(T) if last.intersection(r[1:])] == [
        (13, [1, 2164243, 2164254, 2164269]),
        (14, [1, 2164254, 2162974, 71454]),
        (15, [1, 71454, 71443, 2168621]),
    ]
    F = [w for v in fringe(S).values() for w in v] + [
        w for v in alphabet()[1] for w in v
    ]
    assert [z for z in F if last.intersection(z)] == tail
    col = defaultdict(list)
    for r in sorted(B):
        col[s.column(r)].append(r)
    stops = defaultdict(int)
    for j, t in enumerate(T):
        for r in s.sides(t)[1]:
            stops[s.column(r)] |= 1 << j
    cuts = defaultdict(list)
    for i, j in combinations(range(len(s.F)), 2):
        k = s.FI.get(tuple(x + y for x, y in zip(s.F[i], s.F[j], strict=True)))
        if k is not None:
            cuts[k].append((i, j))

    def split(u):
        for i in range(3):

            def ch(z, i=i):
                return (
                    (u & ((s.NEG - 1) ^ (127 << (7 * i))))
                    | ((z % 81) << (7 * i))
                    | ((z // 81) * s.NEG)
                )

            for a, b in cuts[s.factor(u, i) + 81 * (u >> 21)]:
                x, y = sorted((ch(a), ch(b)))
                if not {x, y} & P:
                    yield x, y, u

    def tag(c):
        x, y, z = [t if t in B else -1 for t in c]
        return min(x, y), max(x, y), z

    @cache
    def block(G):
        mask = 0
        terms = []
        for t in G:
            c = s.column(t)
            terms.extend(col.get(c, ()))
            mask |= stops.get(c, 0)
        return mask, tuple(sorted(set(terms)))

    def children(e):
        x, y, z = e
        if z not in B:
            assert x in B and y in B
            for f in split(z):
                if f != e:
                    yield z, f
        for a, b in [(x, y), (y, x)]:
            if a not in B:
                for t in active:
                    u = combine(a, t, 1)
                    if u is None or t == b or (b not in B and u == b):
                        continue
                    yield a, (min(a, t), max(a, t), u)

    msg, tags = data()
    index = defaultdict(list)
    for i, (*v, q) in enumerate(sorted(tags), 311):
        index[tuple(v)].append((q, i))
    letters = Counter()
    for e in F:
        first = frozenset(e) - B
        m, q = block(first)
        _, parent = min(
            ((v, i) for v, i in index[(*tag(e), m)] if set(v) <= set(q)),
            key=lambda t: (len(t[0]), t[0]),
        )
        for r, f in children(e):
            second = frozenset(f) - B
            assert first & second == {r} and e != f and ((e[2] == r) == (f[2] == r))
            sign = 1 if e[2] == r else -1
            g = first | second
            letters[
                parent,
                *tag(f),
                sign,
                int(len(first) > 1),
                int(len(second) > 1),
                block(g - {r}),
                block(g),
            ] += 1

    # Keep one representative for each visible ordered pair of roles and
    # the two blocker sets. Any collision between hidden names can only help
    # the exclusion if retained. We omit it.
    def flatten(item):
        *tag, x, y = item
        return (*tag, x[0], len(x[1]), *x[1], y[0], len(y[1]), *y[1])

    msg += (
        str(len(letters))
        + "\n"
        + "".join(" ".join(map(str, flatten(k))) + "\n" for k in sorted(letters))
    )
    counts = Counter()
    for (_, x, y, z, sign, outer, inner, _, _), v in letters.items():
        counts[sign, outer, inner] += v
    return msg, [
        len(B),
        len(tags),
        len(F),
        len(letters),
        sum(letters.values()),
        [[*k, t] for k, t in sorted(counts.items())],
    ]


def run():
    data, counts = catalogue()
    with TemporaryDirectory() as d:
        prog = Path(d) / "stock"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                str(Path(__file__).with_name("choicesstock.cpp")),
                "-o",
                str(prog),
            ]
        )
        raw = check_output([str(prog), "2200000", "64", "3"], input=data, text=True)
    return {
        "counts": counts,
        "rows": [[a, *map(int, L)] for a, *L in map(str.split, raw.splitlines())],
    }


if __name__ == "__main__":
    emit(run)
