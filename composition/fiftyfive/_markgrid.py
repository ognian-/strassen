"""Replay a complete piecewise affine tariff grid on the original DAGs."""

from contextlib import contextmanager
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftythree._serial import graph


@contextmanager
def evaluator():
    with TemporaryDirectory() as d:
        path = Path(d) / "grid"
        check_call(
            [
                "g++",
                "-Wall",
                "-Wextra",
                "-std=c++20",
                "-O3",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                path,
            ]
        )
        yield path


def feed(m):
    yield str(m)
    for n in range(1, m + 1):
        G, R = graph(n, True)
        fields = [len(G), *R]
        for f, t, M in G:
            fields.extend((f, t, len(M)))
            for a, L in M:
                fields.extend((a, len(L)))
                for j, r in L:
                    fields.extend((j, r))
        yield " ".join(map(str, fields))


def sweep(path, m, tariffs):
    lines = list(feed(m))
    for P, d, U in tariffs:
        assert 1 <= U <= 100 and 0 <= min(*P, d) and max(*P, d) <= 10000 and m <= 4
        lines.append(" ".join(map(str, [*P, d, U])))
    raw = check_output([path], text=True, input="\n".join(lines) + "\n")
    assert len(raw.splitlines()) == len(tariffs)
    for row in raw.splitlines():
        V = [int(t) for t in row.split()]
        assert len(V) == 8 * m
        yield {
            (j + 1, r): [V[j + m * (4 * r + q)] for q in (0, 2, 1, 3)]
            for j in range(m)
            for r in (False, True)
        }
