"""Encode both trit addresses and the clock cuts in the same catalogue."""

from collections import Counter
from itertools import combinations, product
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftytwo.rival import events, get, verify
from .common import old


def project(E, q):
    (l, L), (r, R) = q
    return sorted(
        {
            (
                x % 3 + 3 * (x // (3 * L) % 3 == l),
                y % 9 + 9 * (y // (9 * R) % 3 == r),
                a,
                b,
            )
            for (x, y, a, b), _ in E
        }
    )


def rank(v, n):
    return sum(comb(n, k) for k in range(len(v))) + sum(
        comb(j, k + 1) for k, j in enumerate(v)
    )


def run(times, inputs):
    data = get("rival")["data"]
    E = [events(s, 81, 243, z[1]) for s, z in zip((-1, 1), data)]
    F = [events(s, 243, 729, z[1]) for s, z in zip((-1, 1), data)]
    O = old("rival")["cuts"]
    M = [(-1, 1), *product(range(3), (1, 3, 9))]
    keys = list(product(M, repeat=2))
    samples = [[project(e, t) for e in E] for t in keys]
    assert samples == [[project(e, t) for e in F] for t in keys]
    text = [[len(O), len(keys)], *O]
    for g in samples:
        for h in g:
            text.extend([[len(h)], *h])
    with TemporaryDirectory() as d:
        exe = Path(d) / "trits"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                Path(__file__).parents[1] / "fiftytwo" / "trits.cpp",
                "-o",
                exe,
            ]
        )
        rows = check_output(
            [exe], input="".join(" ".join(map(str, h)) + "\n" for h in text), text=True
        )
    total = sum(comb(len(O), k) for k in range(5))
    assert {
        rank(v, len(O)) for k in range(5) for v in combinations(range(len(O)), k)
    } == set(range(total))
    winners = []
    for row in rows.splitlines():
        j, n, *ids = map(int, row.split())
        assert len(ids) == n
        z = [O[k] for k in ids]
        ok = verify(samples[j], z)
        assert all(ok)
        winners.append([j, ids, j * total + rank(ids, len(O)), [len(q) for q in ok]])
    regimes = []
    for name, q in (
        ("fixed", lambda l, L, r, R: l == r and L == R == 1),
        ("shared2", lambda l, L, r, R: l == r and max(L, R) <= 3),
        ("shared3", lambda l, L, r, R: l == r),
        ("independent", lambda *a: True),
    ):
        ids = [j for j, (a, b) in enumerate(keys) if q(*a, *b)]
        best = [p for p in winners if p[0] in ids]
        prefix = []
        for k in range(5):
            n = len(ids) * sum(comb(len(O), i) for i in range(k + 1))
            prefix.append(
                [k, n, (n - 1).bit_length(), sum(len(p[1]) <= k for p in best)]
            )
        regimes.append(
            [name, len(ids), prefix, sorted(Counter(p[0] for p in best).items())]
        )
    return {"cuts": O, "addresses": keys, "rules": regimes, "winners": winners}
