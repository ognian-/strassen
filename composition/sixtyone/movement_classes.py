"""Third omissions. From the largest line downward using anonymous pair counts."""

import json
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixty import movement_lines as prior


def key(q, p, r, h):
    sides = sorted([sorted(p), sorted(r)])
    return sorted(q), *sides, h


def histogram(q, p, r, h):
    w = q + p + r + ((h,) if h else ())
    a, b, c = len(q), len(p), len(r)
    lines = [set(range(a, a + b)), set(range(a + b, a + b + c))]
    if h:
        for x in lines:
            x.add(len(w) - 1)
    n = sum(w)

    def degree(i, j):
        if i == j:
            return 0
        return n - next(
            (sum(w[k] for k in x) for x in lines if i in x and j in x), w[i] + w[j]
        )

    return sorted(
        tuple(
            sorted(
                degree(i, j) for j, m in enumerate(w) for k in range(m - int(i == j))
            )
        )
        for i, x in enumerate(w)
        for _ in range(x)
    )


def recover(table):
    n = len(table)
    w = [1 + r.count(0) for r in table]
    assert all(len(r) == n - 1 for r in table)
    delta = []
    for i, r in enumerate(table):
        jobs = Counter(n - j for j in r if j)
        jobs.subtract(w[i] + y for y in w)
        jobs[2 * w[i]] += w[i]
        delta.append(jobs)
    lines = []
    while any(v for a in delta for v in a.values()):
        M = max(k for a in delta for k, v in a.items() if v > 0)
        mult = [a[M] // (M - x) if a[M] else 0 for x, a in zip(w, delta, strict=True)]
        assert all(
            m >= 0 and m * (M - x) == a[M]
            for m, x, a in zip(mult, w, delta, strict=True)
        )
        if sum(mult) == 2 * M:
            assert not lines
            h = next((x for x, m in zip(w, mult, strict=True) if m == 2), 0)
            side = []
            for x in sorted(set(w) - {1}):
                side.extend(
                    [[x]]
                    * (
                        sum(y == x and m == 1 for y, m in zip(w, mult, strict=True))
                        // x
                    )
                )
            assert len(side) <= 2
            side.extend([] for _ in range(2 - len(side)))
            for z in side:
                z.extend([1] * (M - h - sum(z)))
            return key(points(w, [i for i, m in enumerate(mult) if not m]), *side, h)
        assert sum(mult) == M
        S = {i for i, v in enumerate(mult) if v}
        lines.append(S)
        for i in S:
            delta[i][M] -= M - w[i]
            delta[i].update(w[i] + w[j] for j in S)
            delta[i][2 * w[i]] -= w[i]
    assert len(lines) <= 2
    lines.extend(set() for _ in range(2 - len(lines)))
    X, Y = lines
    return key(
        points(w, set(range(n)) - (X | Y)),
        points(w, X - Y),
        points(w, Y - X),
        len(X & Y),
    )


def points(w, S):
    return [x for x, n in Counter(w[i] for i in S).items() for _ in range(n // x)]


def probes():
    examples = [
        ((1, 1, 1, 1, 2, 2, 2), (), (), 0),
        ((), (1,) * 4, (1,) * 6, 0),
        ((1, 2), (1, 1, 1), (), 0),
        ((), (1, 2), (1, 1, 1), 3),
        ((), (1, 1, 5), (1, 1, 1, 1, 3), 0),
        ((1, 1), (1, 1, 1), (1, 1, 2), 1),
        ((1,), (1, 1), (1, 1), 1),
    ]
    rows = []
    for model in examples:
        stars = histogram(*model)
        degree = tuple(sorted(sum(x) // 2 for x in stars))
        assert degree == prior.profile(*model)
        K = recover(stars)
        assert K == key(*model)
        rows.append([K, degree, stars, prior.contracts(*model)])
    assert rows[0][1] == rows[1][1] and rows[0][2] != rows[1][2]
    return rows


def run():
    with TemporaryDirectory() as d:
        exe = Path(d) / "check"
        check_output(
            ["g++", "-std=c++17", "-O3", Path(__file__).with_suffix(".cpp"), "-o", exe]
        )
        census = [
            list(map(int, r.split()[1:]))
            for r in check_output([exe], text=True, input="57\n").splitlines()
        ]
    assert census[14] == [17, 4315, 0]
    return {"census": census, "probes": probes()}


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(
        json.dumps(run(), separators=(",", ":"), sort_keys=True) + "\n"
    )
