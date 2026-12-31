"""Can a best one-bit advance warning be extended to a best two-bit report?"""

import argparse
import json
from itertools import combinations_with_replacement
from pathlib import Path


def compute(reserve):
    masks = reserve["served_masks"]
    ids = [i for i, x in enumerate(masks) if x]
    full = (1 << 72) - 1
    assert ids[-1] == 63 and masks[63] == full
    assert max(reserve["by_address"]) == 6 and min(reserve["by_address"]) == 4

    def split(a, b):
        # Mask of losses at each saving level. Neither action may be usable.
        s = masks[a] | masks[b]
        u = (masks[a] if a.bit_count() <= 5 else 0) | (
            masks[b] if b.bit_count() <= 5 else 0
        )
        v = (masks[a] if a.bit_count() == 4 else 0) | (
            masks[b] if b.bit_count() == 4 else 0
        )
        return (s ^ u, u ^ v, v)

    pairs = [(a, b, split(a, b)) for a, b in combinations_with_replacement(ids, 2)]
    best = {}
    # One loss forces all six purchases at both dates. Orient both splits
    # so its message is 00, leaving a free leaf on the 0 branch.
    for left in ids:
        base = split(63, left)
        baseline = base[1].bit_count() + 2 * base[2].bit_count()
        for a, b, right in pairs:
            groups = [0] * 5
            for i, M in enumerate(base):
                for j, N in enumerate(right):
                    groups[2 + j - i] |= M & N
            for first in ids:
                gain = 0
                selected = 0
                for idx in range(4, -1, -1):
                    addresses = groups[idx] & masks[first]
                    if not addresses:
                        continue
                    gain += (idx - 2) * addresses.bit_count()
                    selected |= addresses
                    # Only the last prefix of a group can be efficient
                    # when the gain per move is nonnegative.
                    stop = selected.bit_count()
                    start = stop if idx >= 2 else stop - addresses.bit_count() + 1
                    for t in range(start, stop + 1):
                        early = (6 - first.bit_count()) * t
                        late = baseline + gain + (t - stop) * (idx - 2)
                        if early not in best or late > best[early][0]:
                            chosen = selected
                            for _ in range(stop - t):
                                x = addresses & chosen
                                chosen ^= x & -x
                            best[early] = (late, [first, left, a, b], chosen)
    front = []
    price = -1
    for early, (late, buys, pick) in sorted(best.items(), reverse=True):
        if late > price:
            price = late
            front.append([432 - early, 432 - late, buys, pick])
    return front


def run():
    path = Path(__file__).parents[2] / "artifacts/campaign60/upgrade.json"
    return {k: compute(v["reserve"]) for k, v in json.loads(path.read_text()).items()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
