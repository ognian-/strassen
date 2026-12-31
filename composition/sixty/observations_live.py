"""Successor charge at an observed mandatory split with a disjoint fourth act."""

from collections import Counter

from ..fiftyfive.contingent import difference
from ..fiftyseven.choicesbase import past


def classify(rows):
    by = Counter()
    for (incoming, support, cone), number in rows:
        assert support >= incoming
        if cone == 1:
            kind = "terminal"
        elif not incoming:
            kind = "fixed"
        elif cone == 2:
            kind = "last"
            assert incoming <= 3
        else:
            assert [incoming, support, cone] == [1, 2, 4]
            kind = "further"
        by[kind] += number
    return dict(by)


def physical(e):
    data = e["lists"]
    initial = e["bills"][:8]
    suffix = e["frozen_suffix"]
    full = e["actual_bills_by_rank"]
    # Add one independently enabled offer on the remote suffix.
    bill = initial + [x[1] for x in suffix[2]]
    assert len({b - a for a, b in zip(initial, bill[8:], strict=True)}) == 1
    assert e["width"] == 44931 and set(e["incoming_type"]) == set(range(8))
    groups = {}
    contrasts = []
    for i, base in enumerate(bill):
        r = e["incoming_type"][i % 8]
        L = data[r]
        key = tuple(tuple(row) for row in L["incoming"])
        sign = (-1) ** i.bit_count()
        # Price every script on the actual finished computation before
        # grouping indistinguishable histories. Empty script skips.
        C = {(): 0}
        for script, local, total in zip(
            L["offers"], L["local"], full[i % 8], strict=True
        ):
            delta = total - initial[i % 8]
            assert delta == local - L["original"] >= 0
            C[tuple(map(tuple, script))] = delta
        assert len(C) == 1 + len(L["offers"])
        groups.setdefault(key, []).append((i, C))
        contrasts.append([i, sign, min(C.values()), max(C.values())])

    assert len(groups) == 8
    Z = []
    for key, H in groups.items():
        keys = set.intersection(*(set(C) for _, C in H))
        total = {k: sum((-1) ** i.bit_count() * C[k] for i, C in H) for k in keys}
        assert len(H) == 2 and not any(total.values())
        Z.append(
            [[i for i, C in H], len(keys), min(total.values()), max(total.values())]
        )
    draws = []
    for target in [1, -1]:
        amount = 0
        modes = [None] * 16
        paid = bill.copy()
        for H in groups.values():
            for i, C in H:
                fee, k = max(
                    (target * (-1) ** i.bit_count() * v, k) for k, v in C.items()
                )
                modes[i] = k
                amount += fee
                paid[i] += C[k]
        assert difference(bill + paid)[-1] == amount * target
        draws.append([amount, modes, paid])
    held = e["bills"]
    assert abs(difference(held)[-1]) == 1
    return {
        "predecessors": e["ids"],
        "later": suffix[0][1],
        "site": e["site"],
        "base": bill,
        "groups": Z,
        "rows": contrasts,
        "lifted": draws,
    }


def run():
    old = past(56, "jointread")
    counts = Counter()
    for g, n, rows in old["groups"]:
        counts.update(classify(rows))
    assert sum(counts.values()) == 35805
    assert sum(n for g, n, rows in old["groups"]) == 161178
    for t in old["tests"]:
        assert all(not fees for _, _, fees in t["rows"])
    return {
        "pooled": classify(old["pooled"]),
        "marked": dict(counts),
        "sites": [physical(e) for e in past(55, "contingent")["examples"]],
    }
