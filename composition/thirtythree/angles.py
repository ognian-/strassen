from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..twentyeight.angles import a, fresh


from ..thirtytwo.angles import reroot
from random import Random


def measure(
    root, permute=False, stratify=False, reorder=False, shift=0, offset=0, observer=None
):
    cases = Counter()
    exposures = Counter()
    examples = {}
    roles = Counter()
    clauses = []
    with TemporaryDirectory() as d:
        exe = a.build(d, "angles", Path(__file__).parents[1] / "twentynine")
        for pos in range(3):
            for i, p, q, L, R in (
                reroot(pos) if root else fresh(pos, 14, 28, regraft=True)
            ):
                same = sorted(L & R)
                Random((34000 if reorder else 33000) + i + pos * 100).shuffle(same)
                if permute:
                    # Fix the complement convention by leaving the high tip fixed.
                    order = list(range(15))
                    Random(33600 + i + pos * 100).shuffle(order)

                    def turn(m):
                        return sum(
                            1 << j for k, j in enumerate(order + [15]) if m >> k & 1
                        )

                    same = list(map(turn, same))
                    # Preserve the order of the two deleted labels as well.
                    L = set(map(turn, L))
                    R = set(map(turn, R))
                    p, q = map(turn, (p, q))
                if shift:
                    ids = [
                        1 << j
                        for j in range(15)
                        if bool((p ^ q) >> j & 1) == (shift < 0)
                    ]
                    p ^= ids[offset] | ids[offset + 1]
                    assert (p ^ q).bit_count() == 8 + shift
                graphs = [sorted(L - R) + same, sorted(R - L) + same, same, same[1:]]
                txt = "".join(
                    " ".join(map(str, [p, q, len(g), *g])) + "\n" for g in graphs
                )
                result = [
                    list(map(int, t.split()))
                    for t in check_output([exe], input=txt, text=True).splitlines()
                ]
                w = len(result) // 4
                assert w and (shift or w == 2450)
                checked = set()
                for rows in zip(
                    *[result[j : j + w] for j in range(0, len(result), w)],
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
                        if t == 7:
                            if observer is not None:
                                observer(pos, i, tuple(graphs[0][:3]), p, q, k == 3)
                            size = same[0].bit_count()
                            if stratify:
                                pair = tuple(
                                    sorted(x.bit_count() for x in graphs[0][:2])
                                )
                                exposures[
                                    pos, pair, (p ^ q).bit_count(), size == 1, k == 3
                                ] += 1
                            else:
                                exposures[size, k == 3] += 1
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
        exposure=sorted(exposures.items()),
        labels=labels,
        roles=sorted(roles.items()),
        clauses=clauses,
        cover=cover,
        tally=sorted(cases.items()),
        examples=sorted(examples.items()),
    )


def run(times, inputs):
    out = [measure(r, perm) for perm in (False, True) for r in (False, True)]
    for x, y in zip(out, out[2:]):
        assert x["exposure"] == y["exposure"]
    return out
