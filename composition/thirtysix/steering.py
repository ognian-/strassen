from ..thirtyfour.steering import schedules, replay, spill, live, Random, past
from collections import defaultdict
from itertools import product


def generate(seed, moves):
    logs = []
    budget = 0
    for (tag, cut, plan), base in zip(schedules(), past(32, "peak"), strict=True):
        h = base[-1][:]
        rng = Random(seed)
        groups = defaultdict(list)
        for j in range(121):
            if j:
                for _ in range(moves):
                    i = rng.randrange(len(h) - 1)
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
            )
        for k, g in groups.items():
            rng.shuffle(g)
            if min(g)[0] != max(g)[0]:
                logs.append([tag, k, g])

    return logs, budget


def run(times, inputs):
    logs, budget = generate(34, 8)
    held, work = generate(36, 31)
    assert len(logs) == 144

    def score(ws, rows):
        dif = []
        for tag, k, g in rows:
            x = min(g, key=lambda r: sum(a * b for a, b in zip(r[1:], ws)))
            dif.append(x[0] - min(g)[0])
        return (
            sum(dif),
            sum(map(bool, dif)),
            len(dif),
            sum(map(lambda z: len(z[-1]), rows)),
        )

    q, w = min((score(w, logs), w) for w in product((-1, 0, 1), repeat=3))
    return dict(
        train=budget,
        held=work,
        model=w,
        fit=q,
        base=score([0] * 3, logs),
        controls=score([0] * 3, held),
        test=score(w, held),
        rows=[
            [
                k,
                i,
                len(g),
                min(g)[0],
                min(g, key=lambda r: sum(a * b for a, b in zip(w, r[1:])))[0],
            ]
            for k, i, g in held
        ],
    )
