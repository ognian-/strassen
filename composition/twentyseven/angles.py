"""An edit certificate from only one of the tied optimal supports."""

from collections import Counter
from subprocess import check_output
from tempfile import TemporaryDirectory
from ..twentysix.angles import a, evaluate
from .common import get, HERE


def fresh(pos):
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

    for i, shape in enumerate(ordered(6)[12:24], 12):
        v = (0, 1)
        w = (6, (7, (8, 9)))
        x = (2, (3, (4, 5)))
        y = a.label(shape, 10)
        before = (v, w), (x, y)
        after = [
            (((v, w), x), y),
            ((v, ((6, 7), (8, 9))), (x, y)),
            ((v, w), (((2, 3), (4, 5)), y)),
        ][pos]

        def edit(t):
            if isinstance(t, int):
                return {1: 12, 12: 1}.get(t, t)
            return tuple(map(edit, t))

        gs = [set(a.p.clades(edit(t))[:-1]) for t in (before, after)]
        assert len(gs[0] ^ gs[1]) == 2
        _, p, q, _ = pairs[i]
        yield i, p, q, *gs


def run(times, inputs):
    panel = get("angles")
    old = {tuple(t[3]) for v in panel["runs"] for t in v["graphs"]}
    out = []
    with TemporaryDirectory() as d:
        exe = a.build(d, "angles", HERE)
        for pos in range(3):
            study = list(fresh(pos))
            base = evaluate(pos > 0, study)
            tab = Counter()
            for i, p, q, L, R in study:
                assert tuple(sorted(L)) not in old
                graphs = [sorted(L), sorted(R)]
                text = "".join(
                    " ".join(map(str, [p, q, len(g), *g])) + "\n" for g in graphs
                )
                result = [
                    list(map(int, t.split()))
                    for t in check_output([exe], input=text, text=True).splitlines()
                ]
                lose, gain = [
                    g.index(next(iter(set(g) - set(h))))
                    for g, h in [graphs, graphs[::-1]]
                ]
                for (u, x, b), (v, y, c) in zip(
                    result[:2450], result[2450:], strict=True
                ):
                    assert u == v
                    if x == y:
                        assert (b >> lose & 1) == (c >> gain & 1)
                        tab[i, u] = b, c, b >> lose & 1
            cases = base.pop("cases")
            assert len(tab) == len(cases)
            for i, u, key, f, r in cases:
                assert tab[i, u][2] == f
            out.append(
                dict(
                    mandatory=[[i, u, *v] for (i, u), v in sorted(tab.items()) if v[2]],
                    counts=sorted(Counter((f, r) for i, u, k, f, r in cases).items()),
                    previous=panel["runs"][pos]["rule"],
                    **base,
                )
            )
    return out
