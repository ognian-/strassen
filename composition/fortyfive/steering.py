"""Price resident fanout summaries at the first maximum live cut."""

from collections import Counter, defaultdict

from ..thirtyfour.steering import Random, live, past, replay, schedules, spill


def generate(seed, moves, monitor=None):
    logs = []
    budget = 0
    for (tag, cut, plan), base in zip(schedules(), past(32, "peak"), strict=True):
        h = base[-1][:]
        if monitor:
            monitor.start(plan, h)
        rng = Random(seed)
        groups = defaultdict(list)
        for j in range(121):
            if j:
                for _ in range(moves):
                    i = min(rng.randrange(len(h) - 1), rng.randrange(len(h) - 1))
                    a, b = h[i : i + 2]
                    if (a <= cut) == (b <= cut) and a not in map(
                        abs, plan["ops"][b - 19][1:]
                    ):
                        h[i : i + 2] = [b, a]
                        if monitor:
                            monitor.swap(i, a)
            obj, _ = replay(plan, h)
            cost, (a, b, _, _) = spill(obj, 17)
            last = {}
            for i, (_, x, y) in enumerate(obj["ops"], 19):
                for z in [x, y]:
                    last[abs(z)] = i
            for z in obj["outputs"]:
                last[abs(z)] = len(h) + 19
            life = [t - max(18, i) for i, t in last.items()]
            budget += len(life)
            # Count distinct consumer multiplicities at the first
            # largest live cut, including the final output read.

            pending = Counter(map(abs, obj["outputs"]))
            profile = {}
            for gate, (_, x, y) in reversed(list(enumerate(obj["ops"], 19))):
                pending.pop(gate, None)
                pending.update({abs(x), abs(y)})
                profile[gate] = (len(pending), len(set(pending.values())))
            first = max(sorted(profile), key=lambda j: profile[j][0])
            if monitor:
                monitor.check(list(profile.values())[::-1])
            groups[live(obj), len(h)].append(
                [
                    cost,
                    sum(life),
                    sum(q * q for q in life),
                    max(life),
                    profile[first][1],
                ]
            )
        for k, g in groups.items():
            rng.shuffle(g)
            if g:
                logs.append([tag, k, g])

    return logs, budget


def run(times, inputs):
    pool = defaultdict(list)
    for k in (35, 39):
        rows, cost = generate(50, k)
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
            [
                tag,
                len(G),
                h,
                d,
                score(G, h, d),
                score(G, 8, 0),
                score(G, 10000, 0),
                sum(t[2] for t in G),
            ]
        )
    return out
