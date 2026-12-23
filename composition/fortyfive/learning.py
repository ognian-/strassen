"""Charge for each gate, freeze on whole earlier groups, report signed losses."""

from collections import defaultdict

from .common import get, past


def incidence(inputs):
    out = []
    for panel in [past(43, "quotes"), get("quotes", inputs)]:
        gains = [r[4] - r[5] for r in panel]
        assert min(gains) >= 0
        # A block read costs one even when all downstream decisions are negative.
        h = next(
            (
                k
                for k in range(1, len(gains) + 1)
                if (len(gains) + k - 1) // k <= sum(gains)
            ),
            None,
        )
        out.append(
            [
                len(gains),
                sum(gains),
                h,
                [sum(gains[j : j + 16]) for j in range(0, len(gains), 16)],
            ]
        )
    return out


def packing(admit=None, split=1000):
    cases = [row for panel in past(41, "packing") for row in panel]
    train = [q for q in cases if q[0] < split]

    def feature(t):
        return t[0].bit_count(), t[1].bit_length()

    hist = defaultdict(list)
    for k, i, g, *_ in train:
        for t in g:
            hist[feature(t)].append(t[3])

    def pred(t):
        h = hist.get(feature(t), [1])
        return sorted(h)[(9 * len(h) - 1) // 10]

    result = []
    for tick in (*range(1, 21), 128, 1024):

        def play(rows, cap):
            bill = direct = tests = work = 0
            for k, i, g, _, _, _, terminal, _ in rows:
                direct += tick * (1 + terminal)
                if cap == 0:
                    bill += tick * (1 + terminal)
                    continue
                bill += len(g) * (len(g) - 1).bit_length()
                for t in sorted(g, key=pred):
                    if pred(t) > cap:
                        bill += tick * (1 + terminal)
                        break
                    tests += 1
                    bill += t[3]
                    work += t[3]
                    if t[2] is not None:
                        bill += tick * t[2]
                        break
                else:
                    bill += tick * (1 + terminal)
            return [bill, direct, tests, work]

        _, cap = min(
            (play(train, h)[0], h)
            for h in {0, *(pred(t) for *_, g, a, b, c, d, e in train for t in g)}
        )
        test = [q for q in cases if q[0] >= split]
        if admit:
            result.append(admit(train, test, play, cap, tick))
            continue
        result.append(
            [tick, str(cap), play(train, cap), play(test, cap), play(test, 10**9)]
        )
    return result


def angles():
    data = past(43, "angles")
    out = []
    for p in (1, 2):
        for flag in (True, False):
            train = [r for r in data if r[2] == p and r[0][0] != flag]
            test = [r for r in data if r[2] == p and r[0][0] == flag]

            def score(rows, h, k):
                return sum(
                    r[-1][k] + 1 if r[0][1] <= h and k else r[-1][0] for r in rows
                )

            bill, h, k = min(
                (score(train, h, k), h, k)
                for h in {-1, *(r[0][1] for r in train)}
                for k in range(4)
            )
            out.append([p, flag, h, k, bill, score(test, h, k), score(test, -1, 0)])
    return out


def run(times, inputs):
    return dict(packing=packing(), incidence=incidence(inputs), angles=angles())
