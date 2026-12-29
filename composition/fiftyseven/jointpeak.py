"""Choose an ordering with a specified second origin and control both peaks."""

from collections import Counter

from ..fiftysix.highroute import next_step
from ..fiftysix.itinerary import setup
from ..fiftysix.rebase import evaluate
from ..fortyseven.common import get
from ._traces import prerequisites
from .closing import witness

REQUIRES = ("allreturns",)


def best(m, w, split):
    """Minimax path on ideals through split, retaining both inversion counts."""
    n = 2 * m
    last = (1 << len(w)) - 1
    assert 0 < split < last
    home = tuple(range(n))
    p = home
    h = 0
    before = tuple(prerequisites(m, w))
    for k, x in enumerate(w):
        if split >> k & 1:
            assert before[k] & ~split == 0
            p, h = next_step(p, x, h)
    q = tuple(p.index(i) for i in home)
    # From the second origin the original identity represents p^{-1}.
    layer = {0: (h, (), home, q, 0, h)}
    for t in range(len(w)):
        further = {}
        for mask, (cost, word, a, b, u, v) in layer.items():
            left = (split & ~mask) or (last ^ mask)
            while left:
                k = (left & -left).bit_length() - 1
                left ^= 1 << k
                if before[k] & ~mask:
                    continue
                x = w[k]
                y, i = next_step(a, x, u)
                z, j = next_step(b, x, v)
                M = mask | 1 << k
                f = max(cost, i, j)
                if M == split:
                    assert y == p and z == home and i == h and j == 0
                trial = (f, word + (x,), y, z, i, j)
                if M not in further or f < further[M][0]:
                    further[M] = trial
        layer = further
    price, result, y, z, i, j = layer[last]
    assert (y, z, i, j) == (home, q, 0, h)
    return price, h, list(result)


def service(m, w, t, rows):
    choices = [w, w[t:] + w[:t]]
    costs = [evaluate(m, v, rows) for v in choices]
    height = max(c[0] for c in costs)
    assert all(c[1] == len(next(iter(rows.values()))) for c in costs)
    return height, [(a, b, d) for a, _r, b, d in costs]


def record(m, w, t, peak):
    return [witness(m, z, peak) for z in [w, w[t:] + w[:t]]]


def analyse(m, options):
    rows = setup(m)[3]
    fees, indices, delays = Counter(), Counter(), Counter()
    best_q, best_z, best_gap = [], [], []
    for split, *w in options:
        t = split.bit_count()
        peak, h, path = best(m, w, split)
        fee, costs = service(m, path, t, rows)
        assert peak == fee and h > 0
        j = min(t, len(w) - t)
        leads = sorted(r[2] for r in costs)
        fees[fee, h, j] += 1
        indices[fee, *leads] += 1
        delays[j, h] += 1
        key = (fee, path, t, split)
        best_q.append(key)
        if max(leads) == 1:
            best_z.append(key)
        if j >= 2:
            best_gap.append(key)
    out = {}
    for name, wins in [
        ("rational", best_q),
        ("integral", best_z),
        ("separated", best_gap),
    ]:
        fee, path, t, split = min(wins)
        full = record(m, path, t, fee)
        if name == "integral":
            assert all(a["index"] == 1 for a in full)
        out[name] = {"peak": fee, "split": split, "date": t, "starts": full}
    return {
        **out,
        "peaks": [[*r, n] for r, n in sorted(fees.items())],
        "indices": [[*r, n] for r, n in sorted(indices.items())],
        "delay": [[*r, n] for r, n in sorted(delays.items())],
    }


def run(times, inputs):
    return analyse(8, get("allreturns", inputs)["sixteen"]["options"])
