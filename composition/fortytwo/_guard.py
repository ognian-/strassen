"""Re-run the retained suffix in named states. Never consult a success mask in search."""

from functools import cache
from .. import metasearch_pilot as m


def try_bank(
    data, rule, retain, bill, lazy=False, negative=None, mode=None, guard=None
):
    digits, start, states, ban, labels, n, idx = data

    def accept(x):
        bill["prices"] += 1
        bill["price_coordinates"] += sum(len(w) for p, w in labels)
        return (
            len(
                {
                    p + sum(bool(b) and not a & b for a, b in zip(x, w, strict=True))
                    for p, w in labels
                }
            )
            == n
        )

    if isinstance(rule, tuple):
        first, second = map(m.WORDS.get, rule)
        k = 0
        if retain:
            while first[k] == second[k]:
                k += 1
        words = [first, second]
    else:
        words = []
        k = 0
        if rule != "chart":
            slot = next((i for i, j in enumerate(digits) if j == m.MARK), None)
            bill["observed"] += 6 if slot is None else slot + 1
            if slot is not None:
                if rule == "last":
                    words = [tuple(i for i in m.WORDS[9] if i != slot) + (slot,)]
                else:
                    words = [m.WORDS[m.retag(rule, slot)]]
    initial = start, states[start]
    checkpoint = None
    for j, w in enumerate(words):
        bill["attempts"] += 1
        if j and checkpoint:
            u, x = checkpoint
            bill["restored"] += k
            off = k
        else:
            u, x = initial
            off = 0
        for depth, d in enumerate(w[off:], off + 1):
            t = digits[d]
            u |= t
            bill["checks"] += 1
            if u in ban:
                break
            x = m.join(x, states[t])
            bill["joins"] += 1
            if not j and depth == k:
                checkpoint = u, x
                bill["written"] += 1
                bill["peak_payload"] = max(
                    bill["peak_payload"], (u.bit_length() + 7) // 8 + len(x)
                )
        else:
            if accept(x):
                return m.RANK[w]
    # The chart arm tabulates the target character on all remaining
    # subsets. A true entry suffices for traversal, counts are unnecessary.
    bill["chart_calls"] += 1

    if negative is not None and not isinstance(guard, int):
        # Exact restricted prohibition table, independent of digit names.
        blocked = []
        for mask in range(64):
            bill["validation_unions"] += 1
            if (
                start | sum(t for i, t in enumerate(digits) if not mask >> i & 1)
            ) in ban:
                blocked.append(mask)

        outer = blocked

    from collections import Counter

    uses = Counter()

    def indexed(mask):
        if guard == "third" or mask and mask not in table:
            bill["discovery"] += 1
        uses[mask] += 1
        if uses[mask] >= 3:
            bill["index_reads"] += 1
            if mask in table:
                return table[mask]
        if not mask:
            return ()
        i = mask.bit_length() - 1
        bill["validation_coordinates"] += 1
        v = (*indexed(mask ^ (1 << i)), states[digits[i]][idx])
        if uses[mask] >= 3:
            table[mask] = v
        return v

    table = {}

    @cache
    def coords(mask):
        if not mask:
            return ()
        i = mask.bit_length() - 1
        bill["validation_coordinates"] += 1
        bill["index_reads"] += 1
        return (*coords(mask ^ (1 << i)), states[digits[i]][idx])

    @cache
    def possible(left, value):
        if negative is None or not left:
            return decide(left, value)
        if isinstance(guard, int):
            if left.bit_count() != guard:
                return decide(left, value)
            blocked = []
            mask = (left - 1) & left
            while True:
                bill["validation_unions"] += 1
                if (
                    start | sum(t for i, t in enumerate(digits) if not mask >> i & 1)
                    in ban
                ):
                    blocked.append(mask)
                if not mask:
                    break
                mask = (mask - 1) & left
        else:
            blocked = outer
        switch = guard == "adaptive" and uses["collisions"] >= 2
        key = (
            value,
            indexed(left)
            if guard in ("third", "build")
            else coords(left)
            if switch or guard == "prefix" or guard == "gate" and left.bit_count() >= 4
            else tuple(states[t][idx] for i, t in enumerate(digits) if left >> i & 1),
            left,
            tuple(b for b in blocked if b != left and not b & ~left),
        )
        if switch or guard == "prefix" or guard == "gate" and left.bit_count() >= 4:
            bill["index_reads"] += 1
        elif guard not in ("third", "build"):
            bill["validation_coordinates"] += left.bit_count()
        if guard == "adaptive" and not switch:
            uses["collisions"] += int(bool(uses[left]))
            uses[left] += 1
            bill["trigger"] += 1
        bill["validation_tests"] += len(blocked)
        bill["memo_probes"] += 1
        if key in negative:
            bill["hits"] += 1
            bill["different_mode"] += negative[key] != mode
            return False
        ok = decide(left, value)
        if not ok:
            negative[key] = mode
        return ok

    def decide(left, value):
        bill["chart_states"] += 1
        if not left:
            return value == 8
        u = start | sum(j for i, j in enumerate(digits) if not (left >> i & 1))
        ok = False
        for i, j in enumerate(digits):
            if left >> i & 1:
                bill["chart_edges"] += 1
                if u | j not in ban:
                    b = states[j][idx]
                    ok |= possible(left ^ (1 << i), (value & b) or (value | b))
                    if lazy and ok:
                        return True
        return ok

    def walk(left, u, x, path):
        if not left:
            return m.RANK[path] if accept(x) else None
        for i in range(5, -1, -1):
            if not left >> i & 1:
                continue
            t = digits[i]
            bill["checks"] += 1
            if u | t in ban:
                continue
            v = states[t][idx]
            if possible(left ^ (1 << i), (x[idx] & v) or (x[idx] | v)):
                bill["joins"] += 1
                q = walk(left ^ (1 << i), u | t, m.join(x, states[t]), path + (i,))
                if q:
                    return q

    ans = walk(63, *initial, ()) if possible(63, initial[1][idx]) else None
    possible.cache_clear()
    return ans
