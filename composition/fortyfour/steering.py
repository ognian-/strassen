"""Hold out each entire generator, across both perturbation lengths."""

from collections import defaultdict

from ..thirtyeight.steering import generate


def run(times, inputs):
    pool = defaultdict(list)
    for k in (35, 39):
        rows, cost = generate(49, k, True)
        for tag, key, g in rows:
            best = min(g)[0]
            direct = 64 * (g[0][0] - best)
            paid = 64 * (min(g, key=lambda r: r[1])[0] - best) + len(g)
            pool[str(tag)].append((len(g), g[0][-1], direct, paid))

    def score(data, h, d):
        return sum(1 + (b if n >= h and m >= d else a) for n, m, a, b in data)

    out = []
    for tag, G in pool.items():
        train = [v for t, L in pool.items() if t != tag for v in L]
        _, h, d = min(
            (score(train, h, d), h, d)
            for h in (2, 4, 8, 16, 32, 64, 10000)
            for d in {0, *(t[1] for t in train)}
        )
        out.append(
            [tag, len(G), h, d, score(G, h, d), score(G, 8, 0), score(G, 10000, 0)]
        )
    return out
