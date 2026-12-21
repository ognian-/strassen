"""One schedule for both slot prices. Peak deficiency is a reload lower bound."""

from collections import Counter

from ..twentyseven.order import blocks, live, make, verify
from ..twentyseven.steering import spill
from .common import XXV, XXVI, get


def permute(t, seq):
    address = {i: i for i in range(19)}

    def rename(v):
        return address[abs(v)] * (1 if v > 0 else -1)

    ops = []
    for j in seq:
        op, x, y = t["ops"][j - 19]
        ops.append([op, rename(x), rename(y)])
        assert j not in address
        address[j] = 18 + len(ops)
    return dict(t, ops=ops, outputs=list(map(rename, t["outputs"])))


def run(times, inputs):
    panel = get("compiler", XXV)
    lib = list(blocks())
    hist = Counter()
    out = []
    for (pos, a, b, _, seq), (k, _, _, _, fallback) in zip(
        get("order", XXVI), get("compiler", XXVI)["records"], strict=True
    ):
        base, slots = make(lib, panel["records"][pos])
        sol = seq or fallback
        plan = permute(base, sol)
        assert k == pos and live(plan) == a == b
        verify(plan)
        price = [spill(plan, h)[0] for h in (16, 17)]
        hist[a, *price] += 1
        out.append([pos, a, price, sol])
    return dict(hist=sorted(hist.items()), rows=out)
