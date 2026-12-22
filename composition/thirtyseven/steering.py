"""Fit over two workloads. Gate by free group size before acquiring features."""

from ..thirtysix.steering import generate, product


def run(times, inputs):
    logs, work = generate(34, 8)
    held, w = generate(36, 31)

    def score(ws, gate, rows):
        dif = []
        reads = 0
        for tag, k, g in rows:
            if len(g) >= gate and any(ws):
                x = min(g, key=lambda r: sum(a * b for a, b in zip(r[1:], ws)))
                reads += sum(map(bool, ws)) * len(g)
            else:
                x = g[0]
            dif.append(x[0] - min(g)[0])
        return sum(dif), sum(map(bool, dif)), reads, len(rows)

    def fit(row):
        return 64 * row[0] + row[2]

    choices = []
    for ws in product((-1, 0, 1), repeat=3):
        for gate in (2, 3, 5, 8, 12, 16, 24, 32, 64):
            res = score(ws, gate, logs + held)
            choices.append((fit(res), res, ws, gate))
    winner = min(choices)
    controls = [score(w, 2, r) for r in [logs, held] for w in [(0, 0, 0), (-1, 1, -1)]]
    assert [r[1] for r in controls] == [108, 0, 360, 504]
    new, t = generate(37, 53)
    return dict(
        model=winner,
        controls=controls,
        work=[work, w, t],
        old=[score((1, 1, 1), 2, a) for a in [logs, held]],
        test=[
            score(ws, g, new)
            for ws, g in [(winner[2], winner[3]), ((0, 0, 0), 2), ((1, 1, 1), 2)]
        ],
        rows=new,
    )
