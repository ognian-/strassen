"""Optimal Jones emergency messages with a fee for editing earlier bits."""

import argparse
import json
from itertools import combinations, permutations
from pathlib import Path

DIR = Path(__file__).parents[2] / "artifacts/campaign60"
ALL = (1 << 72) - 1


def winners(masks, n):
    """Use every physical option, including distinct actions with identical prices."""
    best = -1
    actions = []
    eligible = [i for i in range(63) if masks[i]]
    assert max(a.bit_count() for a in eligible) == 5
    rights = [s | ((s << 72) if i.bit_count() == 4 else 0) for i, s in enumerate(masks)]
    for suffix in combinations(eligible, n - 1):
        a = 0
        for i in suffix:
            a |= rights[i]
        val = a.bit_count()
        if val > best:
            actions = []
            best = val
        if val == best:
            actions.append((63, *suffix))
    return 432 - best, actions


def opt(masks, word):
    """For each action, addresses where it is optimal inside this book."""
    return [
        masks[a] & ~unite(masks[b] for b in word if b.bit_count() < a.bit_count())
        for a in word
    ]


def unite(words):
    u = 0
    for v in words:
        u |= v
    return u


def matches(ids):
    if not ids:
        yield ()
        return
    for a, b in combinations(ids, 2):
        for rest in matches([i for i in ids if i != a and i != b]):
            yield (a, b, *rest)


PAIRINGS = list(matches(list(range(8))))
assert len(PAIRINGS) == 2520


def trajectory(early, mid, end):
    """Best bit edit bill and least count of addresses ever edited for a labelling."""
    layers = []
    for j in range(4):
        # If the third report starts j, what could this address have cost so far?
        cost = [0] * 4
        for i, m in enumerate(mid):
            h = (i ^ j).bit_count()
            cost[h] |= m & early[i >> 1]
            cost[h + 1] |= m & early[1 - (i >> 1)]
        assert unite(cost) == ALL
        layers.append([cost[0], cost[0] | cost[1], cost[0] | cost[1] | cost[2]])
    sets = [[[m & e for e in end] for m in r] for r in layers]
    pair = [
        {(i, j): [c[i] | c[j] for c in r] for i, j in combinations(range(8), 2)}
        for r in sets
    ]
    for word in PAIRINGS:
        a, b, c, d = (p[word[2 * i : 2 * i + 2]] for i, p in enumerate(pair))
        u = 72 - (a[0] | b[0] | c[0] | d[0]).bit_count()
        v = 72 - (a[1] | b[1] | c[1] | d[1]).bit_count()
        w = 72 - (a[2] | b[2] | c[2] | d[2]).bit_count()
        yield u + v + w, u, word


def tree(tag, book, m, leaves, y, cap):
    # A branch names one middle action and at most cap terminal actions.
    # An action may be named twice with different continuations.
    allowed = {}
    for b, a in zip(book, m, strict=True):
        for ids in combinations(range(len(y)), cap):
            u = tag & a & unite(y[j] for j in ids)
            if u and u not in allowed:
                allowed[u] = (b, tuple(leaves[j] for j in ids))
    keys = sorted(allowed, key=int.bit_count, reverse=True)
    keep = []
    for z in keys:
        if all(z & ~v for v in keep):
            keep.append(z)

    def walk(left):
        if not left:
            return ()
        i = left & -left
        return min(((allowed[u],) + walk(left & ~u) for u in keep if i & u), key=len)

    from functools import lru_cache

    walk = lru_cache(None)(walk)
    return walk(tag)


def suffixes(p, masks, two, last):
    best = []
    count = 9
    for cap in range(1, 9):
        got = None
        for book in two:
            m = opt(masks, book)
            for w, y in last:
                tables = [tree(tag, book, m, w, y, cap) for tag in p]
                if max(map(len, tables)) < count:
                    count = max(map(len, tables))
                    got = [count, cap, tables]
        if got:
            best.append(got)
        if count == best_minimum(p, masks, two):
            break
    return best


def best_minimum(p, masks, two):
    return min(
        max(len(tree(tag, book, opt(masks, book), (63,), [ALL], 1)) for tag in p)
        for book in two
    )


def solve(reserve):
    masks = reserve["served_masks"]
    values = [winners(masks, n) for n in (2, 4, 8)]
    ((_, one), (_, two), (_, three)) = values
    assert len(one) == 1
    first = one[0]
    p = opt(masks, first)
    assert p[0] ^ p[1] == ALL
    priorities = {}

    def add(key, cost, *witness):
        if key not in priorities or cost < priorities[key][0]:
            priorities[key] = [cost, *witness]

    last = [(w, opt(masks, w)) for w in three]
    for book in two:
        action = opt(masks, book)
        # Least new physical purchases, keeping the previous advice as stock.
        need = 0
        for i, tag in enumerate(p):
            no_extra = unite(
                m for a, m in zip(book, action, strict=True) if not a & ~first[i]
            )
            need += (tag & ~no_extra).bit_count()
        add("advance_purchase", need, book)
        for perm in permutations(range(4)):
            if perm[0] > perm[1]:
                continue
            mid = tuple(book[i] for i in perm)
            m = [action[i] for i in perm]
            changed = ALL & ~unite(p[i >> 1] & c for i, c in enumerate(m))
            add("first_edit", changed.bit_count(), mid, changed)
            for w, y in last:
                for edits, touched, order in trajectory(p, m, y):
                    if edits < priorities.get("three_edits", [1000])[0]:
                        add("three_edits", edits, mid, tuple(w[i] for i in order))
                    if touched < priorities.get("three_touched", [1000])[0]:
                        add("three_touched", touched, mid, tuple(w[i] for i in order))
    # Preserve the individual optimal bills on both dates, allowing duplicates
    # among the four late actions. They are all indispensable on these inputs.
    for cap in (2, 3, 4):
        for book in two:
            eligible = opt(masks, book)
            ans = []
            for tag in p:
                for s in combinations(range(4), cap):
                    if tag & ~unite(eligible[i] for i in s) == 0:
                        ans.append([book[i] for i in s])
                        break
            if len(ans) == 2:
                add("suffix", cap, book, ans)
    return {
        "individual": [[v, len(a)] for v, a in values],
        "early": first,
        "results": priorities,
        "immutable": suffixes(p, masks, two, last),
    }


def run():
    data = json.loads((DIR / "upgrade.json").read_bytes())
    return {k: solve(v["reserve"]) for k, v in data.items()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    optargs = cli.parse_args()
    optargs.out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
