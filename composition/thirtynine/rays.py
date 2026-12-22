"""Resolve remaining kernels after two of the five instruments are lost."""

from collections import Counter
from ..thirtyone.pencil import basis, det, forms, kernel, project, f, extra
from .common import past
from ..thirtyeight.common import get


def run(times, inputs):
    panel = get("fox", inputs)
    H = list(map(tuple, panel["instruments"]))
    banks = [set(map(tuple, s)) for s, *_ in past(35, "fox")["repairs"]]
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    packet = []
    p = 1000003
    for pair, width, n, count, residual, (_, _, left) in panel["checks"]:
        rows = [f.bank() + extra(sorted(S | {H[k] for k in pair})) for S in banks]
        rows = [v for v in rows if len(v) == width]
        assert len(rows) == n
        proofs = {}
        hist = Counter()
        unresolved = []
        for i, cut in left:
            U = [v for j, v in enumerate(rows[i]) if j not in cut]
            B = basis(U, p)
            if len(B) == 1:
                if all(
                    any(
                        det([sum(x * y for x, y in zip(row, B[0])) % p for row in T])
                        % p
                        for T in blocks
                    )
                    for blocks in forms(p)
                ):
                    hist["det"] += 1
                    continue
                rank, u = kernel(U)
                assert rank == 1
                if all(a == b and z > 0 for (a, b), z in zip(f.x.f.MONOMIALS, u) if z):
                    if u not in proofs:
                        proofs[u] = project(u, planes)
                    hist["ray"] += 1
                    continue
            hist["open" + str(len(B))] += 1
            unresolved.append([i, cut])
        packet.append([pair, width, hist, list(proofs.items()), unresolved])
    return packet
