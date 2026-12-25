"""A new testing order after the frozen gate bit failed on the held panel."""

import json
from collections import Counter
from functools import cache
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fortysix.compiler import graph
from ._forests import identify, number
from ._programs import programs
from ._ties import replay


def passive(p):
    F, L, E, V = graph(p)
    rows = []
    trace = []

    def record(m):
        response = []
        for i, y in E(m):
            response.append([i, p["ops"][i - 19], sorted(L(y).items())])
        rows.append((m, response))

    @cache
    def test(m, d):
        if not d:
            return True
        record(m)
        for i, u in E(m):
            trace.append((m, i))
            if test(u, d - 1):
                return True
        return False

    record(F)
    choices = [i for i, y in E(F) if test(y, 6)]
    for f in (L, E, V, test):
        f.cache_clear()
    return choices, trace, rows


def run(times, inputs):
    panel = json.loads((inputs / "smooth.json").read_text())
    _, triples, new, moves, *_ = programs()
    assert panel["sources"] == moves
    training = {
        r[0] for r in json.loads((inputs / "lookahead.json").read_text())["rows"]
    }
    cases = triples + new
    ambiguities = []
    for i, j in [(25, 295), (2479, 2500)]:
        h = passive(cases[i])
        assert passive(cases[j]) == h
        U, V = (panel["rows"][k][5] for k in (i, j))
        assert U and V and not U & V
        ambiguities.append(
            [i, j, U, V, h[0], len(h[1]), len(h[2]), sum(len(u) for _, u in h[2])]
        )
    words = []
    ids = []
    for j, t in enumerate(cases):
        ids.append(number(identify(t)))
        words.extend((j, len(t["outputs"])))
        for _, a, b in t["ops"]:
            words.extend((abs(a), abs(b)))
        words.extend(map(abs, t["outputs"]))
    with TemporaryDirectory() as d:
        exe = Path(d) / "focus"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_name("focus.cpp")),
                "-o",
                str(exe),
            ]
        )
        result = check_output([str(exe)], input=" ".join(map(str, words)), text=True)
    stats = [[Counter() for _ in range(15)] for _ in range(4)]
    examples = {}
    rowcount = 0
    for j, line in enumerate(result.splitlines()):
        it = iter(map(int, line.split()))
        assert next(it) == j
        old = panel["rows"][j]
        assert old[0] == j
        i = (
            0
            if j in training
            else 1
            if j < len(triples)
            else 2 + (j - len(triples)) // 512
        )
        used = {}
        tests = []
        for k, r in enumerate(stats[i]):
            work, q, pay, bit, loss, c, n = (next(it) for _ in range(7))
            path = tuple(next(it) for _ in range(n))
            if c >= 0:
                if path not in used:
                    used[path] = replay(cases[j], path)
                assert used[path] == c
                r["gained"] += old[9][0][-2] < 0
                r["regret"] += c - old[4]
            else:
                r["lost"] += old[9][0][-2] >= 0
            if k >= 8:
                assert bool(old[6] >> (k - 2) & 1) == (c >= 0)
                if k in (8, 13):
                    prev = old[9][0 if k == 8 else 1]
                    assert c == prev[6] and path == tuple(panel["paths"][prev[-1]])
            elif old[5]:
                assert bit == bool(old[5] & 1) and loss != 0
            tests.append((c, path))
            r["edges"] += work
            r["probes"] += q
            r["target_edges"] += pay
            r["read"] += bit
            r["success"] += c >= 0
            r["initial"] += loss == 0
            r["later"] += loss > 0
            examples.setdefault(
                (i, k, 0 if loss == 0 else 1 if loss > 0 else 2 if c >= 0 else 3),
                [j, work, loss, c, path],
            )
        assert next(it, None) is None and tests[0] == tests[1]
        rowcount += 1
    assert rowcount == len(cases)
    return {
        "passive": ambiguities,
        "groups": stats,
        "examples": sorted(examples.items()),
        "ids": ids,
    }
