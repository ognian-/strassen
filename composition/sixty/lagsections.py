"""Private responses and simultaneous obligations in Jones charts and bin repairs."""

import argparse
import json
from itertools import combinations as choose
from itertools import islice
from math import comb
from pathlib import Path

from .lagstock import ARCHIVE, UNIONS

LABELS = ("012", "235", "415", "035", "314", "503")


def states(p):
    return [sum(1 << x for x in t) for t in choose(range(2 * p), p)]


def union(s, role):
    a, b, c, d = [int(s >> int(x) & 1) for x in role.rjust(4, "6")]
    if len(role) == 3:
        a = 1
    return (a and b) or (a and c and d)


def private(k, panel):
    all_private = [next(s for s, m in panel.items() if m == 1 << i) for i in range(k)]
    assert all(panel.values())
    assert len(set(all_private)) == k
    q = k // 2
    # A finite prefix of the extremal two-column family.
    words = [
        sum(1 << i for i in (0, *c)) for c in islice(choose(range(1, k), q - 1), 8)
    ]
    return [all_private, comb(k - 1, q - 1), words[:8]]


def sizes():
    result = {}
    for p in (3, 4):
        # On six sites A is pinned and CD is the branch. On eight use ACD.
        queries = list(choose(range(2 * p - 1), p - 1))
        panel = {
            s: sum(1 << j for j, t in enumerate(queries) if all(s >> i & 1 for i in t))
            for s in states(p)
        }
        result[f"branch{p}"] = private(len(queries), panel)
    # A stays pinned on this three-of-six experiment.
    panel = {
        s: sum(
            1 << j
            for j, t in enumerate(((0,), (1,), (2, 3), (2, 4), (3, 4)))
            if all(s >> i & 1 for i in t)
        )
        for s in states(3)
    }
    result["five"] = private(5, panel)
    for p, roles, positive in (
        (3, ["012", "324", "234", "104", "103", "102", "014", "013"], True),
        (4, [f"{a}0{c}{d}" for c, d, a in choose(range(2, 8), 3)] + ["0312"], False),
    ):
        panel = {
            s: sum(1 << j for j, t in enumerate(roles) if union(s, t) != positive)
            for s in states(p)
        }
        result[f"whole{p}"] = private(len(roles), panel)
    return result


def all_rights(refusals):
    return [sum(1 << j for j, t in enumerate(refusals) if not t & d) for d in range(64)]


def minimal(refusals):
    return sorted(
        r for r in set(refusals) if not any(t != r and r & t == t for t in refusals)
    )


def certificate(boards):
    jones = [
        sum(1 << i for i, t in enumerate(LABELS) if not union(s, t)) for s in states(3)
    ]
    prices = [
        sum(1 << i for i, x in enumerate(UNIONS) if any(s == x for s, _, _ in hits))
        for _, hits in boards
    ]
    keys = minimal(jones)
    assert keys == minimal(prices) == [1, 2, 4, 24, 40, 48]
    actions = [
        [
            q,
            [s for s, m in zip(states(3), jones, strict=True) if m == q],
            [i for i, r in enumerate(prices) if r == q],
        ]
        for q in keys
    ]
    yes = all_rights(prices)
    assert list(map(bool, yes)) == list(map(bool, all_rights(jones)))
    failed = [d for d, m in enumerate(yes) if not m]
    assert failed == [31, 47, 55, 63]
    return {
        "states": states(3),
        "jones": jones,
        "addresses": list(UNIONS),
        "shelves": prices,
        "keys": actions,
        "failed": failed,
    }


def stock_costs(boards, response):
    # Enumerate 65,536 subsets with no limit on the number of stocks used.
    addresses = sorted({x for stock, _ in boards for x in stock})
    supply = [sum(1 << addresses.index(a) for a in stock) for stock, _ in boards]
    rights = all_rights(response)
    goals = {
        name: [s for d, s in enumerate(rights) if d.bit_count() <= count and s]
        for name, count in (("individual", 1), ("triples", 3), ("all", 6))
    }
    n = 1 << len(boards)
    best = {k: (100, []) for k in goals}
    union = [0] * n
    for m in range(1, n):
        b = m & -m
        union[m] = union[m ^ b] | supply[b.bit_length() - 1]
        z = union[m].bit_count()
        for k, rows in goals.items():
            if z < best[k][0] and all(m & r for r in rows):
                best[k] = (z, [i for i in range(len(boards)) if m >> i & 1])
    return best


def recognition(boards):
    """Look up a matching client for each row type in the selected pattern."""
    labels = [
        [i for i, r in enumerate(boards) if any(s == x for s, _, _ in r[1])]
        for x in UNIONS
    ]
    return labels


def run():
    data = json.loads((ARCHIVE / "campaign59/shelves.json").read_text())["optimal"]
    obj = certificate(data)
    obj["private"] = sizes()
    obj["bills"] = stock_costs(data, obj["shelves"])
    obj["forbidden"] = recognition(data)
    return obj


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
