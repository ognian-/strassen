"""Missing labels in two finite examples and the archived Campaign XII compiler."""

import json
from collections import defaultdict
from functools import lru_cache, reduce
from itertools import combinations, combinations_with_replacement, product
from math import prod
from operator import and_

from .campaign6 import report_json
from .campaign12 import ARCHIVE
from .geometry import indices
from .ten.digits import smith
from .twelve import reuse

P = 7
POINTS = tuple(product(range(P), repeat=3))
KEYS = tuple(product(range(1, P), repeat=2))


def fibres():
    # The norm of the diagonal and its Smith product already reduce
    # positive, sorted four-entry lists with these parameters to two.
    records = []
    for v in combinations_with_replacement(range(1, 58), 4):
        if sum(v) != 60 or sum(x * x for x in v) != 1418 or prod(v) != 9900:
            continue
        endpoint = [[int(i == j) for j, m in enumerate(v) for _ in range(m)] for i in range(4)]
        d = [[sum(a * b for a, b in zip(u, w)) for w in endpoint] for u in endpoint]
        if smith(endpoint) != [1] * 4 or smith(d) != [1, 1, 30, 330]:
            raise ArithmeticError("endpoint comparison")
        records.append(
            dict(
                sizes=v,
                per_endpoint=max(v),
                bits=(max(v) - 1).bit_length(),
                fixed_tensor=len(endpoint[0]) // len(endpoint),
                divisible_by_22=sum(x % 22 == 0 for x in v),
            )
        )
    return records


@lru_cache(None)
def levels(k):
    a, b = k
    return tuple((x + a * y + b * z) % P for x, y, z in POINTS)


def matrix(keys, saturated=False):
    """Use levels 0 through 5, omitting 6. Rows are points."""
    return [
        [
            (int(s == r) - int(s == 6) if saturated else P * (s == r) - 1)
            for s in row
            for r in range(6)
        ]
        for row in zip(*map(levels, keys), strict=True)
    ]


