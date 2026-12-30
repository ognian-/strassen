"""Generate mixed-game inputs from the two original physical charts."""

from pathlib import Path
from subprocess import check_output

from ..liv_pilot.frames import START, VALUES, G, L, change, record

OUTCOMES = {
    (L, 0): [7, 11, 13, 17, 19, 23],
    (L, 1): [7, 11, 13, 17, 19, 23],
    (G, 0): [3, 5, 7, 11, 23, 4, 8],
    (G, 1): [17, 19, 23],
}


def grammar(m):
    states = [START]
    for s in states:
        for i in range(10):
            t = change(m, s, i)
            if t not in states:
                states.append(t)
    return states, [[states.index(change(m, s, i)) for i in range(10)] for s in states]


def price(q, x, w, j):
    return min(w, 2) + (
        1 + 8 * w
        if not j
        else 6 - 3 * (q == j) + 2 * abs(x - VALUES[j - 1]).bit_length()
    )


def check():
    from ..fiftyfour._lagproof import word

    assert tuple(VALUES) == (2, 3, 5, 7, 11, 13, 17, 19, 23)
    for q in range(1, 10):
        for x in range(256):
            for j in range(10):
                assert price(q, x, 1, j) == 1 + len(record(q, x, j))
        for w in [2, 4]:
            for x in [0, 23, 38, 55, 255, 256, 2 ** (8 * w) - 1]:
                piece = tuple(x.to_bytes(w, "big"))
                for j in range(10):
                    assert price(q, x, w, j) == len(word(q, True, piece, j))


def build(tmp):
    source = Path(__file__).with_name("_runprice.cpp")
    binary = Path(tmp) / "runprice"
    check_output(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-Wall",
            "-march=native",
            str(source),
            "-o",
            str(binary),
        ]
    )
    return binary


def jobs(binary, chart, queries):
    """Run all queries on one physical graph. Reject partial native traces."""
    states, A = grammar(chart)
    code = [len(states)]
    for s, row in zip(states, A, strict=True):
        code.extend([s[1], *row])
    code.append(len(queries))
    for j in queries:
        code.extend(j)
    data = check_output([str(binary)], input=" ".join(map(str, code)), text=True)
    records = []
    for line in data.splitlines():
        p, *tail = line.split()
        if p == "job":
            assert int(tail[0]) == len(records)
            records.append([])
        else:
            if p == "limit":
                raise AssertionError(
                    f"unfinished mixed-width query {chart}/{len(records) - 1}"
                )
            assert p in ("l", "u", "z", "t") and records
            records[-1].append([p, *map(int, tail)])
    assert len(records) == len(queries) and all(records)
    return records
