"""Additional low-degree points and an independent completion at 32a."""

from collections import Counter
from itertools import product
from tempfile import TemporaryDirectory
from subprocess import check_output
from ..twentyfive import variations as v
from .common import get, HERE


def local(f):
    # Selected small starts, stopping at the first qualifying extra per exponent.
    seen = set()
    for t in v.frames(f):
        if t[4] > 9:
            break
        if t[4] in seen:
            continue
        seen.add(t[4])
        p, q, z = t[15], t[16], t[25]
        for h, j, w, g in product(range(5), range(7), range(4), range(4)):
            if (h + j + w * z != q) + 2 * ((2 * g + 1) * (h + j) + h != z) != f & 3:
                continue
            u = list(t)
            u[6], u[7], u[9], u[22] = g, h, j, w
            assert v.mask(u) == f | 64
            yield [f, t[4], p, q, z, h, j, w, g], u
            if (g, h, j, w) != (t[6], t[7], t[9], t[22]) and (
                g + 2 * h + 3 * j + w
            ) % 7 == 1:
                break


def run(times, inputs):
    # Rebuild the previous ordinary and localized controls.
    base = get("variations")
    assert v.run(times, inputs)["selected"] == base["selected"]
    old = {tuple(t) for t in base["selected"]}
    masks = sorted({f for f, *_ in old})
    _, groups, tables, _ = v.census()
    from ..campaign22 import ARCHIVE as earlier

    assert (
        sum(
            len(v.extend(tables, f, groups))
            for f in get("variations", earlier)["priced"]
        )
        == 1592
    )
    tab = {f: v.extend(tables, f, groups, False) for f in masks}
    tiny = [t for f in [128, 129, 130] for t in v.tiny(f) if tuple(t[0]) in old]
    known = [v.original(t) for t in base["selected"] if t[1] < 0]
    known.extend(t for f in masks for t in v.candidates(f) if tuple(t[0]) in old)
    assert len(known) + len(tiny) == 360
    more = [t for f in masks for t in local(f)]
    data = [
        a + b
        for a, b in zip(
            v.measure(tiny, groups, tab, False),
            v.measure(known + more, groups, tab, True),
        )
    ]
    pool = tiny + known + more
    order = sorted(
        range(len(pool)), key=lambda i: 0 if i < len(tiny) else pool[i][1][4]
    )
    ids, n, work = v.select([[a[i] for i in order] for a in data])
    first = n
    available = len(known) + len(tiny)
    # Back off batches of extra rows if a greedy common basis stalls.
    total = len(more)
    while n < 360:
        total //= 2
        order = [i for i in order if i < available + total]
        ids, n, work = v.select([[a[i] for i in order] for a in data])
        assert n == 360 or total > 0
    assert len(ids) == n == 360
    ids = ids[:n]
    ids = [order[i] for i in ids]
    with TemporaryDirectory() as d:
        exe = v.build(d, "rank", HERE.parent / "twentytwo")
        ranks = [v.rank(exe, [r[i] for i in ids]) for r in data]
        assert all(r["increment"] == n for r in ranks)
        exe = d + "/power"
        v.command(
            ["g++", "-O3", HERE / "power.cpp", "-lgmpxx", "-lgmp", "-o", exe],
            check=True,
        )
        es = [4, 5, 6]
        lines = check_output(
            [exe], input=" ".join(str(v.parameters(e)[0]) for e in es), text=True
        )
        power = [list(map(int, l.split())) for l in lines.splitlines()]
        assert all(
            t[:4] == base["expanded"][str(e)] for t, e in zip(power, es, strict=True)
        )
    costs = Counter(0 if i < len(tiny) else pool[i][1][4] for i in ids)
    return dict(
        control=base["ordinary"],
        prior=base["exponents"],
        extra=len(more),
        kept=total,
        first=first,
        common=n,
        work=work,
        chosen=[pool[i][0] for i in ids],
        exponents=costs,
        powers=power,
        ranks=ranks,
    )
