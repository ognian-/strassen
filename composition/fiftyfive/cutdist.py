"""Minimum total edits at minimum reserve, including all width-five and paid starts."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfour._excess import Near, corridor
from ..fiftythree._cut import check, preprocess, source, table
from ..fortyseven.common import past


def emit(data, p):
    machine = Near(corridor(data, p, 1))
    low = Near(corridor(data, p, 0))
    low.front = [low.total]
    optimum = machine.conv(low)
    lines = [[len(machine.nodes), machine.total, optimum]]
    for row in machine.nodes:
        lines.append(
            [len(row), *(z for x, v in row for z in [x >> 64, x % (2**64), v])]
        )
    return machine, lines


def word(machine, rank):
    u = machine.total
    assert 0 <= rank < machine.sizes[u]
    result = []
    while u != 1:
        for x, v in machine.nodes[u]:
            if rank < machine.sizes[v]:
                result.append(x)
                u = v
                break
            rank -= machine.sizes[v]
    return result


def trace(M, S, l, p, bill, ranks):
    X = word(M, ranks[0])
    assert check(S, l, p, X) == bill
    old = X
    moves = []
    for h in ranks[1:]:
        Y = word(M, h)
        delta = [
            (i, x & ~y, y & ~x)
            for i, (x, y) in enumerate(zip(X, Y, strict=True))
            if x != y
        ]
        a, x, y = delta[0]
        b = delta[-1][0]
        assert x.bit_count() == y.bit_count() == 1
        assert delta == [(i, x, y) for i in range(a, b + 1)]
        fee = check(S, l, p, Y) - bill
        assert fee in (0, 1)
        moves.append([a, b, x.bit_length() - 1, y.bit_length() - 1, fee])
        X = Y
    return old, X, moves


def one(exe, S, data, p, paid, case, reachable):
    lines = [[int(paid)]]
    graphs = []
    for side in data:
        M, program = emit(side, p)
        graphs.append(M)
        lines.extend(program)
    if paid:
        L = Near(corridor(data[1], p, 0))
        pair = {tuple(word(L, j)): j for j in range(L.sizes[L.total])}
        for z in pair:
            assert bool(z[33] & 16) != bool(z[33] & (1 << 14))
            other = z[:33] + (z[33] ^ 16 ^ (1 << 14),) + z[34:]
            lines.append([pair[other], int(bool(z[33] & (1 << 14)))])
    msg = "".join(" ".join(map(str, row)) + "\n" for row in lines)
    report = check_output([exe], input=msg, text=True)
    stats, arcs, x, y, *counts = [
        list(map(int, t.split())) for t in report.splitlines()
    ]
    assert sum(r[3] for r in counts) == stats[0] * stats[1]
    if paid:
        assert stats[-2:] == [864120, 673578]
        assert not any(reachable)
    else:
        assert sum(r[3] for r in counts if r[1] < 100) == reachable[0]
        assert reachable[-1] == stats[0] * stats[1]
    hist = Counter()
    changed = Counter()
    for c, u, v, n in counts:
        hist[min(u, v) if paid else (u if u < 100 else v)] += n
        if paid or u == 100:
            changed[v if not paid else min(u, v)] += n
    before = []
    after = []
    moves = []
    final = []
    for l, ranks in enumerate([x, y]):
        X, Y, edits = trace(graphs[l], S, l, p, case["bills"][l], ranks)
        before.append(X)
        after.append(Y)
        moves.append(edits)
        final.append(check(S, l, p, Y) - case["bills"][l])
    assert sum(map(len, moves)) == max(changed) and sum(final) == int(paid)
    assert all(not b & ~a for a, b in zip(*after, strict=True))
    return {
        "sizes": stats,
        "directed": arcs,
        "joint": counts,
        "sharp": sorted(hist.items()),
        "positive": sorted(changed.items()),
        "farthest": {"start": before, "moves": moves, "end": after, "final": final},
    }


def run(times, inputs):
    result = {}
    K = past(53, "compiler")
    C = past(54, "serialcuts")
    with TemporaryDirectory() as tmp:
        exe = str(Path(tmp) / "prices")
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                str(Path(__file__).with_name("_cutdist.cpp")),
                "-o",
                exe,
            ]
        )
        for i, (program, cap, S, P) in enumerate(source()):
            if i not in (0, 2):
                continue
            data = [preprocess(table(S, l)) for l in range(2)]
            for j in [4, 5, 8] if i == 0 else [10]:
                r = C[i]["cases"][j]["reachable"]
                a = one(
                    exe, S, data, P[j + 1], i == 0 and j == 8, K[i]["cases"][j + 1], r
                )
                result[f"{program}/{cap}/{j}"] = a
    return result
