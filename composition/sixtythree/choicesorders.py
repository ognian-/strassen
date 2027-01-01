"""Conditional instrument order without changing a single held signal."""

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
    train = panels[0] + panels[1]

    def best(rows, b):
        return min((sum(f[b][i] for s, f in rows), i) for i in range(12))

    fallback = min((best(train, b)[0], b, best(train, b)[1]) for b in range(2))

    def fit(i, style, second):
        rule = {}
        for tag in sorted({s[i] for s, f in train}):
            cell = [(s, f) for s, f in train if s[i] == tag]
            options = []
            for j in [-1, *[z for z in range(20) if second and z // 10 != i // 10]]:
                for b in [style] if style != 2 else [0, 1]:
                    fee = len(cell) * int(j >= 0)
                    answers = {}
                    for key in sorted({s[j] if j >= 0 else "" for s, f in cell}):
                        extra, a = best([t for t in cell if j < 0 or t[0][j] == key], b)
                        fee += extra
                        answers[key] = a
                    options.append((fee, j, b, answers, best(cell, b)[1]))
            rule[tag] = min(options)
        results = []
        for panel in panels:
            fee = blank = n = unknown = changed = 0
            for s, f in panel:
                _, j, b, choices, default = rule.get(
                    s[i],
                    (
                        0,
                        -1,
                        fallback[1] if style == 2 else style,
                        {},
                        fallback[2] if style == 2 else best(train, style)[1],
                    ),
                )
                key = s[j] if j >= 0 else ""
                unknown += key not in choices
                blank += int(s[i] == ".") + int(key == ".")
                n += j >= 0
                changed += b
                fee += 1 + int(j >= 0) + f[b][choices.get(key, default)]
            results.append([fee, n, blank, unknown, changed])
        return [sum(r[0] for r in results[:2]), i, rule, results]

    no_sign = []
    for b in range(2):
        price, act = best(train, b)
        no_sign.append([price, b, act, [sum(f[b][act] for s, f in p) for p in panels]])
    out = []
    for source in [0, 1]:
        for style in range(3):
            for second in [False, True]:
                out.append(
                    [
                        source,
                        style,
                        second,
                        min(
                            fit(i, style, second)
                            for i in range(10 * source, 10 * (source + 1))
                        ),
                    ]
                )
    return {"rent": 7, "control": no_sign, "plans": out}


def run():
    old, _ = data()
    charts = [{}, {}]
    for j, u, h, g, t, left, right, v in past(61, "choicesangles")["paired"]:
        charts[h].setdefault(j, [[] for _ in range(5)])[g].append((v > 0) - (v < 0))
    return [study(old, charts, even) for even in (False, True)]


if __name__ == "__main__":
    emit(run)
