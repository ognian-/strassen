"""Ninth-cycle calibration via a count on the unsplit cubic core."""

from itertools import combinations_with_replacement
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from sympy import Matrix

from ..fiftyseven.closing import compile_solver
from ..fiftyseven.skeleton import bridgeless, direct, matrix
from ..fortyseven.common import past

HERE = Path(__file__).parent
FILES = HERE / "receipts"


def chains(signed):
    # At most 512 is possible. Only values >=89 can affect an unresolved test.
    seen = [set() for _ in range(10)]
    found = {}

    def visit(chain):
        i = len(chain)
        pool = tuple(sorted(chain))
        if chain[-1] >= 89:
            v = chain[-1]
            if v not in found or len(found[v]) > i:
                found[v] = chain
        if i < 10:
            if pool[-1] << (10 - i) < 89 or pool in seen[i]:
                return
            seen[i].add(pool)
        if i == 10:
            return
        need = 1 + (88 >> (9 - i))
        # Signed chains may append a *smaller* intermediate when
        # the previous maximum already clears the growth cutoff.
        if pool[-1] >= need:
            need = 1
        follow = {
            u + v for u, v in combinations_with_replacement(pool, 2) if u + v >= need
        }
        if signed:
            follow.update(
                v - u
                for u, v in combinations_with_replacement(pool, 2)
                if v - u >= need
            )
        for t in sorted(follow.difference(pool)):
            if signed or t > pool[-1]:
                visit((*chain, t))

    visit((1,))
    return found


def read(b, low):
    docs = (FILES / f"cycles{b}.txt").read_text().splitlines()
    out = {}
    counts = {}
    for line in docs:
        tag, *w = line.split()
        w = list(map(int, w))
        if tag == "counts":
            checked, cores, tested = w
        elif tag == "match":
            counts[w[0]] = w[1]
        elif tag == "cores":
            assert w == [cores, tested]
        elif tag == "odd":
            assert counts[w[0]] == w[1]
        else:
            assert tag == "det"
            v, n, C, S, k, *flat = w
            out[v] = (n, C, S, k, flat)
    assert sum(counts.values()) == cores * comb(2 * b - 3, b - 2)
    assert (
        sum(n for k, n in counts.items() if k >= low and (k % 2 or k >= 2 * low))
        == tested
    )
    assert sum(a[0] for a in out.values()) == tested << b
    return {
        "visits": checked,
        "cores": cores,
        "colours": sum(counts.values()),
        "passed": tested,
        "matches": sorted(counts.items()),
    }, out


def run(times, inputs):
    prev = past(57, "skeleton")
    stages = []
    for b, low in [(7, 0), (8, 53), (9, 89)]:
        row, out = read(b, low)
        stages.append(row)
        if b <= 8:
            spec = prev["levels"][b - 2]
            assert spec["cores"] == row["cores"]
            assert spec["odd"] == [[k, n] for k, n in row["matches"] if k % 2]
            assert {d: n for d, n, *_ in spec["witnesses"] if d % 2 and d >= low} == {
                d: r[0] for d, r in out.items() if d % 2 and d >= low
            }
            if b == 7:
                assert {d: n for d, n, *_ in spec["witnesses"]} == {
                    d: r[0] for d, r in out.items()
                }
    plain = chains(False)
    signed = chains(True)
    rows = []
    for p in range(89, 258, 2):
        if any(p % v == 0 for v in range(2, p)):
            continue
        if p in (97, 127):
            continue
        hits = sorted(v for v in out if v and not v % p)
        modes = [
            min(
                (c for x, c in m.items() if not x % p),
                key=lambda c: (len(c), c[-1]),
                default=None,
            )
            for m in (plain, signed)
        ]
        if p in out:
            _, C, S, k, flat = out[p]
            E = list(zip(flat[::2], flat[1::2], strict=True))
            assert len(E) == 24 and C.bit_count() == 8 and bridgeless(16, E)
            M = Matrix(matrix(E, C, S))
            assert abs(M.det(method="domain-ge")) == p
            proof = [C, S, k, flat, direct(p, M)]
        else:
            proof = []
        rows.append([p, hits, *modes, proof])
    return {
        "levels": stages,
        "comparison": rows,
        "high": [
            [v, a[0]]
            for v, a in sorted(out.items())
            if (v % 2 and v >= 89) or (not v % 2 and v >= 178)
        ],
    }


def native():
    with TemporaryDirectory() as h:
        f = compile_solver(h, "_orients", HERE)
        for b, low in [(7, 0), (8, 53), (9, 89)]:
            data = check_output([f, str(b), str(low)])
            assert data == (FILES / f"cycles{b}.txt").read_bytes()
            print(b, "verified")


if __name__ == "__main__":
    native()
