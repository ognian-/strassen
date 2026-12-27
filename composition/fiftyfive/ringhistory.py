"""Common-path prices for dyadic radii and exponentially discounted observations."""

from collections import defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, pairwise, product
from math import prod

from ..lv_pilot.radius import guard, path, radius, word


def classes(w, ordinary):
    by = defaultdict(list)
    e = s = B = 0
    prev = "down"
    for i in range(len(w) + 1):
        by[e % 2, s % 2].append((i, e, s, B))
        if i == len(w):
            break
        if w[e] and (not ordinary or i == 0 or prev != "up"):
            B = 3 * B + 2**e
            s += 1
            prev = "up"
            if ordinary:
                continue
        e += 1
        prev = "down"
    out = []
    for group in by.values():
        _j, t, a, b = group[0]
        rows = []
        for i, k, u, d in group:
            q = 2 ** ((k - t) // 2)
            p = 3 ** ((u - a) // 2)
            D = (d - p * p * b) // 2**t
            assert d == p * p * b + D * 2**t
            rows.append((i, p, q, D))
        out.append(tuple(rows))
    return out


def bound(parts, c):
    last = Q(0)
    for group in parts:
        j = group[0][0]
        scale = max(
            Q(abs(D + (p * p - q * q) * (c - 1)), p * p) for _, p, q, D in group
        )
        P = group[-1][1]
        if scale:
            last = max(last, (2**j) * (4 * P * P * scale * scale + c - 1))
    return int(last)


@cache
def cells(coeff, M):
    """Rounded-vector cells, retaining the representative as the first entry."""
    out = set()
    for r in range(M * coeff[-1][1]):
        left, right = Q(2 * r - 1, 2), Q(2 * r + 1, 2)
        cuts = {left, right}
        for p, q in coeff[1:]:
            first = int(p * left // q) - 1
            for z in range(first, int(p * right // q) + 1):
                u = Q(q * (2 * z + 1), 2 * p)
                if left < u < right:
                    cuts.add(u)
        for a, b in pairwise(sorted(cuts)):
            out.add(tuple(int(((a + b) * p + q) // (2 * q)) % M for p, q in coeff))
    return tuple(sorted(out))


def admissible(parts, M):
    idx = [j for part in parts for j, *_ in part]
    order = [idx.index(i) for i in range(len(idx))]
    choices = [cells(tuple((p, q) for _, p, q, _ in part), M) for part in parts]
    return {
        tuple(row[i] for i in order) for z in product(*choices) for row in [sum(z, ())]
    }


def observations(n, L, ordinary, c, M):
    trail = list(path(n, L, ordinary))
    if min(trail) < c:
        return None
    return tuple(radius(z, c) % M for z in trail)


def address(w):
    # Invert known letters at one extra bit to obtain the starting residue.
    m = 2 ** len(w)
    z = 0
    for b in reversed(w):
        z = ((2 * z - b) * pow(3, -b, m)) % m
    return z


def allrows(w, ordinary, c, M):
    parts = classes(w, ordinary)
    body = admissible(parts, M)
    stop = bound(parts, c)
    exceptional = {}
    n0 = address(w) or 2 ** len(w)
    for n in range(n0, stop + 1, 2 ** len(w)):
        row = observations(n, len(w), ordinary, c, M)
        if row and row not in body:
            exceptional.setdefault(row, n)
    return parts, body, stop, exceptional


def code(rows, reps):
    grouped = defaultdict(list)
    for r in sorted(rows):
        grouped[tuple(r[i] for i in reps)].append(r)
    return grouped


def bad(fibres, reps, arity):
    for key, rows in fibres.items():
        L = len(rows[0])
        free = [i for i in range(L) if i not in reps]
        if len(free) <= arity:
            continue
        sizes = prod(len(set(z)) for z in zip(*rows))
        if sizes == len(rows):
            continue
        pairs = list(combinations(free, arity))
        sets = [{tuple(row[t] for t in z) for row in rows} for z in pairs]
        for x in product(*(sorted(set(z)) for z in zip(*rows))):
            if x not in rows and all(
                tuple(x[t] for t in z) in seen
                for z, seen in zip(pairs, sets, strict=True)
            ):
                return [list(key), x, rows]


def census(maxL=6, M=4):
    out = []
    for ordinary, c in product((False, True), (1, 2)):
        record = []
        failed = {}
        for L in range(1, maxL + 1):
            count = total = extra = worst = limit = at = 0
            which = None
            for w in product((0, 1), repeat=L):
                if guard(w) > 70:
                    continue
                parts, body, stop, rare = allrows(w, ordinary, c, M)
                reps = tuple(part[0][0] for part in parts)
                entire = body | set(rare)
                full = code(entire, reps)
                size = max(map(len, full.values()))
                if size > worst:
                    worst, which = size, "".join(map(str, w))
                count += 1
                total += len(entire)
                extra += len(rare)
                limit = max(limit, stop)
                at += len(full)
                for a in (1, 2):
                    if str(a) in failed:
                        continue
                    wrong = bad(full, reps, a)
                    if wrong:
                        failed[str(a)] = ["".join(map(str, w)), reps, *wrong]
            record.append([L, count, total, at, extra, limit, worst, which])
        winners = {}
        for d in ("1", "2"):
            wz, reps, _key, _x, rows = failed[d]
            winners[d] = confirm(tuple(map(int, wz)), ordinary, c, M, reps, rows)
        parts, body, stop, rare = allrows(tuple(map(int, which)), ordinary, c, M)
        reps = tuple(part[0][0] for part in parts)
        full = code(body | set(rare), reps)
        top = next(z for z in full.values() if len(z) == worst)
        winners["peak"] = confirm(tuple(map(int, which)), ordinary, c, M, reps, top)
        out.append(
            {
                "ordinary": ordinary,
                "c": c,
                "census": record,
                "failed": failed,
                "starts": winners,
            }
        )
    return out


def confirm(w, ordinary, c, M, reps, rows):
    todo = set(rows)
    starts = {}
    n = address(w) or 2 ** len(w)
    step = 2 ** len(w)
    offsets = [
        b - a
        for a, b in zip(
            path(n, len(w), ordinary), path(n + step, len(w), ordinary), strict=True
        )
    ]
    while todo:
        states = tuple(path(n, len(w), ordinary))
        if min(states) < c:
            n += step
            continue
        radii = tuple(radius(z, c) for z in states)
        r = tuple(z % M for z in radii)
        if r in todo:
            assert word(n, len(w)) == w
            todo.remove(r)
            starts[r] = n
        hops = min(
            (c + (2 * i + 1) ** 2 - v + b - 1) // b
            for i, v, b in zip(radii, states, offsets, strict=True)
        )
        assert hops >= 1
        n += hops * step
    return [list(reps), [rows[0][i] for i in reps], [starts[z] for z in rows]]


def tilted(k):
    # Accumulate weights by shortcut words ending exactly at both clocks.
    r = []
    for cap in (70, 94):
        for ordinary in (False, True):
            # lengths and terminal weights for complete chronological words
            total = [0] * (k + 1)

            def walk(bits, n, w, total=total, ordinary=ordinary, cap=cap):
                total[n] += w * 4 ** (k - len(bits))
                for b in (0, 1):
                    h = n + 1 + int(ordinary and b)
                    if h <= k and guard(bits + (b,)) <= cap:
                        walk(bits + (b,), h, w * 9**b)

            walk((), 0, 1)
            r.append([cap, ordinary, [str(Q(v, 4**k)) for v in total]])
    return r


def run(times, inputs):
    return {"modulus": 4, "groups": census(), "complete": tilted(16)}
