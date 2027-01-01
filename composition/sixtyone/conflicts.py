"""LXI. Deleting contradictory responses on actual Jones, lag and stock charts."""

from itertools import combinations as choose
from math import gcd

from ..fiftyseven.choicesbase import past
from ..sixty.lagsections import LABELS, minimal, sizes, states, union
from .observations import emit


def catalogue(p):
    items = list(map(str, range(2 * p)))
    first = ["".join(t) for t in choose(items, p - 2)]
    second = ["".join(t) for t in choose(items, p - 1)]
    roles = [
        t + c + d for t in first for c, d in choose([i for i in items if i not in t], 2)
    ]
    if p == 4:
        roles += [t[1] + t[0] + t[2:] for t in roles]
    supports = []
    n = len(states(p))
    for j, family in enumerate([first, second, roles]):
        maps = [
            sum(
                1 << k
                for k, s in enumerate(states(p))
                if (union(s, t) if j == 2 else all(s >> int(i) & 1 for i in t))
            )
            for t in family
        ]
        assert len(set(maps)) == len(family)
        assert len(set(map(int.bit_count, maps))) == 1
        k = maps[0].bit_count()
        pos = 2 * k <= n
        refusals = [
            sum(1 << i for i, v in enumerate(maps) if bool(v >> m & 1) != pos)
            for m in range(n)
        ]
        assert len(set(map(int.bit_count, refusals))) == 1
        supports.append([len(family), k, int(pos), refusals[0].bit_count()])
    return supports


def restricted(p, roles):
    table = {
        s: sum(1 << i for i, t in enumerate(roles) if not union(s, t))
        for s in states(p)
    }
    costs = []
    for j in range(len(roles) + 1):
        outcomes = {}
        for subset in choose(range(len(roles)), j):
            mask = sum(1 << k for k in subset)
            bill = min((mask & v).bit_count() for v in table.values())
            outcomes[str(bill)] = outcomes.get(str(bill), 0) + 1
        costs.append(outcomes)
    return {"roles": roles, "refusal_by_state": list(table.values()), "counts": costs}


def cycle(n):
    return ["".join(str((i + j) % n) for j in range(n // 2)) for i in range(n)]


def table(rows, width=6):
    """Minimum deletion price, all minimizers, and count of actions required."""
    antichain = minimal(rows)
    bills = []
    for mask in range(1 << width):
        scores = [(r & mask).bit_count() for r in rows]
        q = min(scores)
        bills.append([q, sum(1 << i for i, v in enumerate(scores) if v == q)])
    for a in antichain:
        assert {
            v for j, v in enumerate(rows) if bills[((1 << width) - 1) ^ a][1] >> j & 1
        } == {a}
    return {"refuse": rows, "prices": bills, "need": antichain}


def physical():
    classes = past(60, "lag")["physical"]["classes"]
    ambig = [i for i, row in enumerate(classes) if len(row["orbits"]) > 1]
    assert len(ambig) == 34 and sum(c["weight"] for c in classes) == 1894
    bad = [[i for i in ambig if classes[i]["timely_distance"][j] < 2] for j in range(6)]
    assert bad[:3] == [ambig] * 3 and bad[3:] == [[35, 47], [20], [15, 41, 50]]
    lag_ids = [i for row in bad[3:] for i in row]
    stock = past(60, "lagstock")
    ids = []
    for which in ("trials", "unions"):
        for slot, g, values, picks in stock[which]:
            if which == "trials":
                ids.append(slot)
            lookup = dict(zip(stock["addresses"], values, strict=True))
            for j, menu in enumerate(stock["menus"]):
                assert [i for i in menu if gcd(g, lookup[i]) == 1] == picks[j]
                assert (slot in stock["rejects"][j]) == (not picks[j])
    assert ids == [44, 76, 137, 201, 288, 343, 10]

    def refusals(clients, actions):
        return [
            sum(1 << j for j, c in enumerate(clients) if c in failed)
            for failed in actions
        ]

    main = [0, 1, 5]
    new = [i for i in range(16) if i not in main]
    old = refusals(ids[:6], [stock["rejects"][j] for j in main])
    assert old == refusals(lag_ids, bad[3:])
    extras = []
    for j in new:
        actions = [stock["rejects"][i] for i in main + [j]]
        six = table(refusals(ids[:6], actions))
        seven = table(refusals(ids, actions), 7)
        count = sum(bool(c[0]) for c in six["prices"])
        broken = [i for i, (c, o) in enumerate(seven["prices"]) if c]
        extras.append(
            [
                j,
                six["refuse"][-1],
                count,
                seven["refuse"][-1],
                len(broken),
                minimal(broken),
                min(map(len, actions)),
            ]
        )
    pos = [
        sum(1 << j for j, t in enumerate(LABELS) if not union(s, t)) for s in states(3)
    ]
    targets = [x[0] for x in stock["unions"]]
    hard = refusals(targets, stock["rejects"])
    assert hard == past(60, "lagsections")["shelves"]
    assert minimal(pos) == minimal(hard)
    assert minimal(pos) == [1, 2, 4, 24, 40, 48]
    weights = [classes[i]["weight"] for i in lag_ids]
    cost = [sum(classes[x]["weight"] for x in a) for a in bad]
    return {
        "ids": ids,
        "classes": lag_ids,
        "weights": weights,
        "failed_per_packet": bad,
        "starts_lost": cost,
        "lag": table(old),
        "all_shelf_prices": list(map(len, stock["rejects"])),
        "shelf_extras": extras,
        "seven": table(refusals(ids, [stock["rejects"][i] for i in main + [12]]), 7),
        "overlap_jones": table(pos),
        "overlap_shelves": table(hard),
    }


def run():
    return {
        "complete": {str(p): catalogue(p) for p in (3, 4)},
        "previous": sizes(),
        "five": restricted(4, ["0136", "0247", "3416", "3527", "6714"]),
        "eight": restricted(4, cycle(8)),
        "four": restricted(3, ["014", "124", "235", "305"]),
        "six": restricted(3, cycle(6)),
        "physical": physical(),
    }


if __name__ == "__main__":
    emit(run)
