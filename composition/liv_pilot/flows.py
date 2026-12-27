"""Moving centres on given label lists. All spectral evidence uses integer lags."""

from collections import Counter, defaultdict
from itertools import (
    accumulate,
    combinations,
    combinations_with_replacement,
    pairwise,
    product,
)
from math import comb

from .shells import dist, index, point

O = (0, 0)


def plus(a, b):
    return a[0] + b[0], a[1] + b[1]


def minus(a, b):
    return a[0] - b[0], a[1] - b[1]


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def radius(a):
    return dist(a, O)


def quadrant(v):
    x, y = v
    if abs(x) >= abs(y):
        return 0 if x >= 0 else 2
    return 1 if y > 0 else 3


def rotate(v, q):
    x, y = v
    for _ in range(q % 4):
        x, y = -y, x
    return x, y


def chart(labels, parents=None, inherit=False):
    """Place at a chosen earlier site. The initial site is the origin."""
    if not labels or labels[0] < 1:
        raise ValueError("use positive labels")
    n = len(labels) - 1
    if parents is None:
        parents = range(n)
    if len(parents) != n:
        raise ValueError("one parent per move")
    z, headings = [O], [0]
    for j, p in enumerate(parents, 1):
        if not 0 <= p < j or labels[j] < labels[j - 1]:
            raise ValueError("need a previous centre and nondecreasing labels")
        v = point(1 + labels[j] - labels[p])
        q = headings[p] if inherit else 0
        z.append(plus(z[p], rotate(v, q)))
        headings.append((q + quadrant(v)) % 4)
    return tuple(z)


def velocities(z):
    return tuple(minus(b, a) for a, b in pairwise(z))


def area2(z):
    return sum(cross(a, b) for a, b in pairwise((*z, z[0])))


def crossing(a, b, twice_p):
    """Transfer across the positive horizontal ray. Use half-open heights."""
    x, y = minus(plus(a, a), twice_p)
    u, v = minus(plus(b, b), twice_p)
    det = x * v - y * u
    if not det and x * u + y * v <= 0:
        raise ValueError("puncture touches the path")
    return int(y <= 0 < v and det > 0) - int(v <= 0 < y and det < 0)


def winding(z, twice_p):
    return sum(crossing(a, b, twice_p) for a, b in pairwise((*z, z[0])))


def lags(steps):
    """All coefficients of the temporal power, as pairs of integers."""
    result = []
    for h in range(len(steps)):
        real = imag = 0
        for (x, y), (a, b) in zip(steps, steps[h:]):
            real += x * a + y * b
            imag += x * b - y * a
        result.append((real, imag))
    return tuple(result)


def cyclic(c):
    return (c[0],) + tuple((x + a, y - b) for (x, y), (a, b) in zip(c[1:], c[:0:-1]))


def boundary_hits(r, end, area):
    """Isolated intersections of det(u,end)=area with square sides."""
    a, b = end
    for t in {-r, r}:
        if a and (b * t - area) % a == 0:
            yield t, (b * t - area) // a
        if b and (a * t + area) % b == 0:
            yield (a * t + area) // b, t


