"""A moving set of five current ratios on all eight physical openings."""

from itertools import pairwise

from ..fiftyseven.movement import read
from ..sixty.movement_phase import DIRS, RIVALS, area, quartet
from ._write import emit


def changes(a):
    return sum(x != y for x, y in pairwise(a))


def run():
    Q = [[area(m, p, 13) for m in quartet()] for p in DIRS]
    receipts = read("movement_nineteen", 61)["lower"]["receipts"]
    assert len(receipts) == 8
    out = []
    for row in receipts:
        a, b = row["pair"]
        assert (a, b) in RIVALS
        C = [q[a] * pow(q[b], -1, 13) % 13 for q in Q]
        ratio = [C[i] for i in row["word"]]
        assert len(set(C)) == 7 and len(set(ratio[9:])) == 5
        i = 6 if row["word"][0] in (0, 2) else 4
        assert ratio[i] == ratio[i + 3] and ratio[0] != ratio[1]
        cases = []
        for s in (5, 6):
            wait = int(s == 5)
            initial = [ratio[2] * pow(ratio[1], -1, 13) % 13] * (2 * wait) + [1] * (
                10 - 2 * wait
            )
            truth = [x * y % 13 for x, y in zip(initial, ratio[:10], strict=True)]
            assert truth[9] == ratio[9] and changes(initial) == wait
            g = [v for j, v in enumerate(truth) if j not in (i + 1, i + 2)]
            assert changes(g) <= s and changes(g[1:]) <= s - 1 and g[-1] == ratio[9]
            h = ratio[9]

            def verify(seq, s=s, wait=wait, h=h, C=C):
                t = len(seq) - 5
                assert len(set(seq[-5:])) == 5
                for d in range(t, t + 5):
                    pay = {0, d} if t == 0 else set(range(t)) | {d}
                    vals = []
                    gain = 1
                    for j, v in enumerate(seq):
                        if j in pay:
                            gain = h * pow(v, -1, 13) % 13
                        vals.append(gain)
                    lies = sum(x * y % 13 != h for x, y in zip(vals, seq, strict=True))
                    assert changes(vals) + wait <= s and lies <= 4
                    assert changes(vals) + lies <= t + 4
                    assert vals[-1] * seq[d] % 13 == h
                if t == s - wait:
                    return 1
                return 1 + sum(
                    verify(seq + [u]) for u in sorted(set(C) - set(seq[-5:]))
                )

            cases.append(
                [s, initial, truth, changes(g), changes(g[1:]), verify(ratio[9:])]
            )
        out.append([row["word"], [a, b], ratio, i + 1, cases])
    return {"fixtures": out}


if __name__ == "__main__":
    emit(run)
