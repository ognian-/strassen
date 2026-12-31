"""Odd warning lengths when erasures can leave a single symbol."""

import argparse
import json
from itertools import combinations as choose
from pathlib import Path

from .lagstock import ARCHIVE
from .lagwarning import groups, rights, upper


def check_anchor(supports, early, cliques, late, orders, anchor, panel):
    conditional = [t & anchor for t in early] * 2
    allowed = sum(1 << i for i, t in enumerate(conditional) if t)
    large = groups(conditional)

    def splits(active):
        # Large prefixes share a received early symbol with the anchor.
        # Small prefixes cannot be D apart as complete words.
        return any(not active & ~(a | b) for a in large for b in cliques)

    searched = [0] * 5
    for target in panel["candidates"]:
        if not target & ~allowed:
            assert not splits(target)
            searched[0] += 1

    def rows(mask):
        return sorted(
            (j for j in range(144) if mask >> j & 1),
            key=lambda j: (conditional[j].bit_count(), supports[j].bit_count()),
        )

    def conflict(mask, forced):
        ids = rows(mask)
        for t in choose(ids, 3):
            i, j, k = t
            if (
                conditional[i] & conditional[j]
                or conditional[i] & conditional[k]
                or conditional[j] & conditional[k]
            ):
                continue
            if not (
                supports[i] & supports[j]
                and supports[i] & supports[k]
                and supports[j] & supports[k]
            ):
                return t, 2
        for t in choose([j for j in ids if not supports[j] & forced], 3):
            i, j, k = t
            if not (
                supports[i] & supports[j]
                or supports[i] & supports[k]
                or supports[j] & supports[k]
            ):
                return t, 3
        return None, 4

    def branch(mask, forced, visited):
        if mask in visited:
            return
        visited.add(mask)
        if upper(supports, orders, forced, mask)[0] < late:
            searched[1] += 1
            return
        cut, kind = conflict(mask, forced)
        searched[kind] += 1
        if cut is not None:
            for j in cut:
                branch(mask ^ (1 << j), forced, visited)
            return
        assert mask.bit_count() == late and not splits(mask)

    for i, _ in panel["conditional_caps"]:
        forced = 1 << i
        eligible = sum(
            1 << j for j, t in enumerate(supports) if t.bit_count() > 1 or t == forced
        )
        branch(allowed & eligible, forced, set())
    return searched


def audit(data, panel):
    choices = rights(data)
    supports = [
        sum(1 << m for m, x in choices.items() if x >> a & 1) for a in range(144)
    ]
    all_fives = sum(1 << m for m in choices if m.bit_count() == 5)
    early = [t & all_fives for t in supports[:72]]
    cliques = groups(supports)
    late = 432 - panel["late"][0]
    orders = [
        sorted(
            range(144),
            key=lambda j, s=s: (
                supports[j].bit_count(),
                tuple((i + s) % 63 for i in choices if supports[j] >> i & 1),
            ),
        )
        for s in (0, 1)
    ]
    results = [
        [anchor, check_anchor(supports, early, cliques, late, orders, anchor, panel)]
        for anchor in sorted(set(early) - {0})
    ]
    return {
        "by_anchor": results,
        "counts": [sum(row) for row in zip(*(x for _, x in results), strict=True)],
    }


def run():
    old = json.loads((ARCHIVE / "campaign60/upgrade.json").read_text())
    panel = json.loads((ARCHIVE / "campaign60/lagwarning.json").read_text())
    return {k: audit(v, panel[k]) for k, v in old.items()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
