"""Exact break-even state prices for sequential versus direct fallback."""

from .common import get
from fractions import Fraction as F


def run(times, inputs):
    out = []
    for k, i, t, ok, best, terminal, both, one, states in get("packing"):
        work = states[t] if t in ok else sum(states)
        base = one - 1 - int(t not in ok)
        assert base == both - 2
        direct = 1 + terminal
        out.append([k, i, work, sum(states), base, direct, str(F(direct - base, work))])
    return out
