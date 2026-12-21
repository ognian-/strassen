from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentyeight.angles import a, fresh


def run(times, inputs):
    cases = Counter()
    examples = {}
    clauses = []
    with TemporaryDirectory() as d:
        exe = a.build(d, "angles", Path(__file__).parents[1] / "twentynine")
        for pos in range(3):
            for i, p, q, L, R in fresh(pos, 0, 14, regraft=True):
                same = sorted(L & R)
                graphs = [sorted(L - R) + same, sorted(R - L) + same, same, same[1:]]
                txt = "".join(
                    " ".join(map(str, [p, q, len(g), *g])) + "\n" for g in graphs
                )
                result = [
                    list(map(int, t.split()))
                    for t in check_output([exe], input=txt, text=True).splitlines()
                ]
                assert len(result) == 9800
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
                            clauses.append([i, pos, z, graphs[0][:3]])
                        if k > 1:
                            examples.setdefault(key, [i, p, q, z, graphs[0], x, u, v])
    from ..twentyeight.common_digits import certificate

    labels = sorted({x for *_, g in clauses for x in g})
    cover = certificate([sum(1 << labels.index(x) for x in g) for *_, g in clauses])
    return dict(
        labels=labels,
        clauses=clauses,
        cover=cover,
        tally=sorted(cases.items()),
        examples=sorted(examples.items()),
    )
