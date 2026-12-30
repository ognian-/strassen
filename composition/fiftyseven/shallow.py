"""Recover completed open and closed searches. Optional fresh full traversal."""

from pathlib import Path
from tempfile import TemporaryDirectory

from ..fiftysix import highroute, homeward
from ._queries import parse
from .closing import compile_solver, decode, it, witness
from .interleave import example, inputs_for_five, representatives

FILES = Path(__file__).with_name("receipts")
REQUESTS = ((10, 2, 35), (10, 0, 35), (11, 0, 34), (11, 2, 35))
CHECK = (11, 65, 42, 4_000_000_000)


def records():
    rows = []
    for path in (
        "open35.log.txt",
        "open34Q.log.txt",
        "open11.log.txt",
        "bestcap.log.txt",
    ):
        for line in (FILES / path).read_text().splitlines():
            cap, mode, length, nodes, status = line.split()
            assert status == "excluded" and int(nodes) > 0
            rows.append(list(map(int, (cap, mode, length, nodes))))
    assert tuple(tuple(x[:3]) for x in rows) == (*REQUESTS, CHECK[:3])
    return rows


def insurance():
    rows, words, _ = inputs_for_five()
    trial = (5, 36, 2, 13, 12_000_000_000, 4)
    [(meta, hits)] = parse(
        representatives(words, 5), [trial], (FILES / "m5_36.sol.txt").read_text()
    )
    assert meta[6] == "hit" and len(hits) == 4
    return example(rows, *hits[0], 5, 36)


def run(times, inputs):
    # A missing line in the interrupted Q stream cannot tighten either bound.
    results = records()
    upper = {10: highroute.UNIT[10], 11: homeward.UPPER[1][2]}
    actual = {str(r): witness(8, w, r, closed=False) for r, w in upper.items()}
    assert all(t["index"] == 1 for t in actual.values())
    return {
        "completed": results,
        "open_upper": actual,
        "rational_lower": [36, 35],
        "integral_lower": [36, 36],
        "insured_after_five": insurance(),
    }


def fresh(pending=False):
    """Repeat the long native jobs, or start just the unfinished question."""
    rows = records()
    with TemporaryDirectory() as h:
        f = compile_solver(h, "_highroute", Path(__file__).parents[1] / "fiftysix")
        if pending:
            return list(it.inquiry(8, f, [(11, 0, 35, 13_000_000_000)]))
        for cap, m, l, n in rows[:-1]:
            [line] = list(it.inquiry(8, f, [(cap, m, l, n)]))
            assert line.split() == [str(cap), str(m), str(l), str(n), "excluded"]
        [a] = list(decode(8, compile_solver(h), [CHECK]))
        assert a["nodes"] == rows[-1][-1] and a["status"] == "excluded"
    return rows


if __name__ == "__main__":
    print(fresh())
