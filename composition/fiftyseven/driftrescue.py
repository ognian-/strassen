"""A reported whole cell, a single noisy projection of the lag and binary dated letters."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import combinations

from ..fiftyfour._walkmenus import ids
from ..liv_pilot.punctures import conjugacy, reduce_word
from .jointorders import data


def critical(a, b):
    # Squared tangent at first contact. The two lags belong to a common table.
    if a == b:
        return 0, 0
    x, y = a
    u, v = b
    s = x * x + y * y
    t = u * u + v * v
    p = x * u + y * v
    assert min(s, t) > 0 and p >= 0 and abs(y - v) in (0, 3)
    r, R = sorted([s, t])
    raw = Q((y - v) ** 2, (abs(x) + abs(u)) ** 2)
    aim = Q(R - r, r) if p >= r else Q((R - p) ** 2, (x * v - y * u) ** 2)
    assert raw <= aim
    return raw, aim


def minimize(items):
    U = []
    for a in sorted(set(items), key=lambda d: (d.bit_count(), d)):
        assert a > 0
        if not any((v & a) == v for v in U):
            U.append(a)
    return tuple(U)


def solve(items):
    return cheapest(minimize(items))


@cache
def cheapest(todo):
    if not todo:
        return (0, 1, 0)
    # First chosen bit of a specified unhit mask partitions all solutions.
    h = todo[0]
    ban = 0
    best = 100
    count = 0
    record = 0
    while h:
        x = h & -h
        h -= x
        rest = [a & ~ban for a in todo if not a & x]
        if 0 not in rest:
            k, b, z = solve(rest)
            if k + 1 < best:
                best, count, record = k + 1, b, z | x
            elif k + 1 == best:
                count += b
                record = min(record, z | x)
        ban |= x
    assert count > 0
    return best, count, record


def date_mask(w):
    return sum(1 << (3 * i + (1, 3, 6).index(v)) for i, v in enumerate(w))


def collect(R, inner, W):
    D = defaultdict(list)
    for i, r in enumerate(R):
        D[r["edge"]].append(i)
    records = []
    kinds = Counter()
    for L in D.values():
        if len(L) == 1:
            continue
        obs = sorted({R[i]["period"][1] for i in L})
        assert len(obs) <= 2
        if len(obs) == 2:
            kinds[tuple(obs)] += 1
        flags = critical(obs[0], obs[-1])
        words = [R[i]["word"] for i in L]
        reads = {}
        for i in L:
            for t in ids(inner):
                x = reduce_word(
                    v for v in W[i] if abs(v) != t and inner >> (abs(v) - 1) & 1
                )
                reads[i, t] = (x, conjugacy(x))
        contrasts = [[], []]
        for i, j in combinations(L, 2):
            dates = date_mask(R[i]["word"]) ^ date_mask(R[j]["word"])
            constant = R[i]["period"][1] == R[j]["period"][1]
            for f in (0, 1):
                if f and R[i]["free"] == R[j]["free"]:
                    continue
                lost = sum(
                    1 << (t - 1) for t in ids(inner) if reads[i, t][f] == reads[j, t][f]
                )
                contrasts[f].append((dates, constant, lost))
        records.append((words, flags, contrasts))
    return records, [(list(k), v, *critical(*k)) for k, v in sorted(kinds.items())]


def study(C, inner, f, axis, theta):
    without = []
    before = []
    status = defaultdict(list)
    totals = Counter()
    table_bills = Counter()
    public = Counter()
    for words, thresholds, pairs in C:
        Q0 = pairs[f]
        if not Q0:
            continue
        usable = thresholds[axis] > theta
        usable = usable and any(not fixed for z, fixed, lost in Q0)
        A = []
        B = []
        S = defaultdict(list)
        for z, fixed, lost in Q0:
            if usable and not fixed:
                continue
            A.append(z)
            if not lost:
                continue
            B.append(z)
            for h in ids(lost):
                S[h].append(z)
                status[h].append(z)
        without.extend(A)
        before.extend(B)
        totals[len(A) > 0, len(B) > 0] += 1
        full = solve(A)[0]
        allsites = solve(B)[0]
        late = max([0, *[solve(x)[0] for x in S.values()]])
        table_bills[full, allsites, late] += 1
        plain = solve(z for z, s, m in Q0)[0]
        withbit = min(plain, full + 1)
        public[plain, withbit] += len(words)
    remote = solve(without)
    fixed = solve(before)
    after = [(h, *solve(status[h])) for h in ids(inner)]
    assert max(a for h, a, b, c in after) <= fixed[0] <= remote[0]
    return {
        "tan2": theta,
        "pairs": [len(without), len(before)],
        "without": remote,
        "fixed": fixed,
        "reported": after,
        "needs": [[*q, n] for q, n in sorted(totals.items())],
        "count_specific": [[*q, n] for q, n in sorted(table_bills.items())],
        "count_traffic": [[*q, n] for q, n in sorted(public.items())],
        "before_masks": minimize(before),
        "without_masks": minimize(without),
    }


def run(times, inputs):
    R, I, W = data()
    C, kinds = collect(R, I, W)
    out = {"types": kinds}
    for axis, mode in enumerate(("imaginary", "best")):
        thresholds = sorted({Q(0)} | {w[2 + axis] for w in kinds})
        out[mode] = {
            label: [study(C, I, f, axis, t) for t in thresholds]
            for f, label in enumerate(("based", "free"))
        }
    return out
