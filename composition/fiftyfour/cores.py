"""Critical cores sorted by degree and checked by literal three-colour deletion."""

from collections import Counter
from math import factorial
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory


def native(name, args, raw=None):
    with TemporaryDirectory() as d:
        exe = Path(d) / name
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                Path(__file__).with_name(name + ".cpp"),
                "-o",
                exe,
            ]
        )
        return check_output([exe, *map(str, args)], input=raw, text=True).splitlines()


def run(times, inputs):
    result = []
    for line in native("cores", [11]):
        if not line.startswith("+"):
            row = list(map(int, line.split()))
            n = row[0]
            Q = []
            C = Counter()
            result.append([row, C, Q])
        else:
            m, a = map(int, line.split()[1:])
            assert factorial(n) % a == 0
            C[m.bit_count()] += factorial(n) // a
            Q.append([m, a])
    assert [s[-1] for s, c, w in result[:4]] == [1, 0, 1, 2]
    return result
