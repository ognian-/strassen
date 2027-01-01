"""One weighted vector. Isolate powers in degrees 32 and 33 on the Fermat fourfold."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from math import comb, gcd, prod

from .horizons import emit

V = {
    t: tuple(a * t % 33 for a in (19, 7, 13, 10, 28, 22))
    for t in range(1, 33)
    if gcd(t, 33) == 1
}
Z = (0,) * 6


def words(k, d=5):
    """Exponents in d variables."""
    if d == 1:
        yield (k,)
    else:
        for i in range(k + 1):
            for r in words(k - i, d - 1):
                yield (i, *r)


def vanishes(b):
    return all(any(x + y >= 33 for x, y in zip(b, v)) for v in V.values())


def common():
    # Within either band a shorter solution has all five unit extensions
    # among the survivors of one higher degree in the first five variables.
    grids = {}
    for z in (0, 11):
        k = 33 - z
        active = {u for u in words(k) if vanishes((*u, z))}
        while True:
            grids[k, z] = active
            if not active:
                break
            k -= 1
            prev = {(u[0] - 1, *u[1:]) for u in active if u[0]}
            active = {
                u
                for u in prev
                if all(
                    tuple(x + (j == i) for j, x in enumerate(u)) in active
                    for i in range(5)
                )
            }
            assert all(vanishes((*u, z)) for u in active)
    result = {
        k: {(*u, z) for z in range(22) for u in grids.get((k - z, 11 * (z >= 11)), ())}
        for k in range(34)
    }
    assert [len(result[k]) for k in range(34)] == [0] * 32 + [15, 95]
    return result, [[k, z, comb(k + 4, 4), len(v)] for (k, z), v in grids.items()]


def shifts(n):
    return [
        tuple(s.count(i) for i in range(6))
        for s in combinations_with_replacement(range(6), n - 1)
    ]


def reduction(v, J):
    n = sum(J) + 1
    r = Fraction(
        prod(33 * l - x for x, j in zip(v, J) for l in range(1, j + 1)),
        33 ** (n - 1) * prod(range(3, n + 2)),
    )
    return [r.numerator, r.denominator]


def add(x, y):
    return tuple(a + b for a, b in zip(x, y))


def power_row(h, sh, counts, z):
    """Return all explicit contributors and an existence witness for each mixed collision."""
    n = len(counts) - 1
    for t, v in V.items():
        for J in sh:
            e = tuple(32 + 33 * j - x - y for x, j, y in zip(v, J, h))
            if min(e) < 0:
                continue
            if c := counts[n][e]:
                yield t, J, c
            for j in range(1, n + 1):
                if e[5] >= j * z and any(
                    e[5] >= y[5] + j * z and all(a >= b for a, b in zip(e, y))
                    for y in counts[n - j]
                ):
                    yield t, J, "tail"
                    break


def isolated(active, n, z):
    """All candidates at the start of one simultaneous pass."""
    counts = [Counter({Z: 1})]
    for _ in range(n):
        partial = Counter()
        for x, mult in counts[-1].items():
            for y in active:
                partial[add(x, y)] += mult
        counts.append(partial)
    sh = shifts(n)
    for b in sorted(active):
        found = False
        for t, v in V.items():
            for J in sh:
                h = tuple(32 + 33 * j - x - n * y for x, y, j in zip(v, b, J))
                if min(h) < 0:
                    continue
                if list(power_row(h, sh, counts, z)) == [(t, J, 1)]:
                    yield b, t, J, h, reduction(v, J)
                    found = True
                    break
            if found:
                break


def schedule(active, orders, z):
    for n in orders:
        witness = list(isolated(active, n, z))
        yield {
            "before": len(active),
            "degree": sum(next(iter(active))),
            "order": n,
            "floor": z,
            "witness_b_t_J_h_C": witness,
        }
        active.difference_update(b for b, *_ in witness)


def tail(active):
    """R=11 at the intermediate stage. Then 1<=R<=10 after the final three passes."""
    low = {t: v for t, v in V.items() if v[5] == 11}
    seen = Counter()
    for b, c in combinations_with_replacement(sorted(active), 2):
        for w in V.values():
            if w[5] != 22:
                continue
            for J in shifts(2):
                h = tuple(32 + 33 * j - x - y for j, x, y in zip(J, w, add(b, c)))
                if min(h) < 0:
                    continue
                assert h[5] == 10
                seen[h] += 1
                for v in low.values():
                    assert any(x + y > 32 for x, y in zip(h[:5], v[:5]))
    gaps = Counter(
        sum(max(0, x - y) for x, y in zip(a, b))
        for a, b in combinations(low.values(), 2)
    )
    assert min(gaps) > 22
    # Cover degree 22, hence every smaller degree, even just by this cyclic subgroup.
    subgroup = [low[2 * pow(16, i, 33) % 33] for i in range(5)]
    histogram = Counter(
        sum(all(x + y <= 32 for x, y in zip(u, v)) for v in subgroup) for u in words(22)
    )
    assert not histogram[0] and sum(histogram.values()) == comb(26, 4)
    indices = []
    for r in range(11, 0, -1):
        n = (11 + r) // r
        s = n * r
        assert 12 <= s <= 22
        mult = reduction(low[2], (0,) * 5 + (n - 1,))
        indices.append([r, n, s, s - 12, mult])
    return {
        "mixed_R11_pair_hits_with_multiplicities": sorted(seen.items()),
        "pair_trials": comb(len(active) + 1, 2) * 10 * 6,
        "half_L1_in_low": sorted(gaps.items()),
        "first_five_cover_multiplicity_at_22": sorted(histogram.items()),
        "low_cyclic": subgroup,
        "R_order_s_h5_C": indices,
    }


def stopping():
    """All possible leading degrees in the free tail, then the smooth degree-33 example."""
    data = []
    for k in range(22, 34):
        lead = []
        for r in range(int(k == 33), k - 21):
            d = 33 - k + r
            n = (11 + d) // d
            s = d * n
            assert 12 <= s <= 22 and 72 - r * n + s - 12 == 60 + n * (33 - k)
            assert all((k - r) * j > 33 * j - 12 for j in range(1, n))
            lead.append(n)
        data.append([k, lead])
    assert 5**33 != 1
    for c in range(1, 5):
        t = Fraction(33 * c - 165, 32)
        assert 33 * c * t**32 > 1
    return data


def run():
    """Power elimination through degree 33, retaining the entire tail and every character."""
    lists, grid = common()
    active = lists[33]
    exponents = {k: sorted(lists[k]) for k in (32, 33)}
    log = list(schedule(lists[32], [2], 22))
    log.extend(schedule(active, [2, 2, 2], 22))
    assert len(active) == 20 and all(b[5] == 0 for b in active)
    before = sorted(active)
    free = tail(active)
    log.extend(schedule(active, [3, 2, 3], 23))
    assert [len(r["witness_b_t_J_h_C"]) for r in log] == [15, 60, 10, 5, 5, 5, 5]
    assert len(active) == 5 and all(max(b) == 33 for b in active)
    return {
        "characters": sorted(V.items()),
        "termwise_grid_k5_z_count_live": grid,
        "extras": exponents,
        "passes": log,
        "before_lifting_floor": before,
        "tail": free,
        "orders_by_degree_and_leading_R": stopping(),
        "remaining_explicit": sorted(active),
    }


if __name__ == "__main__":
    emit(run)