def gram():
    # Directly check the intersections underlying every entry of both
    # column Gram matrices. Each column has a 49-point positive support.
    planes = [{i for i, v in enumerate(levels(k)) if v == r} for k in KEYS for r in range(6)]
    norm = 0
    for i, a in enumerate(planes):
        for j, b in enumerate(planes):
            g = P * P * len(a & b) - P * (len(a) + len(b)) + len(POINTS)
            marked = g if i // 6 == j // 6 else 0
            if g != marked or g != 343 * (7 * (i == j) - (i // 6 == j // 6)):
                raise ArithmeticError("Gram")
            if i == j:
                norm += g
    return dict(
        columns=len(planes), squared_norm=norm, determinant_exponent=len(KEYS) * (3 * 6 + 5)
    )


def filtration(rows, track=False):
    """Reduce unit pivots modulo 7^4, dividing the remaining rows by 7.

    Trace rows only for the two scaled left inverses. At depth d the stored
    combination times the input equals 7^d times the pivot modulo 49.
    """
    n = len(rows[0])
    pending = [
        (v, [int(i == j) for i in range(len(rows))] if track else None) for j, v in enumerate(rows)
    ]
    pivots = {}
    profile = []
    for d in range(4):
        mod = P ** (4 - d)
        nxt = []
        before = len(pivots)
        for v, w in pending:
            for j, (u, e, z) in pivots.items():
                c = v[j] % mod
                if not c:
                    continue
                v = [(a - c * b) % mod for a, b in zip(v, u)]
                if track:
                    multiplier = c * P ** (d - e)
                    w = [(a - multiplier * b) % 49 for a, b in zip(w, z)]
            j = next((i for i, x in enumerate(v) if x % P), None)
            if j is None:
                if any(x % mod for x in v):
                    nxt.append(([x // P for x in v], w))
                continue
            scale = pow(v[j], -1, mod)
            u = [x * scale % mod for x in v]
            pivots[j] = (u, d, [x * scale % 49 for x in w] if track else None)
            if len(pivots) == n:
                break
        profile.append(len(pivots) - before)
        pending = nxt
        if len(pivots) == n:
            break
    if len(pivots) != n:
        raise ArithmeticError("unresolved Smith factors")
    return profile + [0] * (4 - len(profile)), pivots


def decoder(keys, pivots):
    """Construct an integer L with L D = 7 I on the saturated block bases D."""
    n = 6 * len(keys)
    planes = [[[j for j, s in enumerate(levels(k)) if s == r] for r in range(7)] for k in keys]

    def apply(w):
        result = []
        for group in planes:
            sums = [sum(w[j] for j in plane) for plane in group]
            result.extend(v - sums[-1] for v in sums[:-1])
        return result

    out = []
    for i in range(n):
        target = [int(i == j) for j in range(n)]
        residual = target
        w = [0] * len(POINTS)
        for j, (u, d, z) in pivots.items():
            if d > 1:
                raise ArithmeticError("one factor of seven is insufficient")
            c = residual[j]
            if c:
                residual = [(a - c * b) % P for a, b in zip(residual, u)]
                multiplier = c * P ** (1 - d)
                w = [(a + multiplier * b) % 49 for a, b in zip(w, z)]
        if any(residual):
            raise ArithmeticError("row solve")
        # H sums over levels 0,...,5. H D = 49 I exactly. Remove
        # the multiple of 49 left by the modular construction.
        for j, x in enumerate(apply(w)):
            correction, rem = divmod(P * target[j] - x, 49)
            if rem:
                raise ArithmeticError("modular inverse")
            for pos in planes[j // 6][j % 6]:
                w[pos] += correction
        if apply(w) != [P * x for x in target]:
            raise ArithmeticError("integer inverse")
        out.append(w)
    return out


def exponent(h):
    return sum(i * c for i, c in enumerate(h))


def block(keys, construct=False):
    a, _ = filtration(matrix(keys))
    d, pivots = filtration(matrix(keys, True), construct)
    if exponent(a) != exponent(d) + 5 * len(keys) or d[3] != 0:
        raise ArithmeticError("lattice chain")
    result = dict(
        directions=len(keys), packet=a, separately_saturated=d, cross_index_exponent=exponent(d)
    )
    if construct:
        left = decoder(keys, pivots)
        result["decoder"] = dict(
            rows=len(left), columns=len(POINTS), max_entry=max(abs(x) for v in left for x in v)
        )
    return result


def lower(source, target, b):
    # Minimum number of generators of each image modulo 7^k.
    return max(
        (sum(target[: max(0, k - b)]) + sum(source[:k]) - 1) // sum(source[:k])
        for k in range(1, len(target) + b + 1)
    )


def hit(family):
    """Minimum host menu meeting every nonempty admissible set, as bit masks."""

    @lru_cache(None)
    def visit(sets):
        if not sets:
            return ()
        edge = min(sets, key=int.bit_count)
        return min(
            ((i,) + visit(tuple(s for s in sets if not s >> i & 1)) for i in indices(edge)),
            key=lambda t: (len(t), t),
        )

    unique = set(family)
    return visit(tuple(sorted(s for s in unique if not any(t != s and t & s == t for t in unique))))


def compiler_trial():
    c = json.loads((ARCHIVE / "compiler.json").read_text())
    saved = json.loads((ARCHIVE / "reuse.json").read_text())
    programs = [reuse.matrix(c, r) for r in c["results"]]
    ref = c["winners"][1]["index"]
    masks = programs[ref]
    if masks != saved["tasks"]["matrix"]["cones"]:
        raise ArithmeticError("compiler reference")
    groups = defaultdict(lambda: defaultdict(list))
    choices = {}
    witnesses = []
    for m, (first, price, _) in enumerate(saved["choices"], 1):
        costs = [reuse.direct(v, m) for v in programs]
        if (first, price) != (costs.index(min(costs)), min(costs)):
            raise ArithmeticError("replay")
        choices[m] = sum(1 << i for i, w in enumerate(costs) if w == price)
        v = [masks[j] for j in indices(m)]
        n = len(v)
        grid = tuple(
            tuple(reduce(and_, s).bit_count() for s in combinations(v, j)) for j in range(1, n + 1)
        )
        profile = tuple(map(sum, grid))
        distinct = sum((-1) ** i * x for i, x in enumerate(profile))
        if distinct != costs[ref]:
            raise ArithmeticError("union")
        code = (m >> 5 & 1) + (m >> 6 & 1)
        for tag, key in (
            ("size", n),
            ("size_and_cost", (n, distinct)),
            ("singles", (n, profile[:1])),
            ("pairs", (n, profile[:2])),
            ("triples", (n, profile[:3])),
            ("all_orders", profile),
            ("by_position", grid),
            ("triples_and_code", (n, profile[:3], code)),
        ):
            groups[tag][key].append(m)
        if m in (25, 49, 97):
            witnesses.append(
                dict(
                    mask=m,
                    intersections=grid,
                    reference=distinct,
                    optimal=price,
                    hosts=list(indices(choices[m])),
                    label=code,
                )
            )

    table = {}
    for tag, buckets in groups.items():
        fixed = free = 0
        for g in buckets.values():
            menu = hit([choices[m] for m in g])
            fixed = max(fixed, len({next(indices(choices[m])) for m in g}))
            free = max(free, len(menu))
        table[tag] = dict(
            fibres=len(buckets),
            largest=max(map(len, buckets.values())),
            first_optimum=fixed,
            any_optimum=free,
        )
    # A linear trit that merges two requests with disjoint optimal sets fails.
    # Testing these necessary conditions alone suffices for the negative result.
    edges = [
        (tuple(indices(a)), tuple(indices(b)))
        for g in groups["pairs"].values()
        for a, b in combinations(g, 2)
        if not choices[a] & choices[b]
    ]
    survivors = sum(
        all((sum(w[i] for i in a) - sum(w[j] for j in b)) % 3 for a, b in edges)
        for w in product(range(3), repeat=9)
    )
    return dict(
        reference=ref,
        table=table,
        witnesses=witnesses,
        pair_constraints=len(edges),
        linear_candidates=3**9,
        linear_survivors=survivors,
        triple_collisions=[g for g in groups["triples"].values() if len(g) > 1],
    )


def run():
    joint = block(KEYS)
    one = block(KEYS[:1])
    if smith(matrix(KEYS[:1])) != [1] + [7] * 5:
        raise ArithmeticError("integer block")
    marked = [len(KEYS) * v for v in one["packet"]]
    two = [block([k for k in KEYS if sum(k) % 2 == j], True) for j in (0, 1)]
    # The other five pieces in either six-way partition are obtained
    # from this representative by rescaling one point coordinate.
    partial = {"lines": block(KEYS[:6]), "parabolas": block([(a, a * a % P) for a in range(1, P)])}
    return dict(
        histories=fibres(),
        gram=gram(),
        joint=joint,
        single=one,
        marked=marked,
        partial=partial,
        halves=two,
        compiler=compiler_trial(),
        bounds=[lower(joint["packet"], marked, b) for b in range(3)],
    )


if __name__ == "__main__":
    print(report_json(run()))
