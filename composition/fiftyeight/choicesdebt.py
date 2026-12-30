"""Changing signed exterior labels after payment on physical word 538."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyseven import outwalk as o
from ..fiftyseven.choicesbase import normalized, past


def evaluate(raw, strict=True):
    out = {}
    doubles = []
    paths = []
    solo = []
    strip = []
    for row in raw.splitlines():
        key, *v = row.split()
        record = list(map(int, v))
        if key == "strip":
            strip.append(record)
        elif key == "double":
            doubles.append(record)
        elif key == "walk":
            paths.append(record)
        elif key == "solo":
            solo.append(record)
        else:
            assert key not in out
            out[key] = record
    if strict:
        assert out["visited"][-1] and out["paired"] == [0, 0]
        assert out["graph"][:2] == [119187, 437588]
        assert strip[-1][-2:] == [248, 248]
    buy = Counter(d for x, y, j, d in doubles)
    return {
        **out,
        "paths": paths,
        "solo": solo,
        "strip": strip,
        "double": doubles,
        "counts": sorted(buy.items()),
    }


def replays(P, pairs, paid, proof):
    single = dict(proof["solo"])
    target = o.s.history(*P, paid)["terminal"]
    durations = {(x, y): d for x, y, j, d in proof["double"] if d >= 0}
    assert len(durations) == len(proof["paths"]) == 55
    out = []
    for x, u, i, a, b, *path in proof["paths"]:
        k = paid[i][0]
        block = [o.decode(pairs, k, r) for r in path]
        block.extend([[k, 2, a, b, u], [k, 1, u, a, b]])
        block.extend(o.decode(pairs, k, -r) for r in reversed(path))
        assert not o.s.ledger(block)
        program = paid[:i] + block + paid[i:]
        receipt = o.s.history(*P, program, {i: i + len(block)})
        assert receipt["terminal"] == target
        allslots = o.s.history(*P, program)["slots"]
        h, _L, D = allslots[i + len(path) + 1]
        assert h == k and x in D and u in D
        d = durations[x, u]
        assert d == len(path) + 1
        e = single[x] + single[u] - d if u in single else None
        out.append([x, u, i, d, e, receipt["debt"]])
    return out


def all_letters(P, pairs, paid):
    schedule = []
    clients = past(57, "outwalk")[0]["words"]
    for x, i, path in clients:
        assert all(abs(q) <= 310 for q in path[:-1]) and x in pairs[abs(path[-1])]
        k = paid[i][0]
        block = [o.decode(pairs, k, r) for r in path + [-r for r in reversed(path)]]
        assert not o.s.ledger(block)
        schedule.append((i, x, block))
    hold = {}
    operations = []
    j = 0
    for i, x, block in sorted(schedule):
        operations.extend(paid[j:i])
        hold[len(operations)] = len(operations) + len(block)
        operations.extend(block)
        j = i
    operations.extend(paid[j:])
    assert not o.s.ledger(operations)
    replay = o.s.history(*P, operations, hold)
    assert replay["terminal"] == o.s.history(*P, paid)["terminal"] and len(hold) == 64
    return {
        "visits": [[i, x, len(B)] for i, x, B in sorted(schedule)],
        "joins": len(operations) // 2,
        "max_stock": replay["peak"],
        "max_debt": replay["debt"],
    }


def run(times=None, inputs=None):
    P, pairs, words, board = o.jobs()
    HERE = Path(__file__).parent
    old = HERE.parent / "fiftyseven"
    prefix = (old / "_bankcut.cpp").read_text().split("int main(")[0]
    code = (HERE / "_choicesdebt.cpp").read_text().replace("// LEGACY_BANKCUT", prefix)
    with TemporaryDirectory() as td:
        prog = Path(td) / "pay"
        check_output(
            [
                "g++",
                "-x",
                "c++",
                "-std=c++17",
                "-O1",
                "-I",
                str(HERE),
                "-I",
                str(old),
                "-o",
                str(prog),
                "-",
            ],
            input=code,
            text=True,
        )
        rows = board.splitlines()
        rows[-1] = rows[-2]
        raw = check_output([prog], input="\n".join(rows) + "\n", text=True)
        a, b = raw.split("coupled\n")
        proof = evaluate(a)
        both = evaluate(b, False)
    return normalized(
        {
            "certificate": proof,
            "joint": replays(P, pairs, words[0], proof),
            "terms": both,
            "visits": all_letters(P, pairs, words[0]),
            "tariffs": [[i, list(pairs[i]), fee] for i, fee in ((142, -5), (259, -8))],
        }
    )
