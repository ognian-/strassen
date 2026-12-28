"""Exact finite unit-price covers, with a replayable recurrence."""

from functools import cache


def minimum(hits, target):
    """Minimum simultaneous receipts covering target, or the uncovered mask."""
    masks = {}
    union = 0
    for i, x in enumerate(hits):
        z = x & target
        if z:
            masks.setdefault(z, i)
            union |= z
    if union != target:
        return None, target ^ union
    choices = []
    for z in sorted(masks, key=lambda x: (-x.bit_count(), x)):
        if not any(z & x == z for x in choices):
            choices.append(z)
    per_bit = {
        1 << i: tuple(z for z in choices if z >> i & 1)
        for i in range(target.bit_length())
        if target >> i & 1
    }
    critical = sorted(per_bit, key=lambda b: len(per_bit[b]))

    @cache
    def solve(s):
        if not s:
            return ()
        j = next(b for b in critical if s & b)
        trials = set()
        best = None
        for z in per_bit[j]:
            rest = s & ~z
            if rest in trials:
                continue
            trials.add(rest)
            candidate = (masks[z], *solve(rest))
            if best is None or len(candidate) < len(best):
                best = candidate
        assert best
        return best

    result = solve(target)
    return list(result), solve.cache_info().currsize
