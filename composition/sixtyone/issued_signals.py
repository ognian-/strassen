"""Two late hints on compulsory physical menus, and the expense of not knowing their kind."""

import argparse
import json
from itertools import product
from pathlib import Path

from composition.sixty.rewriting import DIR, winners

BLOCKS = {
    "first": ([5, 10, 16, 26, 27, 42], [1, 9, 14, 19, 21, 37]),
    "advanced": ([3, 4, 5, 15, 28, 31], [2, 10, 12, 14, 19, 69]),
}


def panel(name, reserve):
    costs = reserve["by_address"]
    masks = reserve["served_masks"]
    early, [(full, f)] = winners(masks, 2)
    assert full == 63
    available = [
        [m for m, x in enumerate(masks) if k == m.bit_count() and x >> i & 1]
        for i, k in enumerate(costs)
    ]
    late = [a[0] for a in available]
    A, B = BLOCKS[name]
    C = A + B
    assert all(len(available[i]) == 1 for i in C)
    assert all(masks[f] >> i & 1 for i in A)
    assert not any(masks[f] >> i & 1 for i in B)
    left, right = ({late[i] for i in r} for r in (A, B))
    assert len(left) == len(right) == 6 and len(left & right) == 2
    split = [i for i in B if late[i] in left]
    # The common announcement outside this core has <=5 actions per value.
    sorted_rest = sorted({m for i, m in enumerate(late) if i not in C})
    ordinary = [i for i in range(72) if i not in C]
    blocks = [
        [i for i in ordinary if j <= sorted_rest.index(late[i]) < j + 5]
        for j in range(0, len(sorted_rest), 5)
    ]
    # For every assignment on the core, count the required letters by announcement.
    alphabet = sorted(left | right)
    seen = [0]
    for i in C:
        v = 1 << alphabet.index(late[i])
        seen.extend([v | q for q in seen])
    total = (1 << len(C)) - 1
    kept = [total ^ (1 << C.index(j)) for j in split] + [total]
    rates = [
        [
            max(seen[p & a].bit_count(), seen[p & ~a].bit_count())
            for a in range(total + 1)
        ]
        for p in kept
    ]
    prices = {}
    for m, active in enumerate(masks):
        if not active:
            continue
        forced = [i for i in ordinary if active >> i & 1]
        act = sum((active >> i & 1) << j for j, i in enumerate(C))
        a = act
        while True:
            price = 432 - (6 - m.bit_count()) * (len(forced) + a.bit_count())
            r, s, d = (row[a] for row in rates)
            for k, cap in zip(
                ("first", "second", "hidden", "erased"),
                (r, s, max(r, s), d),
                strict=True,
            ):
                key = f"{k}-{cap}"
                if key not in prices or prices[key][0] > price:
                    prices[key] = [
                        price,
                        m,
                        [C[j] for j in range(12) if a >> j & 1] + forced,
                    ]
            if not a:
                break
            a = (a - 1) & act
    out = {}
    for kind, cap in product(("first", "second", "hidden", "erased"), (5, 6)):
        cost, m, t = min(
            v
            for k, v in prices.items()
            if k.split("-")[0] == kind and int(k.split("-")[1]) <= cap
        )
        assert all(masks[m] >> i & 1 for i in t)
        assert sum(m.bit_count() if i in t else 6 for i in range(72)) == cost
        for split_id in {"first": [0], "second": [1], "hidden": [0, 1], "erased": [2]}[
            kind
        ]:
            key = kept[split_id]
            for g in [
                *blocks,
                [C[j] for j in range(12) if key >> j & 1],
                [C[j] for j in range(12) if not key >> j & 1],
            ]:
                for pref in (True, False):
                    assert len({late[i] for i in g if (i in t) == pref}) <= cap
        out[f"{kind}-{cap}"] = [cost, m, sorted(t)]
    assert out["first-5"][0] == out["second-5"][0] == early + 1 < out["hidden-5"][0]
    assert out["erased-6"][0] == early
    return {
        "core": C,
        "exceptions": split,
        "other": blocks,
        "masks": late,
        "late": sum(costs),
        "prices": out,
    }


def run():
    data = json.loads((DIR / "upgrade.json").read_text())
    return {name: panel(name, r["reserve"]) for name, r in data.items()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
