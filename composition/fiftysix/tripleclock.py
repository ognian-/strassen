"""Pack the 105 triples, instrument forward and reversed physical predecessor orders."""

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

WIDTH = 11 + 22 + 30 * 8
TAIL = 1 + 4 + 4 * WIDTH


def build(folder, stem, source):
    # Compile the original solver with only its measurement hook changed.
    jet = past(55, "jetgates")
    codes = bytes.fromhex(jet["packed"])
    dictionary = bytes(q for r in jet["dictionary"] for q in r)
    assert len(codes) == 1801 and len(dictionary) == 315
    Path(folder, "_packed.hpp").write_text(
        "".join(
            "constexpr unsigned char "
            + name
            + "[]={"
            + ",".join(map(str, row))
            + "};\n"
            for name, row in (("codes", codes), ("dict105", dictionary))
        )
    )
    orig = Path(__file__).parents[1] / "fiftyfour"
    text = (orig / "extend.cpp").read_text()
    assert text.count('#include "_activated.hpp"') == text.count("gate.make(s);") == 1
    text = text.replace('#include "_activated.hpp"', '#include "_triple.hpp"').replace(
        "gate.make(s);", "gate.make(s,table);"
    )
    text = text.replace("Activated groups[2];", "Compared groups[4];")
    anchor = "    for (auto &group : groups)\n#ifdef MEASURE_ARRIVALS"
    assert text.count(anchor) == 1
    text = text.replace(
        anchor,
        """    for (int j=0;j<2;j++)
      groups[2+j].order.assign(groups[j].order.rbegin(),groups[j].order.rend());
"""
        + anchor,
    )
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
            folder,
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
    clocks = [sample, L[6:11], L[11:33], []]
    assert min(clocks[1]) > 0 and min(clocks[2]) >= 0
    result = []
    for j in range(6):
        bills = []
        ct = []
        resident = 0
        for a in range(5):
            ix = 33 + 8 * (5 * j + a)
            t, c, f, u, z, h, o, w = L[ix : ix + 8]
            if a >= m - 22:
                assert not any(L[ix : ix + 8])
                continue
            assert min(t, c, f, u, z, h, o, w) >= 0 and t > 0 and f + z <= c <= 8 * n
            if j < 3 or j == 5:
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
    assert result[1] == result[-1]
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
                series = [
                    report(groups[i * WIDTH : (i + 1) * WIDTH], m) for i in range(4)
                ]
                out.append([m, *[x[0] for x in series]])
                record[-1].append([t, s, *[x[1] for x in series]])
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
    graphs = []
    for (key, n, r, *_), (m, *lanes), (prior, rounds, G) in zip(
        logs, answers, past(55, "predecessors"), strict=True
    ):
        assert r == m == rounds and list(key) == prior and n == 18750
        for g, forward, back in zip(G, lanes[:2], lanes[2:], strict=True):
            assert forward[:-1] == g[:-1] and forward[-1][:-1] == g[-1]
            assert back[-1][:3] == g[-1][:3]
        graphs.append([prior, m, lanes])
    return graphs
