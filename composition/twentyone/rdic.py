"""Find minimal addressed proofs for functional 20 after two deletions."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..twenty.rdic import indices, prev, u, verify


def coefficients(rows, target, level):
    # Modulo 2^level eliminate a unit pivot in each odd column.
    # An even residual can be divided by two along with the target.
    def solve(A, b, m):
        if not any(b):
            return [0] * len(A)
        for i, r in enumerate(A):
            for j, x in enumerate(r):
                if x % 2:
                    v = pow(x, -1, m)

                    def drop(t):
                        return [(y - t[j] * v * z) % m for y, z in zip(t, r)]

                    ans = solve([drop(w) for k, w in enumerate(A) if k != i], drop(b), m)
                    ans.insert(i, 0)
                    ans[i] = (b[j] - sum(w[j] * a for w, a in zip(A, ans))) * v % m
                    return ans
        if any(x % 2 for x in b):
            raise ArithmeticError("inconsistent")
        return solve([[x // 2 for x in r] for r in A], [x // 2 for x in b], m // 2)

    return solve(rows, [(target >> j & 1) << (level - 1) for j in range(len(rows[0]))], 1 << level)


def run(times, inputs):
    c = 3085553
    loops = next(r["loops"] for r in u.charts() if r["centre"] == c)
    axes = (*u.BASES, 48)
    obs = {b: u.observe(loops, b) for b in axes}
    keys = [(b, i) for b in axes for i in range(len(obs[b]))]
    data = [obs[b][i] for b, i in keys]
    target = 20
    literal = [data[keys.index(k)] for k in [(10, 3), (12, 3), (48, 1)]]

    @cache
    def flags(m):
        return u.flags(u.reduce_flags([data[i] for i in indices(m)]))

    def contains(m, d):
        return not prev.outside(flags(m)[d - 1], target)

    cases = [[], []]
    for m in range(1, 64):
        active = [i for i, (b, j) in enumerate(keys) if b == 48 or m >> axes.index(b) & 1]
        mask = sum(1 << j for j in active)
        for i, j in combinations(active, 2):
            s = mask ^ (1 << i) ^ (1 << j)
            if all(any(data[h] == r for h in indices(s)) for r in literal):
                continue
            for d in (2, 3):
                if contains(s, d):
                    cases[d - 2].append((s, m, i, j))
    # Enumerate support-minimal witnesses within each available panel.
    # If a witness is known, any other minimal one omits one of its rows.
    records = []
    for d, group in enumerate(cases, 2):
        proofs = {}

        @cache
        def explore(s):
            if not contains(s, d):
                return
            w = next((k for k in proofs if k & s == k), None)
            if w is None:
                w = s
                for i in indices(s):
                    if contains(w ^ (1 << i), d):
                        w ^= 1 << i
                assert not any(contains(w ^ (1 << i), d) for i in indices(w))
                arrival = next(h for h in range(1, d + 1) if contains(w, h))
                proof = dict(
                    rows=[keys[i] for i in indices(w)],
                    functional=target,
                    arrival=arrival,
                    dual=coefficients([data[i] for i in indices(w)], target, arrival),
                )
                verify(proof, obs)
                proofs[w] = proof
            for i in indices(w):
                explore(s ^ (1 << i))

        # One search per missing literal vector covers all subpanels.
        for r in literal:
            explore(sum(1 << i for i, v in enumerate(data) if v != r))
        freq = Counter()
        for s, m, i, j in group:
            ids = tuple(k for k, w in enumerate(proofs) if w & s == w)
            if not ids:
                raise ArithmeticError("coverage")
            freq[ids] += 1
        records.append(
            dict(
                level=d,
                cases=len(group),
                proofs=list(proofs.values()),
                types=[[k, v] for k, v in sorted(freq.items())],
            )
        )
    return dict(centre=c, records=records)
