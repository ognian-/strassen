"""Small additional menu, followed by a price proof independent of the enumeration."""

from itertools import combinations, permutations, product

from .common import old
from .jones import bits, minimize


def family():
    z = old("banks")
    p = z["prices"]
    masks = [v[2] for v in z["proof"]]
    groups = [[i for _, i in t] for s, t in old("triangle")["groups"] if any(s)]
    return p, masks, groups


sizes = [(3, 3, *ns) for ns in sorted(set(permutations((1, 2, 2))))]


def obligations(p, masks, groups, cap):
    out = []
    for ns in sizes:
        pools = [
            sorted(
                (sum(p[j] for j in t), sum(1 << j for j in t))
                for t in combinations(g, n)
            )
            for g, n in zip(groups, ns)
        ]
        extra = cap - sum(q[0][0] for q in pools)
        for T in product(*[[t for t in q if t[0] < q[0][0] + extra] for q in pools]):
            if sum(c for c, _ in T) >= cap:
                continue
            bank = sum(m for _, m in T)
            out.append(
                (
                    sum(
                        1 << i
                        for i, m in enumerate(masks)
                        if (bank & m).bit_count() < 3
                    ),
                    bank,
                )
            )
    return out


def dual(p, masks, groups, ids):
    for total in range(100):
        for a in range(total + 1):
            b = total - a
            adjusted = [
                v - a * (masks[ids[0]] >> j & 1) - b * (masks[ids[1]] >> j & 1)
                for j, v in enumerate(p)
            ]
            values = [
                sum(sum(sorted(adjusted[i] for i in g)[:n]) for g, n in zip(groups, ns))
                + 3 * total
                for ns in sizes
            ]
            if min(values) >= 36995:
                return ids, [a, b], values
    raise AssertionError()


def run(times, inputs):
    p, masks, groups = family()
    obs = obligations(p, masks, groups, old("banks")["price"])
    sol = minimize(m for m, _ in obs)
    sol["witnesses"] = [
        next(list(bits(b)) for m, b in obs if m == q) for q in sol["obligations"]
    ]
    sol["dual"] = dual(p, masks, groups, sol["first"][0])
    sol["count"] = len(obs)
    return sol
