"""Unequal cyclic parts and safe truncation for bounded future budgets."""

from itertools import combinations_with_replacement
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..nineteen.wires import build, certificate, partition, w


def forecasts(fixed):
    histories = []
    for a, b in combinations_with_replacement(fixed, 2):
        p = w.multiply(w.coeff(*a, 1), w.coeff(*b, 1))
        histories.append(((a, b), p))
    checks = []
    examples = []
    for bound in range(5):
        prices = {}
        truncated = {}
        found = None
        for key, p in histories:
            code = (sum(p), *p[: bound + 1])
            score = tuple(w.pilot.ceil_ratio(sum(p), sum(p[: k + 1])) for k in range(bound + 1))
            future = []
            for a in fixed:
                q = w.coeff(*a, 1)
                full = w.multiply(p, q)
                short = w.multiply(code[1:], q)
                for k in range(bound + 1):
                    cost = w.pilot.ceil_ratio(sum(full), sum(full[: k + 1]))
                    if cost != w.pilot.ceil_ratio(code[0] * sum(q), sum(short[: k + 1])):
                        raise ArithmeticError("truncation")
                    future.append(cost)
            if truncated.setdefault(code, future) != future:
                raise ArithmeticError("decoder")
            old, vals = prices.setdefault(score, (key, future))
            if vals != future and not found:
                j = next(i for i, v in enumerate(vals) if v != future[i])
                found = [
                    old,
                    key,
                    score,
                    fixed[j // (bound + 1)],
                    j % (bound + 1),
                    vals[j],
                    future[j],
                ]
        checks.append(
            [bound, len(prices), len(truncated), len({tuple(v) for v in truncated.values()})]
        )
        examples.append(found)
    return dict(checks=checks, examples=examples)


def run(times, inputs):
    seeds = {}
    for (m, r), h in w.profiles().items():
        if m > 1:
            seeds.setdefault(w.profile(partition(h)), h)
    fixed = sorted((c, r) for c, r, k in seeds if not k)
    choices = sorted({(c, r) for c, r, k in seeds if k and c != 18})
    menus = []
    for c, r in choices:
        levels = sorted(k for a, b, k in seeds if (a, b) == (c, r) and k)
        assert levels == list(range(1, levels[-1] + 1))
        menus.append((c, r, levels[-1]))
    with TemporaryDirectory() as d:
        raw = check_output(
            [build(d, "wires", Path(__file__).parent)],
            input="".join(f"{c} {r} 0\n" for c, r in fixed)
            + "".join(f"{c} {r} {k}\n" for c, r, k in menus),
            text=True,
        )
    records = [list(map(int, line.split())) for line in raw.splitlines()]
    assert all(t == comb(len(fixed) + n - 3, n - 2) for n, t, *_ in records)
    hit = None
    if len(records[-1]) > 2:
        n, t, k, x, c, r, y, *ids = records[-1]
        hit = certificate([(*fixed[i], 0) for i in ids] + [(18, 17, x), (c, r, y)], seeds, k)
    return dict(fixed=fixed, menus=menus, records=records, example=hit, future=forecasts(fixed))
