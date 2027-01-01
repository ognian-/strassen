"""Let the first actual reply decide whether the two instruments share a fit."""

from ..sixtyfour.choicesguard import (
    bill,
    combine,
    data,
    expose,
    front,
    menu,
    merge,
    past,
    pilot,
    study,
)
from ._write import emit


def common():
    old, _ = data()
    charts = [{}, {}]
    for j, _u, h, g, _t, _left, _right, v in past(61, "choicesangles")["paired"]:
        charts[h].setdefault(j, [[] for _ in range(5)])[g].append((v > 0) - (v < 0))

    def read(g, even, o):
        if even:
            g = [(i, [z[::2] + z[1::2] for z in c]) for i, c in g]
        return expose(g, o)

    def swap(x):
        return [((b, a, n), t) if n >= 2 else ((a, b, n), t) for (a, b, n), t in x]

    train = [read(old[0][:64], False, o) + read(old[0][:64], True, o) for o in range(2)]
    menus = [menu(train), menu([[swap(x) for x in q] for q in train])]
    panels = []
    for even in (False, True):
        for group in [
            [a[:64] for a in old],
            *[
                [list(h.items())[lo:hi] for h in charts]
                for lo, hi in [(0, 16), (16, 20)]
            ],
        ]:
            for o in range(2):
                rows = []
                for x, y in zip(*(read(g, even, o) for g in group)):
                    assert swap(swap(x)) == x
                    values = [
                        [bill(f(c, i)[0], c, 7) for i in range(12)]
                        for c, f in zip((x, swap(x)), menus)
                    ]
                    rows.append([pilot(x) + pilot(y), values])
                panels.append(rows)
    return panels


def fit(panels):
    training = [panels[i] for i in [0, 1, 6, 7]]
    rows = [(k, v, z) for k, q in enumerate(training) for v, z in q]
    baseline = []
    for b in (0, 1):
        p, i = min(
            (max(sum(z[b][j] for _, z in q) for q in training), j) for j in range(12)
        )
        baseline.append([p, b, i, [sum(z[b][i] for _, z in q) for q in panels]])
    out = {}
    for i in range(20):
        labels = sorted({v[i] for _, v, _ in rows})
        block = {}
        for tag in labels:
            cell = [(k, v, z) for k, v, z in rows if v[i] == tag]
            options = []
            for j in [-1, *[z for z in range(20) if z // 10 != i // 10]]:
                by = {}
                for k, v, values in cell:
                    q = v[j] if j >= 0 else ""
                    if q not in by:
                        by[q] = [[[0] * 4 for _ in range(12)] for _ in range(4)]
                    for b in range(4):
                        for ix, x in enumerate(values[b]):
                            by[q][b][ix][k] += x + 1 + int(j >= 0)
                for b in range(4):
                    current = [((0, 0, 0, 0), ())]
                    for q, t in sorted(by.items()):
                        current = merge(
                            current,
                            front([(tuple(x), ((q, l),)) for l, x in enumerate(t[b])]),
                        )
                    options.extend((x, (tag, j, b, answers)) for x, answers in current)
            block[tag] = options
        for mode in (2,):
            for two in (False, True):
                options = [
                    front(
                        [
                            (x, (f,))
                            for x, f in block[tag]
                            if (mode == 2 or f[2] == mode) and (two or f[1] < 0)
                        ]
                    )
                    for tag in labels
                ]
                key = i // 10, mode, two
                baseline_fit = [
                    min(q, key=lambda p: (max(p[0]), sum(p[0]))) for q in options
                ]
                bound = min(
                    out.get(key, (10**9,))[0],
                    max(sum(x[j] for x, _ in baseline_fit) for j in range(4)),
                )
                winner = combine(options, bound)
                if winner is None:
                    continue
                value, plans = winner
                entry = (max(value), sum(value), i, plans, value)
                key = i // 10, mode, two
                out[key] = min(entry, out.get(key, entry))
    records = []
    for key, (fee, _, i, plans, values) in sorted(out.items()):
        menu = {tag: (j, b, dict(d)) for tag, j, b, d in plans}
        bills = []
        for q in panels:
            charge = count = blank = unknown = changed = 0
            for v, prices in q:
                j, b, dec = menu.get(v[i], (-1, 0, {}))
                h = v[j] if j >= 0 else ""
                charge += 1 + int(j >= 0) + prices[b][dec.get(h, 0)]
                unknown += h not in dec
                count += j >= 0
                blank += int(v[i] == ".") + int(h == ".")
                changed += b
            bills.append([charge, count, blank, unknown, changed])
        assert tuple(bills[j][0] for j in (0, 1, 6, 7)) == values
        records.append([key, i, fee, plans, bills])
    return {"control": baseline, "plans": records}


def run():
    old, _ = data()
    charts = [{}, {}]
    for j, u, h, g, t, left, right, v in past(61, "choicesangles")["paired"]:
        charts[h].setdefault(j, [[] for _ in range(5)])[g].append((v > 0) - (v < 0))
    separate = study(old, charts, False) + study(old, charts, True)
    P = []
    for a, b in zip(separate, common(), strict=True):
        records = []
        for (u, p), (v, q) in zip(a, b, strict=True):
            assert u == v
            records.append([u, p + q])
        P.append(records)
    return fit(P)


if __name__ == "__main__":
    emit(run)
