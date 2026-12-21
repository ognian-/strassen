from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentyeight.angles import a, fresh


def reroot(pos):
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

    for i in range(14, 28):
        w = (6, (7, (8, 9)))
        x = (2, (3, (4, 5)))
        v = ((0, 10), 1)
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


def measure(root, drop=False):
    cases = Counter()
    examples = {}
    roles = Counter()
    clauses = []
    with TemporaryDirectory() as d:
        exe = a.build(d, "angles", Path(__file__).parents[1] / "twentynine")
        for pos in range(3):
            for i, p, q, L, R in (
                reroot(pos) if root else fresh(pos, 14, 28, regraft=True)
            ):
                same = sorted(L & R, key=lambda x: (x in (1, 2), x))
                assert {1, 2} <= set(same)
                if drop:
                    same = same[:-2]
                graphs = [sorted(L - R) + same, sorted(R - L) + same, same, same[1:]]
                txt = "".join(
                    " ".join(map(str, [p, q, len(g), *g])) + "\n" for g in graphs
                )
                result = [
                    list(map(int, t.split()))
                    for t in check_output([exe], input=txt, text=True).splitlines()
                ]
                assert len(result) == 9800
                checked = set()
                for rows in zip(
                    *[result[j : j + 2450] for j in range(0, len(result), 2450)],
                    strict=True,
                ):
                    (z, x, u), (_, y, v), *oracle = rows
                    for t, (_, bill, _) in zip((3, 7), oracle, strict=True):
                        assert (bill == x) == bool(u >> t & 1)
                        assert (bill == y) == bool(v >> t & 1)
                        if x != y:
                            continue
                        sizes = [
                            m.bit_count()
                            for m in range(1, 8)
                            if not m & ~t and not u >> m & 1
                        ]
                        k = min(sizes, default=0)
                        key = pos, t, k, bill - x
                        cases[key] += 1
                        if k == 3:
                            roles[same[0], same[0].bit_count(), len(same)] += 1
                            if not checked:
                                for m in range(1, 7):
                                    g = [
                                        v
                                        for j, v in enumerate(graphs[0])
                                        if not m >> j & 1
                                    ]
                                    txt = " ".join(map(str, [p, q, len(g), *g])) + "\n"
                                    oracle2 = check_output(
                                        [exe], input=txt, text=True
                                    ).splitlines()
                                    for before, r in zip(result, oracle2):
                                        idx, bill0, u0 = before
                                        u2, bill2, _ = map(int, r.split())
                                        assert idx == u2 and bool(u0 >> m & 1) == (
                                            bill0 == bill2
                                        )
                                    checked.add(m)
                            clauses.append([i, pos, z, graphs[0][:3]])
                        if k > 1:
                            examples.setdefault(key, [i, p, q, z, graphs[0], x, u, v])
    from ..twentyeight.common_digits import certificate

    labels = sorted({x for *_, g in clauses for x in g})
    cover = not clauses or certificate(
        [sum(1 << labels.index(x) for x in g) for *_, g in clauses]
    )
    return dict(
        labels=labels,
        roles=sorted(roles.items()),
        clauses=clauses,
        cover=cover,
        tally=sorted(cases.items()),
        examples=sorted(examples.items()),
    )


def run(times, inputs):
    return [measure(r, drop) for drop in (False, True) for r in (False, True)]
