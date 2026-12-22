from ..thirtyeight.steering import generate
from ..thirtysix.steering import generate as old
from ..thirtynine.common import get


def run(times, inputs):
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

    model = get("steering")["model"]
    assert model[2:] == [[1, 0, 0], 32]
    out = []
    for maker, moves in [(old, 31), (generate, 43)]:
        for seed in [43, 44]:
            rows, work = maker(seed, moves)
            results = []
            for w, g in [((1, 0, 0), 8), ((0, 0, 0), 2), ((1, 1, 1), 2)]:
                t = score(w, g, rows)
                results.append([t, 64 * t[0] + t[2] + (t[3] if g > 2 else 0)])
            out.append(
                [
                    seed,
                    moves,
                    work,
                    results,
                    [
                        [
                            tag,
                            key,
                            len(r),
                            r[0][0],
                            min(r)[0],
                            min(r, key=lambda x: x[1])[0],
                        ]
                        for tag, key, r in rows
                    ],
                ]
            )
    return out
