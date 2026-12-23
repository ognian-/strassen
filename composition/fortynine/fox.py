"""Strict-improvement separators for every seven-purchase, with and without the denominator adjustment."""

from fractions import Fraction as F
from math import comb

from ..fortyeight.fox import ins
from .common import old, past


def rules(H, banks, pt, ratio):
    w = ins.direction(*map(F, pt))

    def val(row):
        return abs(ins.old.f.x.x.dot(row, w))

    A = []
    for h in H:
        (r,) = ins.old.extra([h])
        A.append(val(r))
    for i, S in enumerate(banks):
        G = list(map(val, ins.old.f.bank() + ins.old.extra(sorted(S))))
        for k, m in [(-1, max(G))] + [
            (k, v) for k, v in enumerate(A) if v > max(G) and H[k] not in S
        ]:
            need = 5 - sum(v > ratio * m for v in G)
            if need <= int(k >= 0):
                continue
            bits = sum(
                1 << j for j, v in enumerate(A) if H[j] not in S and v > ratio * m
            )
            yield bits, need + 2, k, i


def sieve(n, tests):
    tests = sorted(tests, key=lambda p: (p[2] >= 0, p[0].bit_count() - p[1]))
    survivors = []
    nodes = 0

    def visit(a, m, r):
        nonlocal nodes
        nodes += 1
        left = ((1 << n) - 1) ^ ((1 << a) - 1)
        for mask, need, k in tests:
            if k >= 0 and not m >> k & 1:
                continue
            if (mask & m).bit_count() + min(r, (mask & left).bit_count()) < need:
                return
        if not r:
            survivors.append([i for i in range(n) if m >> i & 1])
            return
        for i in range(a, n - r + 1):
            visit(i + 1, m | 1 << i, r - 1)

    visit(0, 0, 7)
    return nodes, survivors


def run(times, inputs):
    log = old("fox")
    H, _, banks = ins.covers()
    ratio = F(log["price"])
    tests = {}
    steps = []
    points = (
        [row[0] for row in log["steps"]]
        + [r["point"] for r in past(46, "fox")]
        + [r[:2] for r in past(45, "fox")["log"]]
    )
    from ..fortysix._cover import certify
    from ..fortysix.fox import vertex

    checks = []
    full = []
    assert points
    for j in range(80):
        if j == len(points):
            proof = certify(full[0], ratio)
            checks.append(proof)
            if not proof[3]:
                break
            _, x, y, *_ = vertex(proof[1], proof[2])
            points.append([str(x), str(y)])
        row = [points[j]]
        for mask, num, k, i in rules(H, banks, row[0], ratio):
            tests.setdefault((mask, num, k), (j, i))
        simple = [t for t in tests if t[-1] < 0]
        cost, pool = sieve(len(H), simple)
        work, full = sieve(len(H), tests)
        steps.append([j, len(simple), cost, len(pool), len(tests), work, len(full)])
        if not full:
            break
    return dict(
        total=comb(len(H), 7),
        steps=steps,
        cuts=[[m, n, k, *v] for (m, n, k), v in tests.items()],
        points=points,
        checks=checks,
        remaining=full,
    )
