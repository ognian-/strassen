"""Common plane for seven marked addresses and the singleton."""

from itertools import combinations, permutations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

TRIPLES = sorted(combinations(range(8), 3))


def types7():
    # The origin is the singleton. Send a chosen basis to the four unit words.
    out = [tuple(range(1, 8))]
    basis = [1, 2, 4, 8]
    S = set(combinations([i for i in range(1, 16) if i not in basis], 3))
    while S:
        A = tuple(sorted([*basis, *min(S)]))
        out.append(A)
        for B in permutations(A, 4):
            t = [0]
            for i in B:
                t.extend([a ^ i for a in t])
            if len(set(t)) == 16:
                h = tuple(sorted(t.index(x) for x in A if x not in B))
                S.discard(h)
    return out


def wedge(x, y=None):
    k = 1 if y is None else 2
    rows = []
    for h in combinations(range(8), 3 + k):
        v = []
        for U in combinations(h, k):
            ind = TRIPLES.index(tuple(q for q in h if q not in U))
            a = x[U[0]] if k == 1 else x[U[0]] * y[U[1]] - x[U[1]] * y[U[0]]
            z = a * (-1) ** sum(h.index(j) for j in U)
            if z:
                v.append(f"{ind} {z}")
        if v:
            rows.append(str(len(v)) + " " + " ".join(v))
    return str(len(rows)) + "\n" + "\n".join(rows)


def prepare(S, single):
    A = [(1,) + tuple((-1) ** ((j & x).bit_count()) for x in S) for j in range(16)]
    if single:
        base = wedge(A[0])
        A = A[1:]
        n = 6
    else:
        n = 8
        base = "0"
    out = [f"{len(A)} {n} 21 20", " ".join(str(A.index(x)) for x in A), base, "0"]
    for x, y in combinations(A, 2):
        out.extend(["1", wedge(x, None if x == y else y), "0"])
    return "\n".join(out) + "\n"


def raw():
    with TemporaryDirectory() as d:
        exe = Path(d) / "seven"
        check_output(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-DWIDTH=56",
                "-fsanitize=signed-integer-overflow",
                "-fno-sanitize-recover=all",
                Path(__file__).with_name("moments.cpp"),
                "-o",
                exe,
            ]
        )
        for S in types7():
            for single in (True, False):
                lines = check_output([exe], input=prepare(S, single), text=True)
                yield S, single, lines


def run(times, inputs):
    results = []
    for S, one, lines in raw():
        _, visited, passed, *hist = lines.splitlines()[-1].split()
        h = [x for x in range(1, 16) if all((t & x).bit_count() % 2 for t in S)]
        if int(passed):
            assert h == [15]
            assert len(S) == 7
        results.append([S, one, int(visited), int(passed), hist, h])
    return results
