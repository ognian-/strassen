"""Full-support priors, tied installations and erased next digits."""

from contextlib import contextmanager
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfive.polechoice import BITS, I, J, code, readout, scan, tables
from ..fiftyfour.polecuts import SENSORS, labels, lists
from ..fortyseven.common import past


@contextmanager
def evaluator():
    with TemporaryDirectory() as work:
        path = Path(work) / "pole"
        check_call(
            [
                "g++",
                "-O3",
                "-Wall",
                "-Wextra",
                "-std=c++20",
                Path(__file__).with_name("_polepanels.cpp"),
                "-lgmpxx",
                "-lgmp",
                "-o",
                path,
            ]
        )
        yield path


def native(path, R, tasks, width):
    # Expose only the paid prefix of every digit stream to the native dynamic program.
    n = len(R[0])
    data = [f"{n} {len(R)} {width}"]
    M = np.zeros((n, width), dtype=np.int64)
    for k in range(width):
        for j, r in enumerate(R):
            M[:, k] |= ((r >> (BITS - k - 1)) & 1) << j
    data.extend(" ".join(map(str, row)) for row in M)
    for cap, b in tasks:
        data.append(f"{cap} " + "".join(map(str, b.astype(int))))
    out = iter(
        check_output([path], text=True, input="\n".join(data) + "\n").splitlines()
    )
    ans = []
    for _ in tasks:
        n_states, k = map(int, next(out).split())
        rows = []
        for _ in range(k):
            *v, s = next(out).split()
            x, y, z, head, count = map(int, v)
            rows.append(
                [x, y, z, [i for i in range(len(R)) if head >> i & 1], count, s]
            )
        ans.append((n_states, sorted(rows)))
    assert not list(out)
    return ans


def replacements(word, T, A, B):
    report = []

    def visit(path, x, y):
        nonlocal word
        if word[0] == "0":
            word = word[2:]
            return
        j = int(word[1:7], 2)
        word = word[7:]
        sample = x | y
        a = T[j][path.count(j)]
        target = a & sample
        if target in (0, sample):
            options = None
        else:
            options = []
            for i, row in enumerate(T):
                b = row[path.count(i) + int(i == j)] & sample
                if b in (target, target ^ sample):
                    options.append([i, int(b != target)])
        report.append([j, path.count(j) + 1, sample.bit_count(), options])
        visit(path + [j], x & ~a, y & ~a)
        visit(path + [j], x & a, y & a)

    visit([], A, B)
    assert not word
    return report


def fit(rows, n, m, batch, prior):
    lines = []
    for x, y, z, *_ in rows:
        phi = Q(z, batch) if batch else Q(0)
        lines.append((Q(x, n) + phi, Q(y, m) + phi))

    def best(t):
        values = [a * (1 - t) + b * t for a, b in lines]
        v = min(values)
        winners = [i for i, a in enumerate(values) if a == v]
        return [
            str(v),
            winners,
            sorted({j for i in winners for j in rows[i][3]}),
            sum(rows[i][4] for i in winners),
        ]

    # For each line intersect with every price half-line. Preserve zero-length faces.
    events = {Q(0), Q(1)}
    for a, b in lines:
        lo, hi = Q(0), Q(1)
        for c, d in lines:
            v = (b - a) - (d - c)
            if v < 0:
                lo = max(lo, (c - a) / v)
            elif v > 0:
                hi = min(hi, (c - a) / v)
            elif a > c:
                lo, hi = 1, 0
        if lo <= hi:
            events.update([lo, hi])
    walls = sorted(events)
    phases = []
    for a, b in pairwise(walls):
        phases.append([str(a), str(b), best((a + b) / 2)[1:]])
    ties = [[str(t), best(t)] for t in walls[1:-1]]
    audit = [best(t) for t in (Q(m, n + m), Q(1, 2), prior, prior + Q(1, 10**18))]
    return [batch, phases, ties, audit]


def run(times, inputs):
    X = lists(6)
    R = np.array([labels(X, j, k)[0] for j, k in SENSORS], dtype=np.int64)
    assert np.array_equal(R[I], R[SENSORS.index((1, 0))])
    specs = [
        (2, 12, False, [4, 5, 6]),
        (3, 12, False, [5, 6]),
        (2, 2, True, [4, 5, 6]),
        (3, 2, True, [2, 3, 4, 5, 6]),
    ]
    T = tables(R, 7)
    tasks = []
    for digits, k, reverse, caps in specs:
        u, v = (R[i] >> (BITS - digits) for i in (J, k - 2))
        b = v > u if reverse else u > v
        for h in caps:
            tasks.append((h, b))
    with evaluator() as exe:
        all_ = native(exe, R, tasks, 6)
    answer = []
    prior = Q(past(55, "twin")["decision"]["threshold"], 10**18)
    for (cap, b), (states, rows) in zip(tasks, all_, strict=True):
        A, B = code(~b), code(b)
        n, m = A.bit_count(), B.bit_count()
        audits = []
        prices = []
        if rows:
            prices = [fit(rows, n, m, N, prior) for N in (0, 20, 100)]
            for j in sorted(
                {
                    i
                    for N, phases, ties, checks in prices
                    for _, _, (w, _, _) in phases
                    for i in w
                }
                | {
                    i
                    for N, phases, ties, checks in prices
                    for _, (_, w, _, _) in ties
                    for i in w
                }
            ):
                x, y, z, heads, _count, s = rows[j]
                assert z == len(s) and int(s[1:7], 2) in heads
                report = scan(s, T, A, B)
                assert max(w for _, w, _ in report) <= cap and [x, y] == [
                    sum(w * t for flag, w, t in report if flag == v) for v in (0, 1)
                ]
                audits.append([j, report, replacements(s, T, A, B)])
        answer.append(
            {
                "cap": cap,
                "sizes": [n, m],
                "single": readout(R, b),
                "states": states,
                "plans": rows,
                "prices": prices,
                "audit": audits,
            }
        )
    return {"prior": str(prior), "tasks": specs, "results": answer}
