"""Stationary joint counters, Boolean windows and actual duplicate bills."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftyseven.rightsets import read


def stock():
    cat = read("beforerate")["questions"]["joint"]["catalogue"]
    tab = [b for a, b in cat]
    physical = [a[2] for a, b in cat]
    prior = (78, 15, 61, 4, 32, 7, 127, 132)
    assert len({physical[i] for i in prior}) == 8
    root = tab[78]
    assert root.bit_count() == 8
    halves = (root, 65535 ^ root)

    def rate(c, s, r, lie):
        return c.bit_count() * (1 + r * int(lie)) + s.bit_count()

    def play(bank, q, lie, ban):
        @cache
        def ask(c, s, r, allowed):
            if (c | s).bit_count() <= 1:
                return (c | s).bit_length() - 1
            if r == 0 or rate(c, s, r, lie) > 1 << r:
                return
            queue = []
            for j in allowed:
                p = tab[j]
                kids = []
                for b in (p, 65535 ^ p):
                    kids.append((c & b, (s & b) | (c & ~b if lie else 0)))
                if not lie and c:
                    kids.append((0, c))
                w = max(rate(a, b, r - 1, lie) for a, b in kids)
                if w <= 1 << (r - 1):
                    queue.append((w, j, kids))
            for w, j, kids in sorted(queue):
                a = (
                    tuple(i for i in allowed if physical[i] != physical[j])
                    if ban
                    else allowed
                )
                tree = []
                for x, y in kids:
                    t = ask(x, y, r - 1, a)
                    if t is None:
                        break
                    tree.append(t)
                else:
                    return [j, *tree]

        return [ask(c, 0, q - 1, bank) for c in halves]

    rows = []
    for lie in (False, True):
        q = 7 if lie else 5
        for ban in (True, False):
            if ban and lie:
                continue
            for k in range(q, 11):
                plan = play(prior[1:], k, lie, ban)
                if None not in plan:
                    rows.append(["eight", lie, ban, k, plan])
                    break
            else:
                rows.append(["eight", lie, ban, None, None])
        rest = tuple(i for i in range(len(tab)) if physical[i] != physical[78])
        t = play(rest, q, lie, True)
        rows.append(["full", lie, True, q, t])

    controls = []
    for c in halves:
        pairs = []
        for i, j in combinations([i for i in range(16) if c >> i & 1], 2):
            cols = [k for k in prior[1:] if (tab[k] >> i ^ tab[k] >> j) & 1]
            pairs.append((len(cols), i, j, cols))
        controls.append(min(pairs))
    return {"plans": rows, "closest": controls}


def latch():
    def paths(w):
        out = set()
        for lost in range(-1, 2 * w):
            x = [0, 0, 0]
            for i in range(w):
                if x[0] == 2 or x[2]:
                    break
                j = 1 + int(bool(x[0] or x[1]))
                if lost != 2 * i:
                    x[0] += 1
                if lost != 2 * i + 1:
                    x[j] = 1
            out.add(tuple(x))
        return out

    valid = paths(0) | paths(1)
    assert not valid & paths(2)
    assert all(not x[2] and x[0] < 2 for x in valid)
    assert all(x[2] or x[0] == 2 for x in paths(2))
    return [sorted(paths(i)) for i in range(3)]


def steer():
    from ..fiftysix.swapsafe import BLOCKS, buy, rates, serve

    out = []
    for name, _, events, orders, ids in read("swapstreams"):
        data = [(len(w), bytes.fromhex(v)) for w, v in events]
        groups = Counter(ids)
        rows = []
        for opening, changing in product(range(4, 10), (0, 1)):
            total = Counter()
            for i, order in enumerate(orders):
                A = opening
                pair = None
                counts = Counter()
                for k, idx in enumerate(order):
                    w, V = data[idx]
                    p, q = rates(k, changing)
                    assert A >= 4 if pair else True
                    ask = bool(pair) and A >= 4 + q
                    writes = 2 * min(w, 2) if pair else 0
                    saved, scan = serve(V, pair if ask and w < 2 else None)
                    counts["expiry"] += int(bool(pair) and not ask)
                    counts["expired_usable"] += int(bool(pair) and not ask and w < 2)
                    counts["success"] += int(bool(saved))
                    A += saved - writes - q * ask
                    pair = buy(V, scan, "ack") if A >= p + 4 else None
                    if pair:
                        counts["renew"] += 1
                        A -= p
                    assert A >= 0 and (saved or scan == BLOCKS)
                counts["excess"] = opening - A
                for c in counts:
                    total[c] += counts[c] * groups[i]
            rows.append([opening, changing, dict(total)])
        out.append([name, rows])
    return {"states": latch(), "replays": out}


def cuts():
    from ..fiftysix.causalbill import bill

    codes = [0, 1, 2, 2, 3, 3, 4, 5, 5, 5, 6, 0, 7]
    top = read("rightsets", 57)["service"]["execution"]["measured"]
    families = []
    for pos in (5, 8):
        v = codes.copy()
        v[5], v[pos] = v[pos], v[5]
        work = bill(3, v, 0, 2)
        stats = [
            [max(x[j] for x in work if x[0] == date) for j in (2, 4, 5)]
            for date in (11, 18, 15)
        ]
        per = []
        for d in (11, 18):
            r = v[d - 6]
            per.append(
                [r, [j + 6 for j, k in enumerate(v) if (k ^ r).bit_count() <= 1]]
            )
        families.append([v, stats, per, max(work, key=lambda x: x[4])])
    return {
        "sets": families,
        "measured_extrema": [
            min(top, key=lambda x: x[-1]),
            max(top, key=lambda x: x[-1]),
        ],
    }
