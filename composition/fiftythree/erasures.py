"""Price complete answers at public, fixed and transmitted closure addresses."""

from collections import Counter, defaultdict
from itertools import combinations, zip_longest

from ..fiftytwo.jones import bits, minimize, search

EDITS = (0, 1, 2, 4, 6, 7)


def prepare(groups):
    boxes = {}
    ids = {}
    sigs = {}
    for i, G in enumerate(groups):
        # Normalize the set order for transportable histories.
        for j, r in enumerate(sorted(G)):
            w = r[1:11]
            rows = [r[t : t + 11] for t in range(11, len(r), 11)]
            sigs[i, j] = tuple(
                ids.setdefault((b, tuple(sorted(abs(q[m]) for q in rows))), len(ids))
                for m, b in enumerate(w)
            )
            boxes[i, j] = [
                (2 * q[10] + sum(x * y for x, y in zip(w, q)), tuple(map(abs, q[:10])))
                for q in rows
            ]
    return boxes, sigs


def groups_of(boxes, sigs, k):
    pool = defaultdict(list)
    for name, w in sigs.items():
        for h in combinations(range(10), 10 - k):
            pool[tuple(sorted(w[j] for j in h))].append((name, h))
    return {p: G for p, G in pool.items() if len({t for t, _ in G}) > 1}


def projected(boxes, G):
    entries = [
        tuple(sorted((b, tuple(sorted(v[j] for j in h))) for b, v in boxes[k]))
        for k, h in G
    ]
    differences = {}
    for i, j in combinations(range(len(G)), 2):
        if G[i][0] == G[j][0]:
            continue
        m = sum(
            1 << l
            for l, (a, b) in enumerate(zip_longest(entries[i], entries[j]))
            if a != b
        )
        assert m
        differences[i, j] = m
    return entries, differences


def analyse(boxes, sigs, k):
    pool = groups_of(boxes, sigs, k)
    total = max(map(len, boxes.values()))
    actual = Counter()
    common = Counter()
    labels = Counter()
    masks = Counter()
    examples = []
    for G in pool.values():
        E, O = projected(boxes, G)
        H = (1 << total) - 1
        for t in O.values():
            masks[t] += 1
            H &= t
        if not H:
            examples.append(G)
            continue
        common[H] += len(G)
        seen = {}
        for i in bits(H):
            v = tuple(e[i] if i < len(e) else None for e in E)
            b = (len(set(v)) - 1).bit_length()
            seen[b] = seen.get(b, 0) | 1 << i
        labels[len(G), len({k for k, h in G}), tuple(sorted(seen))] += 1
        actual[len(G), tuple(sorted(seen.items()))] += 1
    return pool, masks, common, actual, labels, examples


def compressed(boxes, G):
    entries, diff = projected(boxes, G)
    reps = {}
    for i, v in enumerate(zip_longest(*entries)):
        key = tuple(
            tuple(j for j, t in enumerate(v) if t == x) for x in dict.fromkeys(v)
        )
        reps.setdefault(key, []).append(i)
    assert len(reps) == 8 and len(G) == 8
    costs = []
    for parts, L in reps.items():
        tail = []
        for H in parts:
            if len(H) == 1:
                continue
            assert len(H) == 2
            D = diff[H]
            tail.append([H, D])
        # Every pair still unresolved needs at least one more bit and one more visit.
        a = (len(parts) - 1).bit_length()
        costs.append([a + 1, 8 * a + 2 * len(tail), 8 + 2 * len(tail), parts, L, tail])
    return sorted(costs), diff


def panel(boxes, sigs, k):
    pool, M, C, _T, D, ex = analyse(boxes, sigs, k)
    fixed = minimize(M)
    W = max(len(t) for t in boxes.values())
    A = (W - 1).bit_length()
    bmin = min(x for q in boxes.values() for x, _ in q)
    bmax = max(x for q in boxes.values() for x, _ in q)
    y = max(max(a) for q in boxes.values() for _, a in q)
    width = 1 + (bmax - bmin).bit_length() + (10 - k) * y.bit_length()
    # Only an ambiguous public survivor multiset requires a call.
    total = sum(map(len, pool.values()))
    ordinary = 0
    peak = 0
    for (n, m, costs), z in D.items():
        assert tuple(costs) == ((m - 1).bit_length(),)
        ordinary += costs[0] * n * z
        peak = max(peak, costs[0])
    rows = []
    if ex:
        assert len(ex) == 1
        H, O = compressed(boxes, ex[0])
        assert H[0][:3] == [3, 24, 16]
        assert min(t[2] for t in H) == 10
        choices = [min(H), min(H, key=lambda v: v[2])]
    else:
        H = []
        O = {}
        choices = [[]]
    for v in choices:
        req = list(C) + list(O.values())
        if v:
            first = sum(1 << j for j in v[4])
            req.append(first)
        installed = minimize(req)
        seats = installed["first"][0]
        if v:
            h = next(j for j in seats if j in v[4])
            follow = [[g, next(j for j in seats if B >> j & 1)] for g, B in v[5]]
            branch = [h, follow]
        else:
            branch = []
        use = Counter()
        for g, n in C.items():
            use[next(j for j in seats if g >> j & 1)] += n
        bill = ordinary + (v[1] if v else 0)
        probes = sum(use.values()) + (v[2] if v else 0)
        payload = max(peak, v[0] if v else 0)
        assert not v or len(seats) == 10
        b = (len(seats) - 1).bit_length()
        # Answer widths conditioned on the public history and prior answer.
        rows.append(
            {
                "menu": installed,
                "branch": branch,
                "usage": sorted(use.items()),
                "visits": probes,
                "worstReads": 1 + int(bool(ex)),
                "raw": width * probes,
                "answer": bill,
                "worstAnswer": payload,
                "install": len(seats) * A,
                "selection": b * probes,
                "public": bill,
                "transmitted": bill + len(seats) * A + b * probes,
            }
        )
    return {
        "erased": k,
        "addresses": W,
        "offset": [bmin, bmax],
        "maximum": y,
        "rawBits": width,
        "groups": len(pool),
        "histories": total,
        "unequal": sum(M.values()),
        "fixed": fixed,
        "universal": sorted([*r, n] for r, n in D.items()),
        "exceptional": ex,
        "classes": H,
        "policies": rows,
    }


def compare(groups):
    boxes, sigs = prepare(groups)
    return {"boxes": len(boxes), "records": [panel(boxes, sigs, k) for k in (6, 7)]}


def run(times, inputs):
    return search(times, 232, 1400000000, EDITS, True, compare)
