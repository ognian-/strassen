"""Two marginal decisions on one physical row, one shared prefix cache."""

from functools import cache
from itertools import combinations

from ..thirty.packing import p


def pair(probes, a, b):
    # The cache contains up to two scheduled raw answers. No extra
    # communication between the two decisions is priced or allowed.
    @cache
    def goal(i, s):
        return not s or p.meet(s, (a, b)[i])

    @cache
    def best(i, clean, spent):
        all_ = clean | spent
        if goal(i, all_):
            return (0, 0)
        return min(
            (
                (
                    1
                    + max(
                        best(i, clean & y, (spent & y) | (clean & ~y))[0]
                        for y in (x, ~x)
                    ),
                    j,
                )
                for j, x in enumerate(probes[6:], 1)
                if all_ & x and all_ & ~x
            ),
            default=(99, 0),
        )

    @cache
    def profile(i, clean, spent, pick=None):
        # For a fixed true row, follow the private minimax tree. Return
        # honest length and longest length with the remaining fault budget.
        # Each actual substitution flips the bit, so the sets are disjoint.
        assert not clean & spent
        value, j = best(i, clean, spent)
        if pick is not None:
            j = pick
        if j == 0:
            assert value == 0
            return {
                1 << k: (0, 0)
                for k in range((clean | spent).bit_length())
                if (clean | spent) >> k & 1
            }
        x = probes[5 + j]
        child = {y: profile(i, clean & y, (spent & y) | (clean & ~y)) for y in (x, ~x)}
        out = {}
        left = clean | spent
        while left:
            bit = left & -left
            left -= bit
            y = x if x & bit else ~x
            plain, worst = child[y][bit]
            if clean & bit:
                worst = max(worst, child[~y][bit][0])
            out[bit] = 1 + plain, 1 + worst
        assert max(z[1] for z in out.values()) >= value
        return out

    @cache
    def actual(clean, spent):
        options = []
        for i in range(2):
            cap = best(i, clean, spent)[0]
            vals = []
            union = clean | spent
            for j, x in enumerate(probes[6:], 1) if cap else [(0, 0)]:
                if cap and not (union & x and union & ~x):
                    continue
                q = profile(i, clean, spent, j)
                vals.append((j, max(z[1] for z in q.values()) == cap, q))
            options.append(vals)
        joint = []
        for i, a, x in options[0]:
            for j, b, y in options[1]:
                assert x.keys() == y.keys()
                v = max(max(x[t][0] + y[t][1], x[t][1] + y[t][0]) for t in x)
                joint.append((v, i, j, a and b))
        return min(r for r in joint if r[3]), min(joint)

    def branch(t, bank):
        states = [(t, 0)]
        for j in bank:
            x = probes[6 + j]
            states = [
                (a & y, (b & y) | (a & ~y))
                for a, b in states
                for y in (x, ~x)
                if a | (b & y)
            ]
        answers = [actual(*z) for z in states]
        return [
            [len(bank) + max(v[0] for v in group), bank, group]
            for group in zip(*answers)
        ]

    result = []
    for t in probes[:6]:
        opts = []
        row = []
        for limit in (0, 1, 2):
            opts.extend(branch(t, h) for h in combinations(range(5), limit))
            row.append([min(q) for q in zip(*opts)])
        result.append(row)
    weights = [[max(r[j][i][0] for r in result) for j in range(3)] for i in range(2)]
    profile.cache_clear()
    return weights, result


def obstruction(probes, a, b):
    # A clean path must see each distinguishing set twice. These four
    # sets are pairwise disjoint and work for both private actions.
    root = probes[0]
    target = 7
    assert root >> target & 1

    def word(t):
        return sum((x >> t & 1) << j for j, x in enumerate(probes[6:]))

    supports = []
    rivals = []
    for i in [8, 9, 11, 14]:
        assert root >> i & 1 and all(
            not p.meet((1 << target) | (1 << i), z) for z in (a, b)
        )
        diff = word(target) ^ word(i)
        assert diff and all(not diff & x for x in supports)
        supports.append(diff)
        rivals.append([i, word(i), a[i], b[i]])
    return dict(
        target=[target, word(target), a[target], b[target]],
        rivals=rivals,
        supports=supports,
    )


def run(times, inputs):
    from .common import prev

    work, _, extra, _ = p.old.prepare()
    records = []
    control = prev("packing")["joint"]
    examples = []
    for row, oldbest, _ in control:
        _, j, _ = extra[row]
        probes, v = work[j]
        a = tuple(p.old.old.first(v))
        b = tuple(sum(1 << z for z in range(3) if x & (73 << z)) for x in v)
        if row == 204:
            proof = obstruction(probes, a, b)
        (ties, free), policies = pair(probes, a, b)
        assert all(x >= y >= z for x, y, z in zip(oldbest, ties, free))
        records.append([row, oldbest, ties, free])
        if len(examples) < 10 and oldbest != free:
            examples.append([row, policies])
    return dict(
        proof=proof, rows=records, free=len(extra) - len(records), examples=examples
    )
