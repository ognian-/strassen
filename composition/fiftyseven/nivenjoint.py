"""Cost of choosing the question at or after each physical tick."""

from .nivenwalk import GOALS, NAMES, optimal, result, step, update


def finish_table(cells, e, T, l, g):
    back = [{} for _ in range(T + 1)]
    back[T] = {s: (0, ()) for s in cells[T] if result(s, g, l)}
    for t in range(T - 1, -1, -1):
        for s in cells[t]:
            available = []
            for r, p, n in step(t + 1, e):
                a = update(s, r, l)
                if a in back[t + 1]:
                    due, w = back[t + 1][a]
                    available.append((p + due, (r, *w)))
            if available:
                back[t][s] = min(available)
    return back


def schedule(cells, e, T, loss):
    back = [finish_table(cells, e, T, loss, g) for g in GOALS.values()]
    minimum = [v[0][(0,) * 4][0] for v in back]
    ret = []
    for t in range(T + 1):
        offers = []
        for s, (bill, _, prefix) in cells[t].items():
            if not all(s in v[t] for v in back):
                continue
            due = [bill + v[t][s][0] - M for v, M in zip(back, minimum, strict=True)]
            plans = [v[t][s][1] for v in back]
            offers.append((max(due), sum(due), bill, prefix, due, plans))
        best = min(offers)
        for word in best[-1]:
            for i, r in enumerate(best[3] + word, 1):
                assert any(x == r and (n in NAMES or not n) for x, p, n in step(i, e))
        if not ret or best[0] != ret[-1][1]:
            ret.append([t, best[0], best[2], *best[3:]])
    return minimum, ret


def run(times, inputs):
    result = []
    for e in (0, 1, 2, 7):
        for lost in (0, 1):
            cells, F = optimal(e, lost)
            for T in (max(v[0][0] for v in F.values()), 9, 24):
                result.append([e, lost, T, *schedule(cells, e, T, lost)])
    return result
