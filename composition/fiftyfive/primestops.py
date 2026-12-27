"""One fixed forward run, late service, and two adversarial interruptions."""

from collections import Counter
from itertools import combinations, pairwise
from math import comb

from ..fiftyfour._chronos import work
from ..fiftyfour.common import past
from ..liv_pilot import chronology as tape

WIDTHS = (16, 32, 64, 128)
STOP = 24576


def hold(P, h, k, num):
    """For each reset segment only its last num dates can enter the answer."""
    prev = k if k < h else 0
    picks = []
    for a, b in ((0, prev), (prev, h)):
        picks.extend((P[t] - P[a], t) for t in range(max(a, b - num), b))
    best = -1
    count = 0
    date = None
    for z in combinations(picks, num):
        score = sum(q[0] for q in z)
        if score > best:
            best = score
            count = 0
            date = [q[1] for q in z]
        if score == best:
            count += 1
    return best, count, date


def table(rows, h, num):
    scores = []
    local = [[] for _ in rows]
    horizons = (h,) if h else WIDTHS
    for k in range(h or 128):
        cost = pairs = 0
        for i, P in enumerate(rows):
            z = [hold(P, t, k, num) for t in horizons]
            v = max(x[0] for x in z)
            ties = sum(x[1] for x in z if x[0] == v)
            cost += v
            pairs += ties
            local[i].append((v, ties, k))
        scores.append((cost, pairs, k))
    best = [a for a in scores if a[0] == min(q[0] for q in scores)]
    oracle = [min(z) for z in local]
    return (
        scores,
        [
            sum(a[0] for a in oracle),
            sum(a[1] for a in oracle),
            dict(sorted(Counter(str(a[2]) for a in oracle).items())),
        ],
        len(best),
    )


def adapt(P, h, k):
    def worst(i):
        base = k if k <= i else 0
        opt = min(
            (max(P[t - 1] - P[base] if t - 1 > i else 0, P[h - 1] - P[t]), t)
            for t in range(i, h)
        )
        return P[i] - P[base] + opt[0]

    return max(worst(i) for i in range(h - 1))


def schedule(train, test):
    board = []
    for num in (1, 2):
        for h in (*WIDTHS, 0):
            before, best, unique = table(train, h, num)
            frozen = min(before)[2]
            mid = (h or 128) // 2
            after, oracle, _ = table(test, h, num)
            board.append(
                {
                    "losses": num,
                    "h": h,
                    "frozen": frozen,
                    "train": [before[0], before[mid], before[frozen], best[0], unique],
                    "test": [after[0], after[mid], after[frozen], oracle],
                }
            )
    return board


def cut_bill(cost, off, h, k):
    # Every request i<j asks for [i,j) and [j,h), with the registers erased at i,j.
    data = []
    for vec in cost.values():
        un = paid = service = 0
        for i in range(h):
            root = k if k <= i else 0
            un += (h - 1) * (vec[off + i] - vec[off])
            paid += (h - 1) * (vec[off + i] - vec[off + root])
            service += (h - 1 - i) * (vec[off + h] - vec[off + i])
        data.extend((un, paid, service))
    return data


def suffix_stats(W, A, cost, starts, h, k):
    vec = [0] * 9
    worst = []
    controlled = 0
    groups = [set() for _ in range(4)]
    steps = 0
    for off in starts:
        P = cost["tests"][off : off + h + 1]
        z = hold(P, h, k, 2)
        worst.append(z)
        controlled += adapt(P, h, k)
        for i, v in enumerate(cut_bill(cost, off, h, k)):
            vec[i] += v
        # A late service asks for the suffix from each possible restart.
        words = W[off : off + h]
        marks = A[off : off + h]
        for j in range(h):
            slots = tuple((u + 1, t) for u, t in enumerate(marks) if t and u >= j)
            groups[0].add(bool(slots))
            groups[1].add(tuple(t for _, t in slots))
            groups[2].add(tuple(u for u, _ in slots))
            groups[3].add(words[j:])
        steps += sum((h - i) * (h - 1 - i) for i in range(h))
    n = comb(h, 2) * len(starts)
    tape_steps = steps + (h - 1) * sum(range(h)) * len(starts)
    return {
        "h": h,
        "cut": k,
        "requests": n,
        "work": vec,
        "output_steps": steps,
        "tape_steps": tape_steps,
        "projected_reads": [32 * n, 52 * n],
        "rule_reads": 4 * steps,
        "answers": list(map(len, groups)),
        "sum_worst": [sum(z[i] for z in worst) for i in range(2)],
        "rewrite": controlled,
        "witness": worst[0],
    }


