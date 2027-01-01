"""Share even the action fits, besides the external order rule."""

from ._write import emit
from .choicesguard import bill, data, expose, fit, menu, past, pilot


def run():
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
    return fit(panels)


if __name__ == "__main__":
    emit(run)
