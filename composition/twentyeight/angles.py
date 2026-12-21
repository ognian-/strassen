"""An edit certificate from only one of the tied optimal supports."""

from collections import Counter
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentysix.angles import a
from .common import HERE, get


def fresh(pos, start=24, stop=36, *, regraft=False):
    pairs = list(a.cases())

    def ordered(n):
        if n == 1:
            return [0]
        return [
            (left, r)
            for k in range(1, n)
            for left in ordered(k)
            for r in ordered(n - k)
        ]

    for i, shape in enumerate(ordered(6)[start:stop], start):
        v = (0, 1)
        w = (6, (7, (8, 9)))
        x = (2, (3, (4, 5)))
        y = a.label(shape, 10)
        before = (v, w), (x, y)
        if pos == 0:
            after = ((v, ((6, 7), (8, 9))), (((2, 3), (4, 5)), y))
        if pos == 1:
            after = (((v, ((6, 7), (8, 9))), x), y)
        if pos == 2:
            after = (((v, w), ((2, 3), (4, 5))), y)

        if regraft:
            v = (0, (1, 10))
            y = a.label(ordered(5)[i % 14], 11)
            before = (v, w), (x, y)
            if pos == 0:
                after = ((v, ((6, 7), (8, 9))), (((2, 3), (4, 5)), y))
            if pos == 1:
                after = (((v, ((6, 7), (8, 9))), x), y)
            if pos == 2:
                after = (((v, w), ((2, 3), (4, 5))), y)

        def edit(t):
            if isinstance(t, int):
                return {0: 14, 14: 0, 3: 10, 10: 3}.get(t, t)
            return tuple(map(edit, t))

        gs = [set(a.p.clades(edit(t))[:-1]) for t in (before, after)]
        assert len(gs[0] ^ gs[1]) == 4
        _, p, q, _ = pairs[i % len(pairs)]
        yield i, p, q, *gs


def run(times, inputs):
    panel = get("angles")
    old = {tuple(t[3]) for v in panel for t in v["graphs"]}
    out = []
    with TemporaryDirectory() as d:
        exe = a.build(d, "angles", HERE)
        for pos in range(3):
            tally = Counter()
            gaps = []
            examples = {}
            for i, p, q, L, R in fresh(pos):
                assert tuple(sorted(L)) not in old
                graphs = list(map(sorted, [L, R, L & R]))
                text = "".join(
                    " ".join(map(str, [p, q, len(g), *g])) + "\n" for g in graphs
                )
                result = [
                    list(map(int, t.split()))
                    for t in check_output([exe], input=text, text=True).splitlines()
                ]
                masks = [
                    sum(1 << g.index(x) for x in set(g) - set(graphs[2]))
                    for g in graphs[:2]
                ]
                for (u, x, b), (v, y, c), (w, z, _) in zip(
                    result[:2450], result[2450:4900], result[4900:], strict=True
                ):
                    assert u == v == w and z >= max(x, y)
                    if x != y:
                        continue
                    f, h = (b & masks[0]).bit_count(), (c & masks[1]).bit_count()
                    assert z > x or f + h == 0
                    tag = f, h, z - x
                    tally[tag] += 1
                    examples.setdefault(tag, [i, u, x, b, c, graphs])
                    if z > x:
                        gaps.append([i, u, *tag])
            out.append(
                dict(
                    tally=sorted(tally.items()),
                    examples=sorted(examples.items()),
                    changes=gaps,
                )
            )
    return dict(control=sum(len(v["mandatory"]) for v in panel), runs=out)
