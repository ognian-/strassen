from ..thirtyeight.steering import generate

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
    for maker, moves in [(generate, 35), (generate, 39)]:
        for seed in [45, 46]:
            rows, work = maker(seed, moves)
            results = []
            for w, g in [((1, 0, 0), 8), ((0, 0, 0), 2), ((1, 1, 1), 2)]:
                t = score(w, g, rows)
                results.append([t, 64 * t[0] + t[2] + (t[3] if g > 2 else 0)])
            # Precommit to paying at 37. Alternative samples four life
            # sums, indexing at a collision rate of at least one half.
            sampled = []
            for tag, key, g in rows:
                t = [x[1] for x in g[:4]]
                use = len(g) >= 8 and 2 * len(set(t)) <= len(t)
                x = min(g, key=lambda r: r[1]) if use else g[0]
                sampled.append(
                    [
                        len(t),
                        len(set(t)),
                        int(use),
                        x[0] - min(g)[0],
                        len(g) if use else len(t),
                    ]
                )
            out.append(
                [
                    seed,
                    moves,
                    work,
                    results,
                    [
                        results[int(moves < 37)][1],
                        sum(64 * r[3] + r[4] + 1 for r in sampled),
                        sampled,
                    ],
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
