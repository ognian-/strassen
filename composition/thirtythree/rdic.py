"""Recolour tied actions while holding the predecessor packets fixed."""

from ..thirtyone.rdic import engine, reach, solve
from .common import get


def run(times, inputs):
    rows, offers, opt = engine(3)
    keys = reach(rows, offers, credits=3)
    result = []
    for addr in [10854, -1]:
        targets = {
            tuple(k)
            for row in get("rdic")
            for k, i, *_ in row["triangles"]
            if i == addr
        }
        group = {}
        for (k, i), bits in keys.items():
            if addr >= 0 and i != addr:
                continue
            u = group.setdefault((k, addr), [0] * 4)
            for t, v in enumerate(bits):
                u[t] |= v
        checks = 0

        def filter_(k, blocks):
            if k not in targets:
                return True
            masks = {
                sum(1 << j for j, v in enumerate(blocks) if v[t] >> i & 1)
                for t in range(4)
                for i in range(max(q[t] for q in blocks).bit_length())
            }
            forbidden = {3, 5, 6} <= masks and len(blocks) == 3
            nonlocal checks
            checks += 1
            return not forbidden

        base = solve(group, offers, opt)
        test = solve(group, offers, opt, filter_)
        result.append(
            dict(
                addr=addr,
                base=base["width"],
                after=test["width"],
                checks=checks,
                changed=[z for z in test["blocks"] if z[0] in targets],
            )
        )
    return result
