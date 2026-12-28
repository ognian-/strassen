"""One copy and an entire cell disappear, with spectral and phase controls."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from ..fiftyfive._motionmenus import faces
from ..fiftyfour._walkmenus import ids, mask, minimal, pack
from ..liv_pilot.punctures import cells, conjugacy, ray_reader, reduce_word, spatial

MODES = ("bare", "turn", "circular", "cycle", "first", "one", "series")


def info(r):
    a, b = r["period"][1]
    return (0, b, (a, b), r["period"], (r["word"][0], b), r["power"][1], r["power"])


def obligations(R, W, I, L, free):
    F = faces(3, R[L[0]]["edge"])
    positions = [next(ids(f)) for f in F]
    bad = [set() for q in MODES]
    targets = [R[i]["free"] if free else i for i in L]
    data = [info(R[i]) for i in L]
    for v in range(1 << len(F)):
        keep = {positions[j] for j in range(len(F)) if v >> j & 1}
        missing = sum(f for j, f in enumerate(F) if not v >> j & 1) & I
        observed = defaultdict(list)
        for t, i in enumerate(L):
            raw = (x for x in W[i] if abs(x) in keep)
            seen = conjugacy(raw) if free else reduce_word(raw)
            for u in observed[seen]:
                if targets[t] == targets[u]:
                    continue
                for m, (x, y) in enumerate(zip(data[t], data[u], strict=True)):
                    if x == y:
                        bad[m].add(missing)
            observed[seen].append(t)
    return [tuple(minimal(row)) for row in bad]


@cache
def survive(Q):
    # A two-element hit must be doubled on both sites. Three
    # distinct sites suffice with one copy each.
    if not Q:
        return (0, 0, 0)
    if any(v.bit_count() < 2 for v in Q):
        return (-1, -1, -1)
    panel = {0}
    for x in Q:
        choices = []
        for u in panel:
            k = 2 - (x & u).bit_count()
            if k <= 0:
                choices.append(u)
            else:
                choices.extend(u | mask(a) for a in combinations(ids(x & ~u), k))
        panel = set(minimal(choices))
    size = min(u.bit_count() for u in panel)
    # Once a two-hit cover is chosen, a singleton expansion is useful
    # only if it resolves one of the still tight constraints.
    best = (2 * size, 0)
    tried = set()

    def descend(u):
        nonlocal best
        if u in tried or u.bit_count() >= best[0]:
            return
        tried.add(u)
        forced = extra = 0
        for x in Q:
            if (u & x).bit_count() == 2:
                forced |= u & x
                extra |= x & ~u
        best = min(best, (u.bit_count() + forced.bit_count(), u))
        for i in ids(extra):
            descend(u | (1 << (i - 1)))

    for u in panel:
        descend(u)
    return size, best[0], best[1]


def cheap(W):
    for k in range(5):
        S = [
            mask(row)
            for row in combinations(
                ids(sum(1 << j for j in range(27) if any(w >> j & 1 for w in W))), k
            )
            if all(mask(row) & w for w in W)
        ]
        if S:
            return sorted(S)
    raise AssertionError


def run(times, inputs):
    R, I, _, _ = pack(3)
    available = mask(I)
    read = ray_reader(3, [p for p, *_ in cells(3)])
    W = [read(spatial(q["word"])) for q in R]
    C = defaultdict(list)
    for i, r in enumerate(R):
        C[r["edge"]].append(i)
    out = {}
    for free in (False, True):
        counts = [Counter() for q in MODES]
        first = {}
        origin = []
        fix = [set(), set(), set(), set()]
        for L in C.values():
            if len(L) == 1:
                Q = [()] * len(MODES)
            else:
                Q = obligations(R, W, available, L, free)
            for m, row in enumerate(Q):
                a, b, _ = survive(row)
                counts[m][a, b] += 1
                if b < 0:
                    first.setdefault(
                        m, [L, list(ids(next(x for x in row if x.bit_count() < 2)))]
                    )
            if Q[-1]:
                losses = list(ids(sum(x for x in Q[-1] if x.bit_count() == 1)))
                for a, b in combinations(L, 2):
                    if R[a]["power"] != R[b]["power"] or (
                        free and R[a]["free"] == R[b]["free"]
                    ):
                        continue
                    delta = sum(
                        1 << j
                        for j, (x, y) in enumerate(
                            zip(R[a]["word"], R[b]["word"], strict=True)
                        )
                        if x != y
                    )
                    code = sum(
                        1 << (3 * j + k)
                        for j, (x, y) in enumerate(
                            zip(R[a]["word"], R[b]["word"], strict=True)
                        )
                        if x != y
                        for k, d in enumerate((1, 3, 6))
                        if d in (x, y)
                    )
                    fix[0].add(delta)
                    fix[2].add(code)
                    for e in losses:
                        words = [
                            tuple(v for v in W[i] if abs(v) in I and abs(v) != e)
                            for i in [a, b]
                        ]
                        convert = conjugacy if free else reduce_word
                        if convert(words[0]) == convert(words[1]):
                            fix[1].add(delta)
                            fix[3].add(code)
                            break
            if {mask([j]) for j in [1, 28, 37]} <= set(Q[0]) or {
                mask([j]) for j in [10, 19, 46]
            } <= set(Q[0]):
                origin.append([[i, R[i]["word"], R[i]["period"][1]] for i in L])
        out["free" if free else "based"] = [
            [
                [MODES[m], [[*p, n] for p, n in sorted(stats.items())], first.get(m)]
                for m, stats in enumerate(counts)
            ],
            origin,
            [
                [
                    sorted(W),
                    cheap(W),
                ]
                for W in fix
            ],
        ]
    survive.cache_clear()
    return out
