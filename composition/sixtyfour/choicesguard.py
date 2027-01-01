"""Minimize the worst of four training bills under one conditional order rule."""

from ..sixtyone.choicesorient import bill, data, expose, menu, past, pilot
from ._write import emit


def study(old, charts, even):
    def records(group, o):
        def in_order(L):
            return [(i, [z[::2] + z[1::2] for z in c]) for i, c in L] if even else L

        return [expose(in_order(L), o) for L in group]

    def reverse(x):
        return [
            ((b, a, n), tail) if n >= 2 else ((a, b, n), tail) for (a, b, n), tail in x
        ]

    left = [records(old, o)[0][:64] for o in range(2)]
    menus = [menu(left), menu([[reverse(x) for x in panel] for panel in left])]
    panels = []
    for group in [
        [a[:64] for a in old],
        *[[list(h.items())[lo:hi] for h in charts] for lo, hi in [(0, 16), (16, 20)]],
    ]:
        for o in range(2):
            rows = []
            for x, y in zip(*records(group, o), strict=True):
                assert reverse(reverse(x)) == x
                tape = pilot(x) + pilot(y)
                answers = [
                    [bill(f(c, i)[0], c, 7) for i in range(12)]
                    for c, f in zip((x, reverse(x)), menus, strict=True)
                ]
                rows.append([tape, answers])
            panels.append(rows)
    return panels


def front(rows):
    if len(rows) < 100:
        answers = []
        for y, h in sorted(rows):
            if not any(
                a <= y[0] and b <= y[1] and c <= y[2] and d <= y[3]
                for (a, b, c, d), _ in answers
            ):
                answers.append((y, h))
        return answers
    # Four-dimensional dominance. Sort by first, use a Fenwick index on
    # second and third coordinates to query the least fourth coordinate.
    answers = []
    B = {x: i + 1 for i, x in enumerate(sorted({y[1] for y, h in rows}))}
    C = {x: i + 1 for i, x in enumerate(sorted({y[2] for y, h in rows}))}
    table = [{} for _ in range(len(B) + 1)]
    for y, h in sorted(rows):
        i = B[y[1]]
        d = y[3]
        found = False
        while i and not found:
            j = C[y[2]]
            while j:
                if table[i].get(j, 10**20) <= d:
                    found = True
                    break
                j -= j & -j
            i -= i & -i
        if found:
            continue
        answers.append((y, h))
        i = B[y[1]]
        while i <= len(B):
            j = C[y[2]]
            while j <= len(C):
                if table[i].get(j, 10**20) > d:
                    table[i][j] = d
                j += j & -j
            i += i & -i
    return answers


def merge(a, b):
    return front(
        [
            ((p[0] + x[0], p[1] + x[1], p[2] + x[2], p[3] + x[3]), f + g)
            for p, f in a
            for x, g in b
        ]
    )


def combine(lists, bound):
    lists = sorted(lists, key=len)
    lo = [sum(min(x[j] for x, f in q) for q in lists) for j in range(4)]
    if max(lo) > bound:
        return
    current = [((0, 0, 0, 0), ())]
    for k, q in enumerate(lists):
        for j in range(4):
            lo[j] -= min(x[j] for x, f in q)
        lim = [bound - x for x in lo]
        out = []
        for x, f in current:
            a, b, c, d = (s - t for s, t in zip(lim, x))
            for y, g in q:
                if y[0] > a or y[1] > b or y[2] > c or y[3] > d:
                    continue
                out.append(
                    ((x[0] + y[0], x[1] + y[1], x[2] + y[2], x[3] + y[3]), f + g)
                )
        if not out:
            return
        if k + 1 == len(lists):
            return min(out, key=lambda row: (max(row[0]), sum(row[0]), row))
        current = front(out)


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
                        by[q] = [[[0] * 4 for _ in range(12)] for _ in range(2)]
                    for b in range(2):
                        for ix, x in enumerate(values[b]):
                            by[q][b][ix][k] += x + 1 + int(j >= 0)
                for b in range(2):
                    current = [((0, 0, 0, 0), ())]
                    for q, t in sorted(by.items()):
                        current = merge(
                            current,
                            front([(tuple(x), ((q, l),)) for l, x in enumerate(t[b])]),
                        )
                    options.extend((x, (tag, j, b, answers)) for x, answers in current)
            block[tag] = options
        for mode in range(3):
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
    return fit(study(old, charts, False) + study(old, charts, True))


if __name__ == "__main__":
    emit(run)
