"""Complete one-call bills at every channel size, with a five-way omission test."""

import argparse
import json
from itertools import combinations as choose
from pathlib import Path

from .lagstock import ARCHIVE
from .lagwarning import groups, rights


def bins(rows, shift):
    """Sort the nonsingleton demands before assigning each to a disjoint family."""
    pool = sorted(
        (i for i, t in enumerate(rows) if len(t) >= 2),
        key=lambda j: (len(rows[j]), tuple((i + shift) % 63 for i in rows[j])),
    )
    occupied = []
    masks = []
    for j in pool:
        for i, t in enumerate(occupied):
            if t.isdisjoint(rows[j]):
                t.update(rows[j])
                masks[i] |= 1 << j
                break
        else:
            occupied.append(set(rows[j]))
            masks.append(1 << j)
    return masks


def price(menus, published):
    names = sorted(menus)
    reset = [tuple(i for i in names if menus[i] >> a & 1) for a in range(144)]
    groups_of_one = sorted({t[0] for t in reset if len(t) == 1})
    high = sum(1 << j for j, t in enumerate(reset) if len(t) >= 2)
    intersecting = groups([sum(1 << a for a in t) for t in reset])
    targets = []
    for h, v in enumerate(published):
        assert len(v["menus"]) == h + 1 and v["menus"][0] == 63
        delivered = 0
        for a in v["menus"][1:]:
            delivered |= menus[a]
        assert delivered.bit_count() == 432 - v["total"]
        targets.append(delivered.bit_count())
    assert targets[-1] == sum(bool(t) for t in reset)
    prices = targets.copy()
    # Three names are exceptional. Require an actual construction below.
    prices[2] = max(
        targets[2],
        max(
            sum(
                sum((63 ^ (1 << j)) in available for j in range(6) if j != z) >= 2
                for available in reset[:72]
            )
            for z in range(6)
        ),
    )
    shifts = [*range(9), 16]
    packs = [bins(reset, t) for t in shifts]
    last = []
    population = 0
    used = [0] * len(shifts)
    for k in range(len(groups_of_one) + 1):
        for chosen in choose(groups_of_one, k):
            population += 1
            base = 0
            for i in chosen:
                base |= menus[i]
            assert base.bit_count() <= targets[k]
            ceiling = (high | base).bit_count()
            for h in range(k + 1, len(prices)):
                if ceiling <= prices[h]:
                    break
                extra = h - k
                for j, packing in enumerate(packs):
                    losses = sum(
                        max(0, (x & ~base).bit_count() - extra) for x in packing
                    )
                    if ceiling - losses <= prices[h]:
                        used[j] += 1
                        break
                else:
                    assert extra == 1
                    limit = max((base | (s & high)).bit_count() for s in intersecting)
                    assert limit <= prices[h]
                    last.append([h, chosen, limit])
    return {
        "clean": targets,
        "limits": prices,
        "singletons": groups_of_one,
        "tested": population,
        "shifts": shifts,
        "bins": packs,
        "wins": used,
        "residual": last,
    }


def five(menus):
    profiles = []
    for skip in range(6):
        alphabet = [63 ^ (1 << j) for j in range(6) if j != skip]
        selected = []
        for j in range(72):
            opt = [x for x in alphabet if menus[x] >> j & 1]
            selected.append(opt[:2] if len(opt) >= 2 else [63])
        profiles.append(selected)
    return profiles


def run():
    data = json.loads((ARCHIVE / "campaign60/upgrade.json").read_text())
    old = json.loads((ARCHIVE / "campaign60/warning.json").read_text())
    answer = {}
    for k, v in data.items():
        m = rights(v)
        proof = price(m, old[k]["frontier"])
        examples = five(m)
        savings = [sum(len(x) == 2 for x in row) for row in examples]
        assert max(savings) == proof["limits"][2]
        answer[k] = {
            "certificate": proof,
            "scores": savings,
            "first": examples[savings.index(max(savings))],
        }
    return answer


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
