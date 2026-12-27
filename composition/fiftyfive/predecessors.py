"""Pay a first count sample before making a predecessor lookup."""

import json
from hashlib import sha256
from pathlib import Path
from subprocess import check_call, check_output
from time import perf_counter_ns
from unittest.mock import patch

from ..fiftyfour.direct import CAPS
from ..fiftyfour.restarts import system
from ..fortyfive import exchange
from ..fortyseven.common import past

WIDTH = 10 + 22 + 25 * 8
TAIL = 1 + 4 + 2 * WIDTH


def build(folder, stem, source):
    # Compile the original solver with only its measurement hook changed.
    orig = Path(__file__).parents[1] / "fiftyfour"
    text = (orig / "extend.cpp").read_text()
    assert text.count('#include "_activated.hpp"') == text.count("gate.make(s);") == 1
    text = text.replace(
        '#include "_activated.hpp"', '#include "_paidjets.hpp"'
    ).replace("gate.make(s);", "gate.make(s,table);")
    h = Path(folder) / (stem + ".cpp")
    h.write_text(text)
    exe = h.with_suffix("")
    check_call(
        [
            "g++",
            "-O3",
            "-std=c++17",
            "-DMEASURE_ARRIVALS",
            "-I",
            orig,
            "-I",
            Path(__file__).parent,
            h,
            "-o",
            exe,
        ]
    )
    return exe


def report(L, m):
    n, first, use, sample, small, big = L[:6]
    assert n in (3750, 15000) and use == int(first <= 128) and sample > 0
    assert [small, big] == [min(8 * n, (cap - 2058 - 5 * n) // 8) for cap in CAPS]
    clocks = [sample, L[6:10], L[10:32], []]
    assert min(clocks[1]) > 0 and min(clocks[2]) >= 0
    result = []
    for j in range(5):
        bills = []
        ct = []
        resident = 0
        for a in range(5):
            ix = 32 + 8 * (5 * j + a)
            t, c, f, u, z, h, o, w = L[ix : ix + 8]
            if a >= m - 22:
                assert not any(L[ix : ix + 8])
                continue
            assert min(t, c, f, u, z, h, o, w) >= 0 and t > 0 and f + z <= c <= 8 * n
            if j < 3:
                assert u == z == h == 0
            else:
                assert resident == h
                resident += z
                assert resident <= [small, big][j - 3] and u <= c
                assert c + h == result[2][a][0]
            if j:
                assert [o, w] == result[0][a][-2:]
            else:
                assert c == 8 * n
            bills.append([c, f, u, z, h, o, w])
            ct.append(t)
        result.append(bills)
        clocks[-1].append(ct)
    return [n, first, use, small, big, result], clocks


def run(times, inputs):
    logs = []
    answers = []

    def compile_once(*args):
        t = perf_counter_ns()
        exe = build(*args)
        times["binary"] = [perf_counter_ns() - t, exe.stat().st_size]
        return exe

    times["runs"] = []

    def twice(args, input, text):
        previous = None
        for _ in range(2):
            start = system()
            t = perf_counter_ns()
            raw = check_output(args, input=input, text=text)
            wall = perf_counter_ns() - t
            record = [start, system(), wall, []]
            out = []
            marks = []
            for line in raw.splitlines():
                body, *trailing = line.rsplit(None, TAIL)
                marks.append(sha256(body.encode()).hexdigest())
                m, t, peak, s, workspace, *groups = map(int, trailing)
                assert m in (23, 27) and [peak, workspace] == [3 * 16464, 3 * 2058]
                assert t > 0 and s > 0
                A, B = (report(groups[i * WIDTH : (i + 1) * WIDTH], m) for i in (0, 1))
                out.append([m, A[0], B[0]])
                record[-1].append([t, s, A[1], B[1]])
            assert len(out) == 28
            if previous is not None:
                assert previous == [marks, out]
            previous = [marks, out]
            times["runs"].append(record)
        answers.extend(out)
        return raw

    with (
        patch.object(exchange.e, "build", compile_once),
        patch.object(exchange, "check_output", twice),
    ):
        trial = exchange.run(
            {},
            inputs,
            margin=0,
            tight=True,
            fifth=logs,
            depth=6,
            counters=TAIL,
            prefix_limit=None,
        )
    assert json.loads(json.dumps(trial)) == past(50, "exchange")["results"]
    old = past(54, "arrivals")["graphs"]
    graphs = []
    for (key, n, r, *_), (m, A, B), (prior, rounds, _, groups) in zip(
        logs, answers, old, strict=True
    ):
        assert r == m == rounds and list(key) == prior and n == 18750
        for cur, ref in zip((A, B), groups, strict=True):
            assert cur[0] == ref[0]
            assert [[x[0], *x[-2:]] for x in cur[-1][1]] == [
                [x[1], *x[-2:]] for x in ref[3][2]
            ]
        graphs.append([prior, m, [A, B]])
    return graphs
