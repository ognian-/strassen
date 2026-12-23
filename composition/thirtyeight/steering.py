from ..thirtyfour.steering import schedules, replay, spill, live, Random, past
from collections import defaultdict
from itertools import product


def generate(seed, moves, degree=False):
    logs = []
    budget = 0
    for (tag, cut, plan), base in zip(schedules(), past(32, "peak"), strict=True):
        h = base[-1][:]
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
            groups[live(obj), len(h)].append(
                [cost, sum(life), sum(q * q for q in life), max(life)]
                + (
                    [
                        sum(
                            int(abs(x) > 18) + int(abs(y) > 18) == 2
                            for _, x, y in obj["ops"]
                        )
                    ]
                    if degree
                    else []
                )
            )
        for k, g in groups.items():
            rng.shuffle(g)
            if min(g)[0] != max(g)[0]:
                logs.append([tag, k, g])

    return logs, budget


def run(times, inputs):
    from ..thirtysix.steering import generate as train

    logs, work = train(34, 8)
    held, w = train(36, 31)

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
        if sum(map(bool, ws)) != 1:
            continue
        for gate in (2, 3, 5, 8, 12, 16, 24, 32, 64):
            res = score(ws, gate, logs + held)
            choices.append((fit(res), res, ws, gate))
    winner = min(choices)
    controls = [score(w, 2, r) for r in [logs, held] for w in [(0, 0, 0), (-1, 1, -1)]]
    assert [r[1] for r in controls] == [108, 0, 360, 504]
    new, t = generate(38, 43)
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
