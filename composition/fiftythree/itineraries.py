"""Price partial parity coordinates, and both exact ends of each incoming word."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from ..collatz_fractal import jet, peak, step, walk, walsh, word
from ..fiftyone.histories import preimage
from ..fiftytwo.histories import difference, offset, reverse


def coords(k):
    N = 1 << k
    raw = list(range(N))
    code = [0] * N
    power = [1] * N
    b = [0] * N
    z = list(raw)
    for i in range(k):
        for x, v in enumerate(z):
            if v & 1:
                code[x] += 1 << i
            z[x] = step(v)
    assert sorted(code) == raw
    record = []
    # Distinct schedules (multiplicity matters) of the physical button presses.
    for h in range(k + 1):
        m = 1 << h
        sub = [(code[x] & (m - 1)) | (x & -m) for x in raw]
        assert sorted(sub) == raw
        a = [0] * N
        for x, t in enumerate(sub):
            a[t] = code[x]
            assert ((-b[x] * pow(power[x], -1, m)) % m) | (t & -m) == x
        if h < k:
            active, amp = walsh(a, k)
            assert active == N // 2
        else:
            assert a == raw
            active, amp = 1, N
        flips = succ = cost = edits = reg = consults = 0
        for x in raw:
            # One shortcut per retained bit, inverse using the offset recurrence.
            p = (sub[x] & (m - 1)).bit_count()
            cost += p
            reg = max(
                reg,
                power[x].bit_length(),
                b[x].bit_length(),
                (b[x] * (m - 1)).bit_length(),
            )
            succ += (sub[x] ^ sub[(x + 1) % N]).bit_count()
            for i in range(k):
                flips += (sub[x] ^ sub[x ^ (1 << i)]).bit_count()
                if i < h:
                    # No duplicate raw address. Decode, flip and regenerate that block.
                    edits += 2 * h
                    consults += 1
                else:
                    assert (sub[x] ^ sub[x ^ (1 << i)]) == 1 << i
            if h < k and (code[x] >> h) & 1:
                power[x] *= 3
                b[x] = 3 * b[x] + (1 << h)
        record.append([h, active, amp, N * h, cost, reg, succ, flips, edits, consults])
    return [k, record]


@cache
def table(i, s):
    T = {}
    m = 3**s
    for z, mask in reverse(i, s):
        T[z % m] = max(T.get(z % m, (-1, ())), (z, mask))
    return T


def local():
    # Extend the LII local catalogue through the largest possible lag at date i.
    # Multiple deadlines at the same local event are charged separately.
    stats = defaultdict(Counter)
    readings = defaultdict(dict)
    visits = Counter()
    meet = Counter()
    for x in range(1, 4097):
        X = walk(x, 14)
        w = word(X)
        levels = [
            0 if (q := peak(w[:n])) <= 70 else (1 if q <= 94 else 2) for n in range(15)
        ]
        for i, (v, J) in enumerate(X[:-1]):
            bits = w[:i]
            z = offset(bits)
            for lag in range(1, J + 1):
                c = 3**lag
                y, e = divmod(v, c)
                if y % 2 == 0 or not 1 <= e <= c // 3 - v % 2:
                    continue
                Y = walk(y, 14 - i)
                h = next(
                    (k for k, (b, d) in enumerate(Y) if X[i + k] == (b, J - lag + d)),
                    None,
                )
                if h is None:
                    continue
                answer = difference(i, J, lag, e, z, table)
                V = preimage(y, i, J - lag)[0]
                delta = None if V is None else x - V
                assert delta == (None if answer is None else answer[0])
                for n in range(i + h, 15):
                    a = levels[n]
                    yes = delta is not None and delta > 0
                    stats[a]["events"] += 1
                    stats[a]["positive"] += int(yes)
                    stats[a]["lag" + str(lag)] += 1
                    key = (i, J, lag, e)
                    visits[key] += 1
                    meet[(key, bits)] += 1
                    assert readings[key].setdefault(bits, delta) == delta
    return stats, readings, visits, meet


def price(k, groups, m, task):
    cases = Counter()
    need = Counter()
    witnesses = {}
    width = [0, 0]
    for key, pool in groups:
        rows = []
        for w, delta in pool.items():
            b = offset(w)
            d = jet(w, m)
            width[0] = max(width[0], b.bit_length())
            width[1] = max(width[1], d.bit_length())
            label = {
                "exists": delta is not None and delta > 0,
                "minimum": delta,
                "word": w,
            }[task]
            rows.append((w, b, d, label))
        for (u, b1, d1, a), (v, b2, d2, b) in combinations(rows, 2):
            if a == b:
                continue
            left = ((b1 - b2) & (b2 - b1)).bit_length() - 1
            right = ((d1 - d2) & (d2 - d1)).bit_length() - 1
            assert left == next(i for i in range(k) if u[i] != v[i])
            assert right == m * next(
                i for i in range(k) if u[k - i - 1] != v[k - i - 1]
            )
            cases[left, right] += 1
            need[left] = max(need[left], right + 1)
            witnesses.setdefault(
                (left, right), [key, "".join(map(str, u)), "".join(map(str, v)), a, b]
            )
    # Pareto choices in ordinary precision. For each width keep an obstruction
    # immediately below the lowest possible other precision.
    frontier = []
    for a in range(k + 1):
        r = max((q for p, q in need.items() if p >= a), default=0)
        if frontier and frontier[-1][1] == r:
            continue
        bad = next(
            (v for (p, q), v in witnesses.items() if p >= a and q + 1 == r), None
        )
        assert bool(bad) == bool(r)
        frontier.append([a, r, bad])
    return [k, sum(cases.values()), width, frontier]


def compressed(groups, meet, panel, m, task):
    # Fixed schedule for each length and task, fixed public metadata.
    prices = Counter()
    width = Counter()
    counted = 0
    for (k, J, lag, e), pool in groups:
        a, r = min(panel[k][-1], key=lambda t: (t[0] + t[1], t[1]))[:2]
        n = sum(meet[((k, J, lag, e), w)] for w in pool)
        tbl = {}
        for w, delta in pool.items():
            b = offset(w) % 2**a
            z = jet(w, m) % 2**r
            val = {
                "exists": delta is not None and delta > 0,
                "minimum": delta,
                "word": w,
            }[task]
            assert tbl.setdefault((b, z), val) == val
            counted += 1
        prices["queries"] += n
        prices["totalBits"] += n * (a + r)
        prices["B"] += n * a
        prices["J"] += n * r
        prices["offsetUpdates"] += n * J * int(a > 0)
        prices["jetUpdates"] += n * k * int(r > 0)
        prices["wordBits"] += n * k
        prices["wordBitsWeightKnown"] += n * (max(0, k - 1) if 0 < J < k else 0)
        prices["questionBits"] += n * (
            k.bit_length() + (m * max(0, k - 2) + 1).bit_length()
        )
        prices["rawGroupAddress"] += n * (
            (k).bit_length() * 2 + 4 + (3**lag - 1).bit_length()
        )
        width[k] += n
    return [counted, prices, width]


def run(times, inputs):
    result = [coords(k) for k in range(4, 15)]
    stats, data, _visits, meet = local()
    groups = defaultdict(list)
    for key, pool in sorted(data.items()):
        groups[key[0]].append((key, pool))
    traces = []
    for m in (1, 2, 4):
        for task in ("exists", "minimum", "word"):
            panel = {k: price(k, g, m, task) for k, g in groups.items()}
            total = compressed(sorted(data.items()), meet, panel, m, task)
            traces.append([m, task, list(panel.values()), total])
    return {
        "sharp": forcing(),
        "coords": result,
        "events": stats,
        "groups": len(data),
        "distinct": sum(map(len, data.values())),
        "reports": traces,
    }


def forcing():
    """Global prices when the receiver knows (i, J, lag, e) and a legal crossing."""
    from ..fiftytwo.guard import from_bits

    rows = []
    for s in range(1, 4):
        for lag in range(1, s + 1):
            allowed = range(1, 3 ** (lag - 1) + 1)
            for e in allowed:
                for k in range(s, 4):
                    for j in range(k + 1):
                        Z = [
                            (t, z)
                            for z, t in reverse(k, j)
                            if (z - (e << k)) % 3 ** min(lag, 2) == 0
                        ]
                        # Lag one has e=1. In higher lags uniqueness only needs
                        # the residue modulo nine, even with arbitrary prefix.
                        if lag > 1:
                            allZ = [z % 9 for z, _ in reverse(k, j)]
                            assert len(set(allZ)) == len(allZ)
                        elif Z:
                            assert len(Z) == 1
    for i in (*range(4, 31), 64, 128):
        record = []
        for p in range(i - 3):
            values = []
            for j in (p, p + 1):
                bits = tuple(int(k in (j, i - 2)) for k in range(i))
                u = from_bits("".join(map(str, bits)) + "0")
                X = walk(u, i + 1)
                x = X[i][0]
                y = (x - 1) // 3
                assert (
                    word(X) == bits + (0,)
                    and x == 3 * y + 1
                    and y % 2 == 1
                    and X[i + 1] == (step(y), 2)
                )
                z = offset(bits)
                assert z == 3 * (1 << j) + (1 << (i - 2))
                D = difference(i, 2, 1, 1, z, table)
                actual = preimage(y, i, 1)[0]
                if (i - j) % 2 == 0:
                    assert actual is None and D is None
                else:
                    assert D[0] > 0 and u - D[0] == actual
                values.append([str(u), str(y), D is not None])
            record.append([p, values])
        rows.append([i, record])
    return rows
