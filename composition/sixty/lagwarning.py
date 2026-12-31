"""A damaged warning at two deadlines on the two signed Jones installations."""

import argparse
import json
from itertools import combinations as choose
from itertools import combinations_with_replacement
from math import gcd
from pathlib import Path

from .lagstock import ARCHIVE


def rights(data):
    """Integer criterion at the client with one more loss still coming."""
    checks = data["rows"]
    old = [tuple(v * c[0] for v in c[1:]) for c in zip(*checks, strict=True)][:72]
    assert all(abs(q) == 1 for q in checks[0][:72])
    masks = []
    for purchase in range(64):
        ok = (1 << 72) - 1
        dims = [0] + [j + 1 for j in range(6) if purchase >> j & 1]
        for i, j in choose(range(72), 2):
            if gcd(*(old[i][d] - old[j][d] for d in dims)) != 1:
                ok &= ~(1 << i | 1 << j)
        masks.append(ok)
    assert masks == data["reserve"]["served_masks"]
    assert masks[-1] == (1 << 72) - 1 and data["reserve"]["by_address"][14] == 6
    m = {i: x for i, x in enumerate(masks[:-1]) if x}
    assert len(m) == 21
    return {i: x | ((x << 72) if i.bit_count() == 4 else 0) for i, x in m.items()}


def groups(supports):
    """Return bit sets of obligations whose menu sets pairwise intersect."""
    members = {}
    for j, t in enumerate(supports):
        if t:
            members[t] = members.get(t, 0) | 1 << j
    names = sorted(members)
    neighbors = {a: {b for b in names if b != a and a & b} for a in names}

    def maximal(pool, excluded, result):
        if not pool:
            if not excluded:
                yield result
            return
        pivot = max(sorted(pool | excluded), key=lambda t: len(neighbors[t] & pool))
        for j in sorted(pool - neighbors[pivot]):
            yield from maximal(
                pool & neighbors[j], excluded & neighbors[j], result | members[j]
            )
            pool.remove(j)
            excluded.add(j)

    return list(maximal(set(names), set(), 0))


def pack(supports, order, fixed, available):
    """Group residual obligations into bins with disjoint sets of menus."""
    occupied = []  # One bit per menu, including only useful purchases.
    bins = []
    paid = 0
    for j in order:
        t = supports[j]
        if not (available >> j & 1):
            continue
        if t & fixed:
            paid += 1
        elif t.bit_count() >= 2:
            for i, v in enumerate(occupied):
                if not t & v:
                    occupied[i] |= t
                    bins[i].append(j)
                    break
            else:
                occupied.append(t)
                bins.append([j])
    return paid + sum(min(len(x), 3 - fixed.bit_count()) for x in bins), bins


def upper(supports, orders, fixed, available):
    return min(pack(supports, seq, fixed, available) for seq in orders)


def early_restrictions(supports, choices):
    """Bound a discounted late population in the presence of any early discount."""
    keys = sum(1 << m for m in choices if m.bit_count() == 5)
    early = [s & keys for s in supports[:72]]
    envelopes = set()
    for anchor in sorted(set(early) - {0}):
        cliques = groups([s & anchor for s in early])
        envelopes.update(u | v for u, v in combinations_with_replacement(cliques, 2))
    maxima = []
    for x in sorted(envelopes, key=lambda a: (-a.bit_count(), a)):
        if not any(x & y == x for y in maxima):
            maxima.append(x)
    return [x | x << 72 for x in maxima]


def analyze(data):
    by_menu = rights(data)
    supports = [
        sum(1 << m for m, x in by_menu.items() if x >> a & 1) for a in range(144)
    ]
    singles = sum(1 << j for j, t in enumerate(supports) if t.bit_count() == 1)
    cliques = groups(supports)
    early = max(x.bit_count() for x in cliques)
    best_first = [x for x in cliques if x.bit_count() == early]
    early_action = [i for i, x in by_menu.items() if x.bit_count() == early]
    assert len(best_first) == len(early_action) == 1
    assert best_first == [by_menu[early_action[0]]]
    assert early_action[0].bit_count() == 5
    triples = {
        (a, b, c): by_menu[a] | by_menu[b] | by_menu[c]
        for a, b, c in choose(by_menu, 3)
    }
    late = max(t.bit_count() for t in triples.values())
    achievers = [list(k) for k, v in triples.items() if v.bit_count() == late]
    all_reports = (1 << 144) - 1
    # Cover all savings that single-action requirements can force. With exactly
    # two different forced choices the residual supports must intersect pairwise.
    orders = [
        sorted(
            range(144),
            key=lambda j, s=s: (
                supports[j].bit_count(),
                tuple((i + s) % 63 for i in by_menu if supports[j] >> i & 1),
            ),
        )
        for s in (0, 1)
    ]
    tables = []
    ties = set()
    for mandatory in [0, *[1 << m for m in by_menu]]:
        limit, bins = upper(supports, orders, mandatory, all_reports)
        tables.append([mandatory.bit_length() - 1, limit, bins])
        assert limit <= late
        if limit == late:
            ties.add(mandatory)
    double = 0
    survivors = set()
    for a, b in choose(by_menu, 2):
        save = by_menu[a] | by_menu[b]
        for c in cliques:
            served = save | (c & ~singles)
            double = max(double, served.bit_count())
            if served.bit_count() == late:
                survivors.add(served)
    assert double <= late
    survivors.update(triples[tuple(t)] for t in achievers)
    possible = early_restrictions(supports, by_menu)
    # No late optimum can have any early saving. Singletons below need
    # a new bound after deleting the obligations outside the allowed mask.
    assert not any(v & ~x == 0 for x in possible for v in survivors)
    limit = [
        [s.bit_length() - 1, max(upper(supports, orders, s, x)[0] for x in possible)]
        for s in sorted(ties)
    ]
    assert all(b < late for _, b in limit)
    return {
        "menus": sorted(by_menu),
        "cliques": len(cliques),
        "early": [432 - early, early_action[0]],
        "late": [432 - late, achievers],
        "packings": tables,
        "pair_cap": double,
        "candidates": sorted(survivors),
        "envelopes": len(possible),
        "conditional_caps": limit,
    }


def run():
    data = json.loads((ARCHIVE / "campaign60/upgrade.json").read_text())
    return {k: analyze(v) for k, v in data.items()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
