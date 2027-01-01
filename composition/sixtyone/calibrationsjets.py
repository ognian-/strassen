"""LXI. Pair edits on surviving prefixes and permanent or renewable bank losses."""

from collections import Counter
from functools import cache
from itertools import permutations

from ..fiftynine.addressjets import budgets
from ..sixty.calibrationsjets import bits, project
from .calibrations import old, save


@cache
def prev(n, active, named, cap, G):
    result = 0
    for start in range(1 << n):
        for end in bits(G):
            diff = (start & active) ^ end
            if named & diff == named and diff.bit_count() <= cap:
                result |= 1 << start
                break
    return result


@cache
def plate(n, active, named, cap, G):
    levels = []
    while True:
        valid = [prev(n, active, named, cap, g) for g in G]
        start = (1 << (1 << n)) - 1
        for v in valid:
            start &= v
        levels.append(start)
        nxt = list(G)
        for i in range(len(G)):
            for j in range(len(G)):
                if i != j:
                    nxt[i] &= valid[j]
        if G == tuple(nxt) or not start:
            break
        G = tuple(nxt)
    return levels[0], levels[min(1, len(levels) - 1)], levels[-1]


def prefixes(name, n, G):
    prior = old(60, "calibrationsjets")["prefixes"][name]["prices"]
    full = (1 << (1 << n)) - 1
    records = []
    pairs = [p for p in range(1 << n) if p.bit_count() == 2]
    stats = Counter()
    for prefix, _, _, _, earlier in prior:
        withdraw = project(prefix, G)
        for marked in pairs:
            slots = list(bits(marked))
            projections = []
            for active, legal in withdraw:
                m = active & marked
                views = [sorted({x & m for x in bits(h)}) for h in legal]
                projections.append((m, views))
            both = sum(
                all(
                    all(((x ^ b) & m) in W for W in views)
                    for m, views in projections
                    for b in (0, m)
                )
                << x
                for x in range(1 << n)
            )
            joint = []
            for cap in range(1, n + 1):
                levels = [full] * 3
                for a, g in withdraw:
                    for k, u in enumerate(plate(n, a, marked & a, cap, g)):
                        levels[k] &= u
                alone = [earlier[cap - 1][2][1 << i] for i in slots]
                common = alone[0] & alone[1]
                assert levels[2] & ~common == 0
                joint.append([*levels, common])
                key = (cap, *(int(bool(x)) for x in [*levels, *alone, common]))
                stats[key] += 1
            assert joint[-1][1] == joint[-1][2] == both
            records.append([prefix, marked, joint])
    return {"masks": records, "summary": [[*k, v] for k, v in sorted(stats.items())]}


def banks():
    mat = old(58, "calibrations_decoder")["survey"]["overlap"]
    V = sorted(
        ((sum(mat[i][x] for i, x in enumerate(p)), p) for p in permutations(range(7))),
        reverse=True,
    )
    choices = sorted({v for v, _ in V})
    sizes = {v: sum(s >= v for s, _ in V) for v in choices}
    ceiling = 1 << len(V)
    avoid = [[ceiling - 1 for _ in range(7)] for _ in range(7)]
    for j, (_, p) in enumerate(V):
        for i, x in enumerate(p):
            avoid[i][x] ^= 1 << j

    @cache
    def pool(j, k):
        groups = [ceiling - 1]
        for i, x in enumerate(V[j][1]):
            groups += [g & avoid[i][x] for g in groups]
        return tuple((m, g) for m, g in enumerate(groups) if m.bit_count() == k)

    def lookup(kind, k, minscore, receipt=False):
        scope = (1 << sizes[minscore]) - 1

        @cache
        def second(S):
            for j in bits(S):
                if all(S & r for _, r in pool(j, k)):
                    return j
            return -1

        if kind == "refresh":
            valid = sum(
                1 << i for i in bits(scope) if all(scope & r for _, r in pool(i, k))
            )
        for i in bits(scope):
            first = []
            if kind == "triple":
                # Positive permanent losses force three pairwise disjoint permutations.
                allowed = scope & pool(i, 7)[0][1]
                allowed >>= i + 1
                allowed <<= i + 1
                for j in bits(allowed):
                    R = allowed & pool(j, 7)[0][1]
                    if R:
                        return [V[i], V[j], V[next(bits(R))]]
                continue
            if kind == "short":
                for j in bits(scope >> (i + 1)):
                    j += i + 1
                    good = scope >> (j + 1) << (j + 1)
                    for h, (x, y) in enumerate(zip(V[i][1], V[j][1])):
                        if x == y:
                            good &= avoid[h][x]
                    if good:
                        return [V[i], V[j], V[next(bits(good))]]
                continue
            for m, g in pool(i, k):
                S = g & scope
                if kind == "refresh":
                    q = next(bits(S & valid), -1)
                else:
                    q = second(S)
                if q < 0:
                    break
                if receipt:
                    first.append(
                        [
                            m,
                            V[q],
                            min(
                                max(
                                    V[
                                        next(
                                            bits(
                                                (scope if kind == "refresh" else S) & r
                                            )
                                        )
                                    ][0],
                                    0,
                                )
                                for _, r in pool(q, k)
                            ),
                        ]
                    )
            else:
                return [V[i], first]
        return None

    def best(kind, k):
        low, hi = 0, len(choices)
        while hi - low > 1:
            mid = (low + hi) // 2
            if lookup(kind, k, choices[mid]):
                low = mid
            else:
                hi = mid
        return [choices[low], lookup(kind, k, choices[low], True)]

    triple = best("triple", 7)
    reuse = best("short", 1)
    result = []
    for k in range(1, 8):
        result.append([k, best("permanent", k), best("refresh", k)])
    assert result[-1][1][0] == triple[0]
    assert result[-1][2][0] == 204
    return {"three": triple, "refresh_three_first": reuse, "adaptive": result}


def run():
    _, families = budgets()
    return {
        "pairs": {name: prefixes(name, n, G) for name, n, G in families},
        "banks": banks(),
    }


if __name__ == "__main__":
    save(run())
