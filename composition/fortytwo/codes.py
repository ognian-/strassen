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
                rows = []
                for cap in [15, 16, 17, 18, 19]:
                    head, *tail = check_output(
                        [path], text=True, input=f"{q} {cap} {common}"
                    ).splitlines()
                    n, visits, price = map(int, head.split())
                    rows.append([cap, n, visits, price])
                    if not tail:
                        continue
                    words = [line.split()[1] for line in tail]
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
                        logs.append([a, b, dist, ans, bill(1) + bill(2)])
                    rows[-1].extend([words, logs])
                    break
                result.append([q, common, rows])
    return result
