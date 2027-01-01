"""Fourth-degree loss on 400 more eligible sixteen-leaf trees."""

from collections import Counter
from random import Random
from unittest.mock import patch

from ..sixty.choicesbase import emit
from .choicesangles import draws, exceptions, lv


def observe(samples):
    output = []
    for row in samples:
        *_, mask, a, b = row

        def bit(j, mask=mask):
            return bool(mask & (1 << j))

        assert not any(bit(x) and not bit(x & y) for x in range(16) for y in range(16))
        actual = [p != q for p, q in zip(a, b, strict=True)]
        assert actual == [all(bit(x) for x in [1, 2, 4, 8]), bit(7) and bit(8)]
        output.append([mask, actual])

    def fee(tariff, plan):
        cost, miss = 0, []
        for j, (mask, truth) in enumerate(output):
            answer = True
            for i in plan:
                cost += 1
                if not mask >> i & 1:
                    answer = False
                    break
            if answer != truth[tariff]:
                miss.append(j)
        return [plan, cost + 10 * len(miss), miss]

    return {
        "hist": sorted(Counter(m for m, a in output).items()),
        "tariffs": [
            [
                fee(tariff, plan)
                for plan in [
                    [8],
                    [8, 7],
                    [7, 8],
                    [8, 4],
                    [4, 8],
                    [8, 4, 1, 2],
                    [4, 8, 2, 1],
                ]
            ]
            for tariff in range(2)
        ],
        "separate": [i for i, (_, a) in enumerate(output) if a[0] != a[1]],
    }


def run():
    old, _, _ = draws()
    seen = {tuple(z) for _, z in old}
    gen = Random(612051)
    events = []
    choices = []
    exceptional = []
    trial = -1
    while len(choices) < 400:
        trial += 1
        z = list(range(16))
        gen.shuffle(z)
        if tuple(z) in seen or not lv._angles.eligible(z):
            continue
        seen.add(tuple(z))
        choices.append((trial, z))
        before = len(events)
        with patch.object(lv._angles, "choices", return_value=choices):
            k = 242 + 2 * (len(choices) - 1)
            for j in (k, k + 1):
                for i, (_, p, q, a, b, F, D) in enumerate(lv._angles.groups(j)):
                    if any(r & t not in (0, t) for r in (p, q) for t in b):
                        continue
                    G = [F[0], *D, *sorted(set(F[1:]) - set(D))]
                    for d in D:
                        if all(r & d in (0, d) for r in (p, q)):
                            events.append((j, i, p, q, d, [*a, *G], [*b, *G], D))
        if before < len(events):
            exceptional.append([k, trial, z])
    assert len(choices) == 400
    collected = exceptions(events)
    return {
        "layouts": len(choices),
        "trial": trial,
        "exceptional": exceptional,
        "events": events,
        "observations": collected,
        "prices": observe(collected),
    }


if __name__ == "__main__":
    emit(run)
