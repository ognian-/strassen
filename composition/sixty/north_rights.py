"""One future seam grid, a change in tolerance and the date of the witness."""

from itertools import product

from ..fiftynine.ringshift import itinerary, realize


def step(h, parts, D, b):
    # The current open intervals are in units 1/D. Retain all components.
    out = []
    for d in range(-4 + (2 * b - 3 * h) % 4, 5, 4):
        for l, r in parts:
            a = max(-2 * D, 3 * l + 2 * D * d)
            c = min(2 * D, 3 * r + 2 * D * d)
            if a < c:
                out.append((a, c))
    return tuple(sorted(out))


def states(n):
    old = {(h, ((-1, 1),)): (h,) for h in range(4)}
    for t in range(n):
        yield old
        nxt = {}
        for (h, A), w in old.items():
            for j in range(4):
                V = step(h, A, 1 << t, j)
                if V:
                    nxt.setdefault((j, V), (*w, j))
        old = nxt


def windows(h, A, D, b, B):
    lo, hi = -B // 4, B // 4
    intervals = []
    for d in range(-4 + (2 * b - 3 * h) % 4, 5, 4):
        for l, r in A:
            first = max(lo, ((3 * l + 2 * D * (d - 1)) * B) // (2 * D) + 1)
            last = min(hi, ((3 * r + 2 * D * (d + 1)) * B - 1) // (2 * D))
            if first <= last:
                assert first == lo or last == hi
                intervals.append((first, last))
    return intervals


def schedule(table, n, bits):
    B = 4 << bits
    lo, hi = -B // 4, B // 4
    cut = [set() for _ in range(4)]
    duties = {}
    for (h, parts), w in table.items():
        answers = []
        for i in (0, 1):
            t = windows(h, parts, 1 << (n - 1), i, B)
            p = max([s for r, s in t if r == lo] + [lo - 1])
            q = min([r for r, s in t if s == hi] + [hi + 1])
            if p + 1 >= q:
                a = (hi, lo)
                if p < hi and q > lo:
                    duties.setdefault((q - 1, p), [w, i])
            else:
                a = (p, q)
            # Absolute widening at K=1+j/B is the union of the two extremes.
            wide = max(0, min(-p, q))
            answers.append((a, wide))
        s0, s1 = answers
        cut[0].add((s0[0], s1[0]))
        cut[1].add((s0[1], s1[1]))
        cut[2].add((s0[0], (lo - 1, hi + 1) if h % 2 else s1[0]))
        cut[3].add((s0[1], hi + 1 if h % 2 else s1[1]))
    readings = []
    for (j, k), x in sorted(duties.items(), key=lambda z: z[0][1]):
        if not readings or readings[-1][1] < j:
            readings.append([j, k, *x])
    assert all(any(a <= d[1] <= b for d in readings) for a, b in duties)
    return {
        "bits": bits,
        "classes": list(map(len, cut)),
        "labels": 1 + len(readings),
        "first": readings[:2],
    }


def commitments(n, f):
    states = []
    first = []
    for w in product(range(4), repeat=n):
        if not itinerary(w, (), 4, 0):
            continue
        row = []
        for v in product(range(4), repeat=f):
            yes = [itinerary(w, v, 4, s) for s in (-1, 1)]
            common = itinerary(w, v, 3, 0)
            if common:
                assert all(yes)
            state = 2 if common else 1 if all(yes) else 0
            row.append(state)
            if state == 1 and not first:
                first = [
                    w,
                    v,
                    [
                        realize(w, v, 4, s, path)
                        for s, path in zip((-1, 1), yes, strict=True)
                    ],
                ]
        states.append([w, row])
    pairs = {}
    tie = []
    for w, row in states:
        # Keep each shift mask separately, then reverse to common feasibility.
        signature = tuple(
            tuple(bool(itinerary(w, v, 4, s)) for v in product(range(4), repeat=f))
            for s in (-1, 1)
        )
        joint = tuple(x == 2 for x in row)
        old = pairs.setdefault(signature, (w, joint))
        if old[1] != joint and not tie:
            a, b = (old[0], w)
            k = next(i for i, v in enumerate(joint) if v != old[1][i])
            v = next(v for i, v in enumerate(product(range(4), repeat=f)) if i == k)
            if joint[k]:
                a, b = b, a
            tie = [a, b, v, realize(a, v, 3, 0, itinerary(a, v, 3, 0))]
    return {
        "n": n,
        "f": f,
        "counts": [sum(row.count(i) for _, row in states) for i in range(3)],
        "first": first,
        "tie": tie,
    }


def run():
    data = []
    for n, T in enumerate(states(8), 1):
        block = [schedule(T, n, k) for k in (0, 1, 2, 4, 6)]
        data.append({"n": n, "states": len(T), "surfaces": block})
    return {
        "grid": data,
        "committed": [
            commitments(n, f) for n, f in [(1, 1), (2, 1), (4, 1), (2, 2), (4, 2)]
        ],
    }
