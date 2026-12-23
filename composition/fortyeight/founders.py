from .common import old


def run(times, inputs):
    rows = old("founders")["rows"]

    def score(data, h, r, k):
        items = [t[-1][0] for t in data]
        second = [x for x in items if x[-1][k] <= h]
        keep = [x for x in second if max(x[-1]) <= h]

        def gain(q):
            return sum(r * t[1] - t[3] - t[5] for t in q)

        return [
            gain(keep) - len(items) - len(second),
            gain(items),
            len(second),
            len(keep),
        ]

    results = []
    for r in (6, 10, 12):
        tests = []
        for i in range(len(rows)):
            train = rows[:i] + rows[i + 1 :]
            _, h, k = max(
                (score(train, h, r, k)[0], h, k) for h in range(97) for k in (0, 1)
            )
            tests.append([rows[i][0], h, k, *score([rows[i]], h, r, k)])
        results.append([r, tests, [sum(z) for z in zip(*(t[3:] for t in tests))]])
    return results
