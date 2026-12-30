"""Replay a depth slice of the 572 search and certify its archived counters."""

from itertools import pairwise, permutations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftysix.tailguard import palettes

HERE = Path(__file__).parent
FILES = HERE / "receipts"


def job(d, s, flag=14, budget=300_000_000):
    assert sum(d) == 2 * len(s)
    return " ".join(map(str, [len(d), len(s), budget, flag, *d, *s])) + "\n"


def solver(folder, depth=None):
    f = Path(folder) / "bothends"
    flags = [] if depth is None else [f"-DLVII_TEST_DEPTH={depth}"]
    check_output(
        [
            "g++",
            "-std=c++17",
            "-O3",
            "-Wall",
            "-march=native",
            *flags,
            HERE / "_bothends.cpp",
            "-o",
            f,
        ]
    )
    return f


def parse(raw):
    for line in raw.splitlines():
        if line.startswith("s "):
            yield list(map(int, line.split()[1:]))
        elif not line.startswith("w "):
            yield list(map(int, line.split()))


def reference(n):
    # All active gaps are required to lie on one undirected path.
    counts = {}
    for w in permutations(range(n - 3, n + 1)):
        if w[0] > w[-1]:
            continue
        sums = [sum(w[i:j]) for i in range(len(w)) for j in range(i + 2, len(w) + 1)]
        if min(sums) <= n or len(sums) != len(set(sums)):
            continue
        d = tuple(
            0 if i not in w else 1 if i in (w[0], w[-1]) else 2 for i in range(1, n + 1)
        )
        s = tuple(sorted(x + y for x, y in pairwise(w)))
        key = d, s
        counts[key] = counts.get(key, 0) + 1
    return counts


def controls(folder):
    f = solver(folder)
    cases = {}
    for n in range(4, 13):
        counts = reference(n)
        d = (1, 1) + (2,) * (n - 2)
        s = tuple(range(n + 1, 2 * n))
        counts.setdefault((d, s), 0)
        cases.update(counts)
    # Include infeasible palettes and multiple components.
    cases[(1, 1, 1, 1), (5, 6)] = 0
    cases[(0, 1, 1, 1, 1), (6, 8)] = 1
    rows = list(
        parse(
            check_output([f], input="".join(job(d, s, 6) for d, s in cases), text=True)
        )
    )
    assert len(rows) == 4 * len(cases)
    assert all(r[1:] == [t, 0] for r, t in zip(rows[::4], cases.values(), strict=True))
    return len(cases), sum(cases.values())


def record():
    runs = list(parse((FILES / "deg8.log.txt").read_text()))
    (visited, solutions, stopped), empty, _clashes, reached, debt = runs
    assert (
        visited == sum(reached) == 291787329
        and not stopped
        and solutions == reached[-1] == 0
    )
    assert all(len(r) == 23 for r in runs[1:])
    assert all(a + b <= c for a, b, c in zip(debt, empty, reached))
    capped = list(parse((FILES / "s3.txt").read_text()))
    assert len(capped) == 8 and capped[0] == capped[4] == [300000001, 0, 1]
    return runs, capped


def run(times, inputs):
    results, short = record()
    supplies = list(palettes(3))
    assert len(supplies) == 9
    with TemporaryDirectory() as d:
        counts = controls(d)
        f = solver(d, 6)
        requests = [job(*supplies[i], mode) for i, mode in ((3, 6), (4, 6), (8, 14))]
        responses = list(parse(check_output([f], input="".join(requests), text=True)))
    assert len(responses) == 13
    assert responses[11][:7] == results[3][:7]
    assert responses[9][:6] == results[1][:6]
    return {
        "palette": supplies[8],
        "completed_log": results,
        "limited": [short[0], short[4]],
        "depth_six": [responses[i] for i in (3, 7, 11)],
        "controls": counts,
    }


if __name__ == "__main__":
    # Independent fresh full run of the completed class. Several CPU minutes.
    with TemporaryDirectory() as d:
        full = list(
            parse(
                check_output([solver(d)], input=job(*list(palettes(3))[8]), text=True)
            )
        )
        assert full == record()[0]
        print(full[0])
