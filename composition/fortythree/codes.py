"""Minimum word bill at distance five and a calendar using only surviving positions."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from itertools import combinations


def run(times, inputs):
    result = []
    with TemporaryDirectory() as d:
        path = Path(d) / "clique"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-march=native",
                "-O3",
                Path(__file__).with_name("calendar.cpp"),
                "-o",
                path,
            ]
        )
        for q in (3, 4):
            for common in (1, 0):
                cap = 18 + common
                *data, tail = check_output(
                    [path], text=True, input=f"{q} {cap} {common}"
                ).splitlines()
                from collections import Counter

                hist = Counter()
                choices = {}
                for line in data:
                    z, *words = line.split()
                    z = int(z)
                    assert len(words) == 9
                    logs = []
                    for a, b in combinations(range(max(map(len, words))), 2):
                        v = [
                            "".join(x for i, x in enumerate(w) if i not in (a, b))
                            for w in words
                        ]
                        dist = min(
                            sum(x != y for x, y in zip(s, t))
                            for s, t in combinations(v, 2)
                        )
                        assert dist >= 3

                        def bill(date):
                            return sum(
                                (len({w[:date] for w in v if w[date] == x}) + 1) // 2
                                for x in {w[date] for w in v}
                            )

                        ans = min(
                            (bill(i) + bill(j), i, j)
                            for i, j in combinations(range(1, min(map(len, v))), 2)
                        )

                        # Choose the second surviving date separately for each first symbol.
                        def adaptive(i):
                            from itertools import product

                            symbols = sorted({w[i] for w in v})
                            best = None
                            for dates in product(
                                range(i + 1, min(map(len, v))), repeat=len(symbols)
                            ):
                                rule = dict(zip(symbols, dates))
                                # Pool prefix capacity for replies assigned to the same date.
                                slots = {}
                                for w in v:
                                    j = rule[w[i]]
                                    slots.setdefault((j, w[j]), set()).add(w[:j])
                                value = [
                                    bill(i)
                                    + sum((len(t) + 1) // 2 for t in slots.values()),
                                    i,
                                    sorted(rule.items()),
                                ]
                                if best is None or value < best:
                                    best = value
                            return best

                        policy = min(
                            adaptive(i) for i in range(1, min(map(len, v)) - 1)
                        )
                        assert policy[0] <= ans[0] and policy[0] >= 6
                        logs.append([a, b, dist, ans, policy])
                    key = z, max(t[3][0] for t in logs), max(t[4][0] for t in logs)
                    hist[key] += 1
                    choices.setdefault(key, [words, logs])
                result.append(
                    [
                        q,
                        common,
                        cap,
                        tail,
                        [[k, hist[k], choices[k]] for k in sorted(hist)],
                    ]
                )
    return result
