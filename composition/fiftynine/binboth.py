"""Two erasures, no prior names. Lift greedy schedules to the integer population."""

from math import comb

from ._binprices import Instrument
from ._binsecond import binary, prices, relations


def receipts(B):
    groups, records, hist = binary(B)
    order = [z[1] for z in records]
    extras = sorted(set(range(len(B.U))) - set(B.physical))
    count = comb(B.n + 2, 2)
    more = [142] if B.p == 6 else []
    W = relations(B, order + more)

    def verify(chosen):
        ids = [0, 1] + [2 + (order + more).index(j) for j in chosen]
        costs, errors = prices([[z[i] for i in ids] for z in W])
        assert sum(t for k, t, x in costs) + len(errors) == count
        return {"chosen": chosen, "costs": costs, "unrepaired": errors}

    first = verify(order)
    out = {
        "n": B.n,
        "sizes": groups,
        "binary": records,
        "spares": len(extras),
        "availability": hist,
        "certified": first,
    }
    if more:
        assert first["unrepaired"] == [[34, 120, 3]]
        out["changed"] = verify(order[:-1] + more)
    return out


def run(times=None, inputs=None):
    return [receipts(Instrument(p)) for p in (6, 7, 8)]