def locate(W, A, cost, starts, t, kind):
    # Each attempted window produces its entire suffix answer before testing.
    for count, off in enumerate(starts, 1):
        arrival = A[off + t : off + 128]
        if kind == "any":
            ok = any(arrival)
        elif kind == "exponent":
            ok = max(arrival) > 17
        elif kind == "time":
            ok = any(z and (j + 1) % 4 == 1 for j, z in enumerate(arrival, t))
        elif kind == "word":
            ok = W[off + t : off + t + 2] == (1, 2)
        if ok:
            break
    z = [sum(P[m + 128] - P[m] for m in starts[:count]) for P in cost.values()]
    projected = count * (26 if kind == "exponent" else 16) if kind != "word" else None
    literal = 4 * count * ((128 - t) if kind == "word" else 128)
    return [t, kind, count, off if ok else None, z, literal, projected]


def arrivals(R, W, A, cost, starts):
    ready = []
    for off in starts:
        slots = [(j + 1, z) for j, z in enumerate(A[off : off + 128]) if z]
        assert len(slots) <= 2
        for j in range(128):
            state = R[off + j + 1]
            assert (state[0] if not sum(state[1:]) else 0) == A[off + j]
            assert W[off + j] in range(1, 15)
        pair = slots + [(0, 0)] * (2 - len(slots))
        code = sum(((i << 5) + x) << (13 * j) for j, (i, x) in enumerate(pair))
        assert code < 2**26
        for j in range(128):
            projected = [
                ((code >> (13 * u + 5)) & 255, (code >> (13 * u)) & 31) for u in (0, 1)
            ]
            assert [x for x in projected if x[0] > j] == [x for x in slots if x[0] > j]
        ready.append(code)
    n = len(starts)
    return {
        "setup": [P[starts[-1] + 128] - P[starts[0]] for P in cost.values()],
        "record_bits": [26 * n, 16 * n, 26 * n, 512 * n],
        "nonempty": [[o, v] for o, v in zip(starts, ready, strict=True) if v],
        "filter": [
            locate(W, A, cost, starts, t, k)
            for k in ("any", "exponent", "time", "word")
            for t in (32, 64, 96)
        ],
    }


def controls(R, W, A, cost):
    prior = past(54, "capping")
    out = []
    assert tape.enabled(R[2]) == (5, 11, 14)
    for off, z in zip((0, 4096), prior, strict=True):
        assert [p[off + 4096] - p[off] for p in cost.values()] == z["clock"]
        assert [[i + 1, x] for i, x in enumerate(A[off : off + 4096]) if x] == z[
            "events"
        ]
        ix = range(off, off + 3969)
        strings = sorted((W[i : i + 128], i) for i in ix)
        # Longest adjacent common prefix in lexicographic order.
        split = max(
            next(t for t, (a, b) in enumerate(zip(x, y), 1) if a != b)
            for (x, _), (y, _) in pairwise(strings)
        )
        assert split == z["objectives"]["rule"]["last"][0]
        width = next(
            k for k in range(19) if len({tape.clip(R[i], k) for i in ix}) == 3969
        )
        rows = Counter(
            tuple(W[i + j] == b for j, b in ((0, 1), (2, 1), (4, 12))) for i in ix
        )
        assert not rows[True, True, True]
        pairs = [rows[tuple(i != t for i in range(3))] for t in range(3)]
        assert all(pairs)
        out.append([off, split, width, pairs])
    return out


def run(times, inputs):
    numbers, R, W, A = tape.replay(STOP)
    assert numbers[2] == 825 and W[2] == 5
    cost = work(R, W)
    starts = list(range(0, STOP, 128))
    groups = [starts[:64], starts[64:]]
    P = cost["tests"]
    plan = schedule(*[[P[i : i + 129] for i in z] for z in groups])
    workrows = []
    for r in plan:
        if r["losses"] != 2 or not r["h"]:
            continue
        row = suffix_stats(W, A, cost, groups[1], r["h"], r["frozen"])
        assert list(r["test"][2][:2]) == row["sum_worst"]
        workrows.append(row)
    caps = [max(x) for x in zip(*R)]
    assert sum(x.bit_length() for x in caps) == 26
    return {
        "controls": controls(R, W, A, cost),
        "caps": caps,
        "outputs": [[j + 1, z] for j, z in enumerate(A) if z],
        "schedules": plan,
        "replay": workrows,
        "headers": [arrivals(R, W, A, cost, z) for z in groups],
    }
