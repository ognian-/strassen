"""Conditional installation bills after one of the original 72 readings fails."""

import argparse
import json
from pathlib import Path


def optimize(v):
    mask = v["served_masks"]
    assert {m.bit_count() for m, s in enumerate(mask) if s} == {4, 5, 6}
    assert max(v["by_address"]) == 6 and mask[-1] == (1 << 72) - 1
    # A four-slot menu saves two, a five-slot menu one. Count the union
    # of savings at the two levels in disjoint sets of 72 positions.
    save = {
        m: s | ((s << 72) if m.bit_count() == 4 else 0)
        for m, s in enumerate(mask[:-1])
        if s
    }
    # Menus serving the same addresses for the same cost are interchangeable.
    choices = {s: m for m, s in save.items()}
    rights = list(choices)
    answer = [-1] * (len(rights) + 1)
    winners = [[] for _ in answer]

    def walk(k, start, s, word):
        score = s.bit_count()
        if score >= answer[k]:
            if score > answer[k]:
                winners[k].clear()
            answer[k] = score
            winners[k].append(word)
        for j in range(start, len(rights)):
            walk(k + 1, j + 1, s | rights[j], word | (1 << j))

    walk(0, 0, 0, 0)
    target = 432 - sum(v["by_address"])
    end = answer.index(target)

    def menu(word):
        return [63] + [choices[s] for j, s in enumerate(rights) if word >> j & 1]

    result = []
    prev = set()
    for k in range(end + 1):
        win = winners[k]
        seen = (
            set(win)
            if k == 0
            else {
                x
                for x in win
                if any((x ^ (1 << j)) in prev for j in range(len(rights)) if x >> j & 1)
            }
        )
        result.append(
            {
                "total": 432 - answer[k],
                "menus": menu(min(win)),
                "classes": len(win),
                "nested": len(seen),
            }
        )
        prev = seen
    jumps = []
    # Optimize a richer code that must keep a best smaller code.
    for k in range(1, end + 1):
        k2 = min(end, 2 * k + 1)
        if k2 == k:
            break
        feasible = any(s & t == s for s in winners[k] for t in winners[k2])
        jumps.append(feasible)
    return {"frontier": result, "can_double": jumps, "distinct": len(choices)}


def run():
    path = Path(__file__).parents[2] / "artifacts/campaign60/upgrade.json"
    return {
        k: optimize(val["reserve"]) for k, val in json.loads(path.read_text()).items()
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
