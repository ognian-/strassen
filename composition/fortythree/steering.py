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
        for seed in [47, 48]:
            rows, work = maker(seed, moves)
            from collections import defaultdict

            families = defaultdict(list)
            for tag, key, g in rows:
                families[str(tag)].append((tag, key, g))
            trials = []
            for tag, G in families.items():
                direct = score((0, 0, 0), 2, G)
                paid = score((1, 0, 0), 8, G)
                bill = 64 * paid[0] + paid[2] + paid[3]
                cheap = 64 * direct[0] + direct[3]
                trials.append(
                    [
                        tag,
                        len(G),
                        bill,
                        cheap,
                        bill if moves >= 37 else cheap,
                        paid,
                        direct,
                    ]
                )
            out.append([seed, moves, work, trials])
    return out