def recover(total, r, s, end, area):
    """Return all compatible ordered gaps in a bounded number of point tests."""
    if min(total, r, s) < 0:
        return ()
    if end == O:
        d = (total - 4 * r) // 2
        gaps = {d, total - d}
    else:
        hits = set(boundary_hits(r, end, area))
        hits.update(minus(end, v) for v in boundary_hits(s, end, -area))
        if r == s and r and 0 in end:
            # When both segments lie along full sides, turn to vertical.
            q = int(end[1] == 0)
            h = rotate(end, q)[1]
            base = (2 * r - 1) ** 2 - 1
            for sign in (-1, 1):
                twice_y = (h + sign * (total + 4 * q * r - 2 * base - 6 * r)) % (8 * r)
                if twice_y > 2 * r:
                    twice_y -= 8 * r
                if twice_y % 2 == 0:
                    hits.add(rotate((sign * r, twice_y // 2), -q))
        gaps = {index(*u) - 1 for u in hits if radius(u) == r}
    answers = []
    for d in sorted(gaps):
        if 0 <= d <= total:
            u, v = point(d + 1), point(total - d + 1)
            if (radius(u), radius(v), plus(u, v), cross(u, v)) == (r, s, end, area):
                answers.append((d, total - d))
    return tuple(answers)


PROBES_64 = ((6, 1), (4, 7), (-1, 6), (-7, 5), (-6, 1))


def observed_winds(z):
    # winding takes twice the probe. Scale the polygon instead of rounding.
    enlarged = tuple((32 * x, 32 * y) for x, y in z)
    return tuple(winding(enlarged, p) for p in PROBES_64)


def triples():
    """Common decoder data are the outer labels and the two increment rings."""
    counts = defaultdict(lambda: defaultdict(Counter))
    pairs = Counter()
    seen = {}
    power_pairs = Counter()
    for a, b, c in combinations_with_replacement(range(1, 33), 3):
        t = a, b, c
        d, e = b - a, c - b
        u, v = point(d + 1), point(e + 1)
        public = a, c, radius(u), radius(v)
        sites = tuple(minus(point(i), point(a)) for i in t)
        for mode, z in (
            ("absolute", sites),
            ("first", chart(t, (0, 0))),
            ("previous", chart(t)),
            ("inherited", chart(t, inherit=True)),
        ):
            power = lags(velocities(z))
            end, area = z[2], area2(z)
            assert power[1][1] == area
            # A nondegenerate triangular winding field gives its vertices
            # and orientation. Treat it as zero a.e. on collinear triples.
            tests = {
                "public": (),
                "endpoint": end,
                "area2": area,
                "power": power,
                "winding_field": z if area else (),
                "power_and_winding": (power, z if area else ()),
                "endpoint_area": (end, area),
                "endpoint_area_flag": (end, area, int(d > e) if end == O else 0),
            }
            if mode == "previous":
                old = seen.setdefault((public, power), z)
                if old != z:
                    assert old == tuple(minus(O, x) for x in z)
                    power_pairs["triangles" if area else "retracings"] += 1
                tests["power_and_five_probes"] = power, observed_winds(z)
                tests["power_and_sign"] = power, int((u[0] or u[1]) > 0)
            for name, value in tests.items():
                counts[mode][name][public, value] += 1
        end = plus(u, v)
        candidates = recover(c - a, radius(u), radius(v), end, cross(u, v))
        if end == O and d != e:
            assert set(candidates) == {(d, e), (e, d)}
        else:
            assert candidates == ((d, e),)
        if d < e and end == O:
            pairs[d, e] += 1

    def summary(data):
        hist = Counter(data.values())
        assert sum(data.values()) == comb(34, 3)
        return {
            "classes": len(data),
            "singletons": hist[1],
            "largest": max(hist),
            "remaining_fixed_bits_over_census": sum(
                f * (f - 1).bit_length() for f in data.values()
            ),
        }

    result = {
        mode: {k: summary(c) for k, c in rows.items()} for mode, rows in counts.items()
    }
    assert counts["previous"]["endpoint_area"].total() == 5984
    assert Counter(counts["previous"]["endpoint_area"].values()) == {
        1: 5776,
        2: sum(pairs.values()),
    }
    assert result["previous"]["endpoint_area_flag"]["largest"] == 1
    assert power_pairs == {"triangles": 320, "retracings": 104}
    assert result["previous"]["power"]["largest"] == 2
    assert result["previous"]["power_and_sign"]["largest"] == 1
    assert (
        result["previous"]["power_and_five_probes"]
        == result["previous"]["power_and_winding"]
    )
    return {
        "modes": result,
        "power_doublets": dict(power_pairs),
        "winding_points_times_64": PROBES_64,
        "antipodal_gaps_and_multiplicity": [[*p, n] for p, n in sorted(pairs.items())],
    }


def switches(signs, r=2):
    """Four steps per switch. At the second move use the anchor or the last site."""
    if r < 2:
        raise ValueError("r must be at least two")
    d = (2 * r - 1) ** 2 + 2 * r
    e = (4 * r - 3) ** 2 + 2 * r - 2
    ids, parents = [1], []
    for s in signs:
        if s not in (-1, 1):
            raise ValueError("a switch is -1 or +1")
        a, t = ids[-1], len(parents)
        ids.extend((a + 1, a + d, a + e, a + e + 1))
        parents.extend((t, t + (s == 1), t, t + 3))
    return tuple(ids), tuple(parents), chart(ids, parents)


def punctures(k, r=2):
    return tuple((4 * r * j + r + 1, r) for j in range(k))


def schedule_example():
    result = []
    for s in (-1, 1):
        ids, parents, z = switches((s,))
        v = velocities(z)
        result.append(
            {
                "labels": ids,
                "parents_zero_based": parents,
                "path": z,
                "chronological_rings": tuple(map(radius, v)),
                "parent_rings": tuple(
                    dist(z[i], z[p]) for i, p in enumerate(parents, 1)
                ),
                "area2": area2(z),
                "power_lags": lags(v),
                "winding_at_left_and_right": [winding(z, p) for p in ((3, 2), (5, 2))],
            }
        )
    for name in (
        "labels",
        "chronological_rings",
        "parent_rings",
        "area2",
        "power_lags",
    ):
        assert result[0][name] == result[1][name]
    return result


def read_switches(c, r=2):
    """Recover the possible schedules from the exact lags by polynomial division.

    The real correlations give the antisymmetric part s - reverse(s) and
    the symmetric part up to simultaneous negation. Verify both components.
    """
    if not c or len(c) % 4:
        raise ValueError("need a positive multiple of four lags")
    k = len(c) // 4
    base = ((1, 0), (r - 1, r), (r - 1, -r), (1, 0))
    dif = [x - y for (x, _), (y, _) in zip(c, lags(base * k))]
    # Multiply by z^(4k-1), then divide by z(1-z).
    residual = dif[:0:-1] + dif
    q = list(accumulate(residual[1:]))
    antisymmetric = q[0::4]
    delta = [antisymmetric[0]] + [b - a for a, b in pairwise(antisymmetric[:k])]
    yy = [(r - 1) * a - b for a, b in zip(antisymmetric, q[1::4])]
    square = [4 * a for a in yy]
    for i, x in enumerate(delta):
        for j, y in enumerate(delta):
            square[i + j] += x * y
    sigma = [0] * k
    first = next((i for i, x in enumerate(square) if x), None)
    if first is not None:
        if first % 2 or square[first] != 4:
            raise ValueError("no binary symmetric part")
        j = first // 2
        sigma[j] = 2
        for t in range(j + 1, k):
            rest = sum(sigma[i] * sigma[t + j - i] for i in range(j + 1, t))
            sigma[t] = (square[t + j] - rest) // 4
    answers = {
        tuple((d + sign * s) // 2 for d, s in zip(delta, sigma)) for sign in (-1, 1)
    }
    for a in answers:
        if lags(velocities(switches(a, r)[2])) != tuple(c):
            raise ValueError("inconsistent lags")
    return answers


def cyclic_signs(w):
    return tuple(
        sum(x * y for x, y in zip(w, w[h:] + w[:h])) for h in range(1, len(w) // 2 + 1)
    )


def orbit(w):
    return {
        v[j:] + v[:j]
        for s in (-1, 1)
        for u in (w, w[::-1])
        for v in [tuple(s * x for x in u)]
        for j in range(len(v))
    }


def minimum_panel(groups, k):
    """For a fixed list of winding sensors hit every unresolved difference."""
    masks = {
        sum(1 << i for i, (x, y) in enumerate(zip(u, v)) if x != y)
        for group in groups
        for u, v in combinations(group, 2)
    }
    return min(
        bits.bit_count() for bits in range(1 << k) if all(bits & m for m in masks)
    )


def schedules():
    rows = []
    witness = None
    for k in range(1, 13):
        periodic, unfolded = defaultdict(list), defaultdict(list)
        by_power, by_word = {}, {}
        for w in product((-1, 1), repeat=k):
            pc = cyclic_signs(w)
            periodic[pc].append(w)
            if k > 8:
                continue
            _, _, z = switches(w)
            assert area2(z) == -4 * k
            assert tuple(1 + 2 * winding(z, p) for p in punctures(k)) == w
            c = lags(velocities(z))
            assert sum(y for x, y in c) == area2(z)
            answers = read_switches(c)
            assert answers == {w, tuple(-s for s in w[::-1])}
            unfolded[c].append(w)
            folded = cyclic(c)
            assert by_power.setdefault(folded, pc) == pc
            assert by_word.setdefault(pc, folded) == folded
        other = 0
        for g in periodic.values():
            r = orbit(g[0])
            if any(w not in r for w in g):
                other += 1
                if witness is None:
                    witness = (g[0], next(w for w in g if w not in r))
        row = {
            "blocks": k,
            "cyclic_classes": len(periodic),
            "cyclic_largest": max(map(len, periodic.values())),
            "cyclic_classes_with_multiple_orbits": other,
        }
        if k <= 8:
            fixed = 0 if k % 2 else 1 << (k // 2)
            assert len(unfolded) == ((1 << k) + fixed) // 2
            row["all_frequencies_classes"] = len(unfolded)
            row["cyclic_fixed_menu"] = minimum_panel(periodic.values(), k)
            row["all_frequencies_fixed_menu"] = minimum_panel(unfolded.values(), k)
            assert row["cyclic_fixed_menu"] == (k if k % 2 else k - 1)
            assert row["all_frequencies_fixed_menu"] == (1 if k % 2 else k // 2)
        rows.append(row)
    assert witness and len(witness[0]) == 12
    return {"by_length": rows, "first_extra_cyclic_collision": witness}


def balanced(n):
    """Every order of n steps each of east, north and southwest."""
    positions = tuple(range(3 * n))
    for east in combinations(positions, n):
        rest = [t for t in positions if t not in east]
        for north in combinations(rest, n):
            yield tuple(1 if i in east else 3 if i in north else 6 for i in positions)


def reflect(word):
    return tuple({1: 3, 3: 1, 6: 6}[d] for d in reversed(word))


def jet(steps, order):
    # Twice-centred times work for both even and odd lengths.
    return sum(
        (2 * t + 1 - len(steps)) ** order * (x - (-1) ** order * y)
        for t, (x, y) in enumerate(steps)
    )


def phase_bit(steps):
    for k in range(1, len(steps)):
        y = jet(steps, k)
        if y:
            return k, int(y > 0)
    return 0, 0


def quaternion(a, b):
    r, x, y, z = a
    t, u, v, w = b
    return (
        r * t - x * u - y * v - z * w,
        r * u + x * t + y * w - z * v,
        r * v - x * w + y * t + z * u,
        r * w + x * v - y * u + z * t,
    )


def transport(word):
    """Unitary products with common denominator 2^n on balanced words."""
    q = (1, 0, 0, 0)
    weights = {1: (0, 0, 0, 1), 3: (1, 0, 1, 0), 6: (1, 1, 0, 0)}
    for d in word:
        q = quaternion(q, weights[d])
    return q


def loops(n=3):
    powers, joint = defaultdict(list), defaultdict(list)
    by_edges, by_trace = Counter(), Counter()
    restored = set()
    for w in balanced(n):
        labels = tuple(accumulate(w, initial=1))
        z = chart(labels)
        v = velocities(z)
        assert z[-1] == O and all(radius(x) == 1 for x in v)
        edges = tuple(sorted(pairwise(z)))
        c = lags(v)
        assert area2(z) == sum(y for x, y in c)
        powers[c].append(w)
        joint[edges, c].append(w)
        by_edges[edges] += 1
        q = transport(w)
        assert sum(x * x for x in q) == 4**n
        by_trace[edges, c, q[0]] += 1
        restored.add((c, phase_bit(v)[1]))
    jet_orders = Counter()
    for group in powers.values():
        u = group[0]
        assert set(group) == {u, reflect(u)}
        if len(group) == 2:
            (j, x), (k, y) = [phase_bit(tuple(point(d + 1) for d in a)) for a in group]
            assert j == k and x != y
            jet_orders[j] += 1
    assert len(restored) == sum(map(len, powers.values()))

    rotations = []
    distinct = []
    for group in joint.values():
        if len(group) == 1:
            continue
        a, b = group
        x, y = transport(a)[0], transport(b)[0]
        if any(a[j:] + a[:j] == b for j in range(len(a))):
            assert x == y
            rotations.append([a, b])
        else:
            assert x == -y and x
            distinct.append([a, b])

    def letters(a):
        return "".join(map(str, a))

    result = {
        "repetitions": n,
        "walks": len(restored),
        "power_classes": len(powers),
        "directed_edge_classes": len(by_edges),
        "joint_classes": len(joint),
        "with_trace": len(by_trace),
        "first_separating_jet_counts_for_power_pairs": dict(jet_orders),
        "rotation_pairs": len(rotations),
        "nonrotation_pairs": [[letters(a), letters(b)] for a, b in distinct],
    }
    if distinct:
        a, b = distinct[0]
        result["first_distinct_pair"] = {
            "indices": [tuple(accumulate(w, initial=1)) for w in (a, b)],
            "products_numerators": [transport(w) for w in (a, b)],
            "denominator": 2**n,
            "power_lags": lags(tuple(point(d + 1) for d in a)),
        }
    return result


def run():
    return {
        "switch": schedule_example(),
        "schedule_census": schedules(),
        "ordered_triples": triples(),
        "balanced_walks": [loops(n) for n in (1, 2, 3)],
    }
