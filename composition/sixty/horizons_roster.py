"""A protected issue and delayed quota probes on the installed receipt graph."""

from functools import lru_cache
from itertools import pairwise, product

from ..fiftynine.durable import hits, pur
from ..fiftyseven import horizons_purchases as buys


def announce():
    # The priority choice matters before a possible last, hidden quota.
    tests = []
    for n in (2, 3, 9, 21, 100):
        m = buys.increments(n, 1).tolist()

        def out(a, b, q, prior=False, m=m):
            scores = {
                i: a * r[0] + b * r[1] for i, r in enumerate(m) if i.bit_count() <= q
            }
            tied = [i for i, x in scores.items() if x == max(scores.values())]
            return tied[:1] if prior else tied

        lanes = []
        for a, b in [(1, 0), (0, 1), (n - 1, n), (2 * n - 2, n)]:
            lanes.append(
                [a, b, [[out(a, b, q, p) for q in (1, 2)] for p in (False, True)]]
            )
        assert lanes[0][2] == [[[1], [1, 3, 5]], [[1], [1]]]
        assert lanes[2][2] == [[[1, 2], [3]], [[1], [3]]]
        # Delayed release of an A-only ticket. Histogram of the N+1
        # residual signatures including arbitrary continuations.
        tests.append(
            {
                "scale": n,
                "lanes": lanes,
                "gate": len(
                    {tuple(int(i + j >= n) for j in range(n + 1)) for i in range(n + 1)}
                ),
            }
        )
    return tests


def installation():
    raw, sig, _roster, arrive = pur.alphabets()
    data = pur.past(54, "priorityclauses")
    masks = [pur.expand(q, len(data["marks"])) for q in data["parts"]]
    result = {}

    @lru_cache(None)
    def distance(i, j):
        return len(pur.swaps(raw[i], raw[j]))

    for mode in ("first", "recent"):
        E, _ = pur.letters(mode, data, masks)
        K = list(E)
        base = [450, 486, 563, 576, 702, 774]
        A = K[559:564]
        blocks = [K[i] for i in base]
        blocks[2] = pur.union(A)
        U = pur.union(blocks)
        P = pur.private(tuple(blocks))
        R = P[2] & ~A[0]
        common = P[2] & A[0]
        assert common and all((x & common) == common for x in A)
        assert [(x & R).bit_count() for x in A] == list(range(5))
        assert all((u & R) & ~v == 0 for u, v in pairwise(A))
        outside = [i for i, x in enumerate(K) if x & ~U and x & R == R]
        X = sorted({K[i] & ~U for i in outside})
        assert all(
            (E[K[i]][0][2], E[K[i]][0][1]) in arrive
            for i in outside + base + list(range(559, 564))
        )
        # Every ordered first loss has a triple with private outside parts.
        # Optimize one uniform turnover cap for fixed issued raw priorities.
        source = base[:2] + list(range(559, 564)) + base[3:]
        groups = [0, 1, 2, 2, 2, 2, 2, 3, 4, 5]
        start = {
            i: min(r for r, x in enumerate(sig) if x == E[K[i]][0][0]) for i in source
        }

        def near(r, i, E=E, K=K):
            return min(
                (distance(r, t), t) for t, x in enumerate(sig) if x == E[K[i]][0][0]
            )

        bills = {i: max(near(r, i)[0] for r in start.values()) for i in outside + base}
        neutral = min((bills[i], i) for i in base if not K[i] & (common | R))
        policy = []
        for pos, g in zip(source, groups, strict=True):
            if mode == "first":
                need = min(
                    (near(start[pos], i)[0], i)
                    for i in base
                    if not K[i] & P[g] and not K[i] & (R | common)
                )
            else:
                need = None
            options = {}
            for i in outside:
                cost = bills[i]
                mark = K[i] & ~U
                if mark not in options or (cost, i) < options[mark]:
                    options[mark] = cost, i
            best = None
            first_choices = {}
            for i in outside:
                if mode == "recent" and not P[g] & ~K[i]:
                    continue
                if mode == "recent" and g == 2 and not common & ~K[i]:
                    continue
                x = K[i] & ~U
                first_choices[x] = min(first_choices.get(x, (1000, 0)), (bills[i], i))
            for x, (_, i) in first_choices.items():
                if best and bills[i] > best[0]:
                    continue
                # Capacity can require this first type again, hence price
                # from every issued source even for the first type.
                for y, (c, j) in options.items():
                    if (best and c > best[0]) or not x & ~y or not y & ~x:
                        continue
                    for z, (d, l) in options.items():
                        h = max(bills[i], c, d, neutral[0], need[0] if need else 0)
                        if (
                            (not best or (h, i, j, l) < best)
                            and z & ~(x | y)
                            and x & ~(y | z)
                            and y & ~(x | z)
                        ):
                            candidate = h, i, j, l
                            if best is None or candidate < best:
                                best = candidate
            assert best
            policy.append([pos, g, need, best])
        # First record actual counts on the indivisible k=11 issue.
        totals = []
        for k in (4, 5, 10, 11, 16):
            delta = max(0, (k - (10 if mode == "first" else 11) + 4) // 5)
            k0 = k - 1 if mode == "first" else k
            caps = [delta + 2] * 4 + [delta + 2 + (mode == "recent")]
            if k == 4:
                cuts = [1, 1, 1, 1, 0]
            else:
                cuts = [1] * 5
                for j in reversed(range(5)):
                    cuts[j] += min(k - sum(cuts), caps[j] - 1)
            assert sum(cuts) == k
            issue = [i for i in base if i != 563 for _ in range(k)]
            issue.extend(
                i
                for i, c in zip(range(563, 558, -1), cuts, strict=True)
                for _ in range(c)
            )
            W = [K[i] for i in issue]
            assert len(hits(W, k)) == 6 * k
            first = []
            for pos, g, need, best in policy:
                if pos not in issue:
                    continue
                v = W.copy()
                v[issue.index(pos)] = K[need[1] if need else best[1]]
                first.append(len(hits(v, k - 1)))
            assert min(first) >= k0
            totals.append([k, delta, cuts, first])
        result[mode] = {
            "sources": sorted(start.items()),
            "neutral": neutral,
            "policy": policy,
            "totals": totals,
            "profiles": len(X),
        }
    return result


def control(k):
    """Enumerate all possible partial counts at a protected middle-first issue."""
    d = max(0, (k - 11 + 4) // 5)
    largest = [d + 2] * 4 + [d + 3]
    for i in range(sum(largest) - k):
        largest[4 - i] -= 1
    counts = [0] * 3
    # h is the number of lost A incumbents, w that of losses elsewhere.
    # First outsider remains. A-only histories keep one outsider and use
    # the common witness. All other cases enter the ordinary bracketing test.
    for q in product(*(range(v + 1) for v in largest)):
        h = k - sum(q)
        for t in range(d + 2, k - 1):
            w = k - h - t
            if w <= 0:
                continue
            for u in range(1, min(k - t - 1, 2 * d + 5) + 1):
                levels = [u + sum(q[:i]) for i in range(5)]
                if u >= t - d:
                    counts[0] += 1
                elif any(t - d <= x <= t for x in levels):
                    counts[1] += 1
                else:
                    assert t - d - 1 in levels
                    assert u < 2 * d + 5
                    counts[2] += 1
    return [k, d, largest, counts]


def run():
    return {
        "graph": announce(),
        "issue": installation(),
        "brackets": [control(k) for k in (11, 12, 16, 21)],
    }
