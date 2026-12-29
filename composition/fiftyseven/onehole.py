"""Install the comparison probes before a single deletion is announced."""

from itertools import combinations
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from ._ratios import bits, demands
from .closing import compile_solver
from .fixedstars import format_board, valid

REQUIRES = ("fixedstars",)


def extras(p, D):
    # Every port labelling is allowed. At most one triple can fail,
    # and its missing label must then be the distinguished even neighbour.
    pairs = list(combinations(range(4), 2))
    t = []
    for h in range(4):
        edges = [i for i, e in enumerate(pairs) if h not in e]
        B = []
        for v in D:
            r = sum(1 << (8 * edges[i // (p - 3)] + i % (p - 3)) for i in bits(v))
            B.append(r)
        t.append(" ".join(map(str, (len(B), *B))))
    return "\n".join(t) + "\n"


def solve(p, binary):
    Q, _, D, _ = demands(p, 4)
    T = demands(p, 3)[2]
    raw = check_output(
        [binary, "39", "one"], text=True, input=format_board(p, Q, D) + extras(p, T)
    )
    final = raw.splitlines()[-1].split()
    assert final[0] == "end"
    price, mask, *progress = map(int, final[1:])
    assert mask
    h = int(raw.splitlines()[-2].split()[-1])
    indices = [(p - 3) * (i // 8) + (i % 8) for i in bits(mask)]
    even = max(h, 0)
    fee, coverage = valid(p, 4, Q, indices, True, even)
    assert price == fee
    return {
        "vertex": p,
        "price": fee,
        "even_neighbor": even,
        "exception": h,
        "coverage": coverage,
        "probes": [Q[i] for i in indices],
        "work": progress,
    }


def run(times, inputs):
    evidence = get("fixedstars", inputs)
    result = []
    with TemporaryDirectory() as h:
        binary = compile_solver(h, "_stars")
        for p in (5, 7, 11):
            a, b = [
                v["cycles"] for v in evidence if v["vertex"] == p and v["degree"] == 4
            ]
            t = solve(p, binary)
            assert a <= t["price"] <= b
            result.append(t)
    return result
