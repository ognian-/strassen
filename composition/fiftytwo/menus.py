"""Parametric prices with common commitments, receiver noise and target quotients."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations, pairwise, product

from .common import old, past


def arm():
    curves = []
    for req in (2, 3):
        targets = (2, 3, req)
        for wait in [(0, 1), (1, 2), (0, 2), (0, 1, 2)]:
            for timing in ("both", "arms", "after"):
                offers = []
                for q in product((2, 3, 4), repeat=3):
                    for j in [-1, 0, 1, 2]:
                        if len(set(zip(q, [i == j for i in range(3)]))) < 3:
                            continue
                        offers.append(
                            (
                                q,
                                j,
                                sum(set(q) - {4}) + int(j >= 0),
                                sum(i != k for i, k in zip(q, targets)),
                            )
                        )
                plans = set()
                for schedule in product(
                    *[[r for r in offers if r[1] in (-1, i)] for i in wait]
                ):
                    if timing == "both" and len(set(schedule)) != 1:
                        continue
                    if timing == "arms" and len({r[0] for r in schedule}) != 1:
                        continue
                    labels = set().union(*(set(row[0]) for row in schedule))
                    # Public installation cost, plus worst service bill.
                    fees = tuple(sorted({(int(j >= 0), d) for q, j, _, d in schedule}))
                    plans.add((sum(labels - {4}), int(4 in labels), fees))
                # Breakpoints of upper envelopes and of competing schedules.
                lines = {(w + c, h) for w, _, fees in plans for c, h in fees}
                cuts = sorted(
                    {F(0)}
                    | {
                        F(x - u, v - y)
                        for (x, y), (u, v) in combinations(sorted(lines), 2)
                        if v != y and F(x - u, v - y) > 0
                    }
                )
                pieces = []
                for i, l in enumerate(cuts):
                    at = (l + cuts[i + 1]) / 2 if i + 1 < len(cuts) else l + 1
                    rates = []
                    for buy in (0, 1):
                        z = []
                        for w, k, f in plans:
                            if buy != k:
                                continue
                            c, h = max(f, key=lambda r, at=at: r[0] + r[1] * at)
                            z.append((w + c + h * at, w + c, h))
                        rates.append(min(z)[1:] if z else None)
                    if not pieces or pieces[-1][1] != rates:
                        pieces.append([str(l), rates])
                curves.append([req, wait, timing, pieces])
    return curves


def quotient():
    # The first and third old addresses have the same fixed colour.
    edges = [(i, j) for j in range(2, 5) for i in range(j)]
    count = Counter()
    minimal = Counter()
    examples = {}

    def classify(v):
        ids = list(range(5))
        for (i, j), e in zip(edges, v):
            if e == 1:
                ids = [ids[i] if z == ids[j] else z for z in ids]
        E = {(ids[0], ids[1])} | {
            (ids[i], ids[j]) for (i, j), e in zip(edges, v) if e == -1
        }
        if any(i == j for i, j in E):
            return 0
        return next(
            k
            for k in range(2, 6)
            if any(all(p[i] != p[j] for i, j in E) for p in product(range(k), repeat=5))
        )

    answers = {}
    for v in sorted(product((0, -1, 1), repeat=9), key=lambda t: sum(map(abs, t))):
        n = sum(map(abs, v))
        k = classify(v)
        answers[v] = k
        count[n, k] += 1
        if k not in (0, 4, 5):
            continue
        if all(
            (t := answers[v[:i] + (0,) + v[i + 1 :]]) and (k == 0 or t < k)
            for i in range(9)
            if v[i]
        ):
            minimal[n, k] += 1
            examples.setdefault(k, v)
    return {
        "edges": edges,
        "census": sorted(count.items()),
        "minimal": sorted(minimal.items()),
        "examples": examples,
    }


def noisy():
    code = old("menus")["paths"]
    assert code["losses"] == [[0, 1, 1], [1, 0, 1]]
    h = code["binary"][0][0]
    # One unknown error, or one known inversion, on the repeated public bit.
    log = []
    for n in (1, 2, 3):
        for mode in ("invert", "erase", "either"):
            reach = {}
            for j, b in enumerate(h):
                clean = (b,) * n
                words = set() if mode == "invert" else {clean}
                for i in range(n):
                    for z in (
                        [1 - b]
                        if mode == "invert"
                        else [2]
                        if mode == "erase"
                        else [1 - b, 2]
                    ):
                        words.add(clean[:i] + (z,) + clean[i + 1 :])
                for w in words:
                    reach.setdefault(w, set()).add(j)
            amb = [w for w, R in reach.items() if len({h[j] for j in R}) == 2]
            log.append([n, mode, len(reach), amb, "1/2" if amb else "0"])
    return log


def traffic():
    log = Counter()
    examples = {}
    for group in past(49, "menus")["motion"]:
        for left, right in pairwise(group):
            for ban in range(14):
                candidates = []
                for row in [left, right]:
                    a, b = next(v for v in row[4] if len(v) == 2)
                    core = set(row[5])
                    routes = [(-1, ())]
                    if a ^ b == 1 << ban:
                        candidates = []
                        break
                    for i in range(14):
                        if i == ban or a ^ b == 1 << i:
                            continue
                        c, d = a ^ (1 << i), b ^ (1 << i)
                        if {c, d}.isdisjoint(core):
                            routes.append((i, (c, d)))
                    candidates.append(routes)
                if not candidates:
                    log["disconnected"] += 1
                    continue
                # One wait ticket, unit relay channels and unit temporary positions
                # held over both exchanges. Physical squares already avoid local cores.
                possible = Counter()
                for (i, F0), (j, F1) in product(*candidates):
                    if i == j or set(F0) & set(F1):
                        continue
                    possible[int(i == -1) + int(j == -1)] += 1
                sig = tuple(sorted(possible))
                log[str(sig)] += 1
                examples.setdefault(str(sig), [left[:2], right[:2], ban, possible])
    return [dict(log), examples]


def run(times, inputs):
    return {
        "arms": arm(),
        "palette": quotient(),
        "noise": noisy(),
        "capacity": traffic(),
        "long": consecutive(),
    }


def consecutive():
    from functools import cache

    log = Counter()
    witnesses = {}
    for group in past(49, "menus")["motion"]:
        for ban in set(range(14)) - {4, 7}:
            options = []
            for row in group:
                a, b = next(v for v in row[4] if len(v) == 2)
                assert a ^ b in (16, 128) and b == 16319
                options.append(
                    [
                        i
                        for i in range(14)
                        if i != ban
                        and a ^ b != 1 << i
                        and {a ^ (1 << i), b ^ (1 << i)}.isdisjoint(row[5])
                    ]
                )
            for i in range(len(group) - 12):

                @cache
                def assign(j, used, ticket, *, i=i, options=options):
                    if j == 13:
                        return ()
                    for k in options[i + j] + ([-1] if ticket else []):
                        take = 0 if k == -1 else (16 + 128 if k in (4, 7) else 1 << k)
                        if used & take:
                            continue
                        path = assign(j + 1, used | take, ticket and k != -1)
                        if path is not None:
                            return (k,) + path

                path = assign(0, 0, True)
                assert path and path.count(-1) == 1
                positions = set()
                for r, k in enumerate(path):
                    if k < 0:
                        continue
                    a, b = next(v for v in group[i + r][4] if len(v) == 2)
                    positions.update((a ^ (1 << k), b ^ (1 << k)))
                assert len(positions) == 24
                log[ban] += 1
                witnesses.setdefault(ban, path)
    return sorted(log.items()), sorted(witnesses.items())
