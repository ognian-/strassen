"""Large projections beyond radius seven on sixteen sites."""

import sys
from pathlib import Path
from subprocess import PIPE, Popen, check_call
from tempfile import TemporaryDirectory

from sympy import Matrix

from . import itinerary as it

JOBS = [(8, 0, 6, 6, 60), (8, 1, 6, 6, 66), (9, 0, 7, 87, 47), (9, 1, 7, 87, 54)]


def lift(trace, n=16):
    z, s = 0, 1
    word = []
    for token in trace:
        i, t = map(int, token.split("."))
        word.append((z + s * i - (s < 0)) % n)
        z = (z + s * (abs(t) - 1)) % n
        s *= 1 if t > 0 else -1
    return word


def recover(trace, r, home, price, rows, rad):
    moves = lift(trace)
    cuts = sorted(set(range(16)) - set(moves))
    rec = {"price": price, "periodic": moves, "cuts": cuts}
    if not cuts:
        return rec
    w = [(i - cuts[0] - 1) % 16 for i in moves]
    play = list(it.walk(8, rows, w))
    p = list(play[-1][3])
    if home:
        while p != sorted(p):
            i = next(i for i in range(15) if p[i] > p[i + 1])
            p[i], p[i + 1] = p[i + 1], p[i]
            w.append(i)
    play = list(it.walk(8, rows, w))
    assert len(w) <= price and max(x[0] for x in play) <= r
    assert not home or play[-1][0] == 0
    cols = [j for j, c in enumerate(rad) if c <= r]
    A = Matrix([[a[j] for j in cols] for _, a, _, _ in play])
    ix = list(A.T.rref()[1])
    assert len(ix) == len(cols)
    rec.update(word=w, record=ix, det=abs(int(A[ix, :].det(method="domain-ge"))))
    return rec


def run(times, inputs):
    result = {r: {"cap": r, "exclusions": [], "candidates": []} for r in (8, 9)}
    rad = [r for r, _ in it.om.geometric(8)]
    rows = it.setup(8)[3]
    packets = [
        (8, len(rad), len(rows), *rad),
        *((w, *v) for w, v in rows.items()),
        *JOBS,
    ]
    data = "".join(" ".join(map(str, p)) + "\n" for p in packets)
    with TemporaryDirectory() as root:
        exe = Path(root) / "check"
        check_call(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-march=native",
                str(Path(__file__).with_name("_itinerary.cpp")),
                "-o",
                str(exe),
            ]
        )

        def take():
            line = next(stream)
            print(line.strip(), file=sys.stderr, flush=True)
            return line.split()

        with Popen([exe, "--tighten"], stdin=PIPE, stdout=PIPE, text=True) as proc:
            proc.stdin.write(data)
            proc.stdin.close()
            stream = iter(proc.stdout)
            for r, mode, _, _, price in JOBS:
                row = result[r]
                case, m, u, d, how, _ = take()
                assert case == "case" and [int(m), int(u), int(how)] == [8, r, mode]
                assert int(d) == sum(c <= r for c in rad)
                what, *projection = take()
                assert what == "projection"
                while True:
                    kind, *choice = take()
                    if kind == "excluded":
                        assert not choice or int(choice[0]) == price
                        row["exclusions"].append([mode, price, *map(int, projection)])
                        break
                    assert kind == "candidate" and int(choice[0]) == price
                    rec = recover(choice[1:], r, mode, price, rows, rad)
                    print(rec, file=sys.stderr, flush=True)
                    row["candidates"].append({"mode": mode, **rec})
                    price -= 1 + mode
            assert not list(stream)
            assert proc.wait() == 0
    return {"eight": list(result.values())}
