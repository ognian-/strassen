"""Fixed decision panels versus identifying every relative unit on all four ports."""

from itertools import combinations
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from ._ratios import bits, menu, words
from .closing import compile_solver
from .fixedstars import format_board


REQUIRES = ("fixedstars", "choosestar", "onehole", "carried")


def recover(p, binary):
    Q = menu(p, 4)
    B = words(p, 4, Q, tuple(range(4)))
    D = sorted(
        {a ^ b for G in B.values() for (_, a, _), (_, b, _) in combinations(G, 2)},
        key=lambda x: (x.bit_count(), x),
    )
    assert 0 not in D
    s = check_output([binary, "39"], text=True, input=format_board(p, Q, D))
    price, mask, *visits = map(int, s.splitlines()[-1].split()[1:])
    assert mask
    ids = [(p - 3) * (i // 8) + i % 8 for i in bits(mask)]
    K = sum(1 << j for j in ids)
    assert sum(Q[i][-1] for i in ids) == price and all(x & K for x in D)
    assert len({(i, h & K) for i, G in B.items() for _, h, _ in G}) == (p - 1) ** 3
    return {
        "vertex": p,
        "cost": price,
        "work": visits,
        "demands": len(D),
        "probes": [Q[i] for i in ids],
    }


def account(probes, p, labels, C):
    # The i and j symbols are neighbours of the centre p.
    paid = []
    for i, j, r, t in probes:
        a, b = labels[i], labels[j]
        if a > b:
            a, b = b, a
            r = pow(r, -1, p)
        k, g = C[p, a, b, r]
        assert t == [0, 0, 1, 2, 2][k]
        paid.append(g)
    return [len(paid), sum(paid), max(paid)]


def run(times, inputs):
    S = get("fixedstars", inputs)
    H = get("onehole", inputs)
    C = {
        (p, a, b, r): (k, g)
        for p, a, b, r, k, _, _, g, _, _ in get("carried", inputs)["edges"]
    }
    A = get("choosestar", inputs)
    out = []
    with TemporaryDirectory() as h:
        f = compile_solver(h, "_stars")
        for p in (5, 7, 11):
            a, c = [t for t in S if t["degree"] == 4 and t["vertex"] == p]
            (b,) = [t for t in H if t["vertex"] == p]
            d = recover(p, f)
            labels = [i for i in (2, 3, 5, 7, 11) if i != p]
            L = labels.copy()
            j = b["even_neighbor"]
            L[0], L[j] = L[j], L[0]
            d["gates"] = [
                account(z["probes"], p, frame, C)
                for z, frame in [(a, labels), (b, L), (c, labels), (d, labels)]
            ]
            out.append(d)
    return {
        "recovery": out,
        "installed_totals": [
            sum(t["cycles"] for t in S if t["degree"] == 4 and not t["installed"]),
            sum(t["price"] for t in H),
            sum(t["cycles"] for t in S if t["installed"]),
            sum(t["cost"] for t in out),
        ],
        "adaptive": sum(t["cycles"] for t in A if t["degree"] == 4),
    }
