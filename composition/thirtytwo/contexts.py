"""One small separating set per child from the named d2 comb family."""

import sys
from contextlib import redirect_stdout
from functools import cache
from itertools import combinations, permutations

from .larch import B, R, load


def blind(d, units, answers, winners, bans):
    """Stop when every pair not certified equal has a legal separator."""
    out = {}
    for slot, bucket in enumerate(units):
        if len(bucket) < 2:
            continue
        pairs = list(combinations(range(len(bucket)), 2))
        exact = d.bounds(list(bucket), answers[slot])
        missing = {(i, j) for i, j in pairs if exact[i][j] or exact[j][i]}
        rows = []
        attempts = 0
        # The unit score differences are invariant under rerooting a
        # binary tree, so fold its context from the exterior inward.
        for x, y in permutations((i for i in range(len(units)) if i != slot), 2):
            if not missing:
                break
            seen = 1 << slot
            chain = []
            for j in [x, y] + [j for j in range(len(units)) if j not in {slot, x, y}]:
                seen |= 1 << j
                if seen in bans:
                    break
                chain.append(next(iter(units[j])))
            else:
                for e, (p, v, _) in winners.items():
                    attempts += 1
                    mask, cost = v, p
                    for a, b in reversed(chain):
                        mask, z = d.fitch.join(mask, b)
                        cost += a + z
                    scores = [cost + a + d.fitch.join(mask, b)[1] for a, b in bucket]
                    resolved = {(i, j) for i, j in missing if scores[i] != scores[j]}
                    if resolved:
                        for (a, b), score in zip(bucket, scores, strict=True):
                            for c, k in chain:
                                b, z = d.fitch.join(b, k)
                                a += c + z
                            assert a + p + d.fitch.join(b, v)[1] == score
                        rows.append([x, y, e, scores])
                        missing -= resolved
                    if not missing:
                        break
        assert not missing
        out[slot] = dict(attempts=attempts, separators=rows)
    return out


def separate(d, receipts, units, answers, winners, bans):
    initial = blind(d, units, answers, winners, bans)
    rows = []
    for slot, bucket in enumerate(units):
        if len(bucket) < 2:
            continue
        pairs = list(combinations(range(len(bucket)), 2))
        orderings = sorted(
            {
                (int(r["x"]), int(r["y"]), int(r["exterior"]))
                for (s, i, j), r in receipts.items()
                if s == slot and r["status"] == "separate"
            }
        )
        # Use every accepting stored rotation and every surviving exterior,
        # without reading the matching between a pair and its witness.
        menu = []
        tests = sorted({(x, y) for x, y, _ in orderings})
        if not tests:
            tests = [
                (i, j)
                for i in range(len(units))
                if i != slot
                for j in range(len(units))
                if j not in {slot, i}
            ][:8]
        for x, y in tests:
            order = [x, y] + [i for i in range(len(units)) if i not in (slot, x, y)]
            seen = 1 << slot
            chain = []
            for i in order:
                seen |= 1 << i
                if seen in bans:
                    break
                chain.append(next(iter(units[i])))
            else:
                for e, (p, v, _) in winners.items():
                    cost = p
                    mask = v
                    for a, b in reversed(chain):
                        mask, z = d.fitch.join(mask, b)
                        cost += a + z
                    scores = [cost + a + d.fitch.join(mask, b)[1] for a, b in bucket]
                    menu.append([x, y, e, scores])
        # Exact on this simultaneous context menu. Upgrade zero to full
        # equality only with the independent relaxed product bound.
        exact = d.bounds(list(bucket), answers[slot])
        effective = {}
        for i, (*_, z) in enumerate(menu):
            effect = sum(1 << p for p, (x, y) in enumerate(pairs) if z[x] != z[y])
            if effect:
                effective.setdefault(effect, i)
        stats = []
        need = 0
        for p, (x, y) in enumerate(pairs):
            gaps = [z[x] - z[y] for *_, z in menu]
            sq = sum(g * g for g in gaps)
            assert bool(sq) == bool(exact[x][y] or exact[y][x])
            if sq:
                need |= 1 << p
            stats.append([x, y, exact[x][y], -exact[y][x], sum(gaps), sq])

        @cache
        def cover(left):
            if not left:
                return ()
            b = left & -left
            return min(
                ((i, *cover(left & ~q)) for q, i in effective.items() if b & q),
                key=lambda r: (len(r), r),
            )

        rows.append(
            dict(
                slot=slot,
                blind=initial[slot],
                tests=len(menu),
                pairs=stats,
                selected=[menu[i] for i in cover(need)],
            )
        )
    return rows


def run(times, inputs):
    load()
    import a15_d2 as d

    out = []
    original = d.verify_pairs

    def wrapper(*args):
        out.append(separate(d, *args))
        return original(*args)

    old = sys.argv
    try:
        # Capture the verifier's in-memory premises before it consumes pair rows.
        d.verify_pairs = wrapper
        sys.argv = ["audit", str(R), str(B / "d2/new/all"), "--focus-only"]
        with redirect_stdout(sys.stderr):
            d.main()
    finally:
        sys.argv = old
        d.verify_pairs = original
    from .larch import read

    branches = [
        r["branch"]
        for r in read(B / "d2/new/all/interfaces.tsv")
        if int(r["box"]) == 107 and int(r["raw"])
    ]
    return dict(zip(branches, out, strict=True))
