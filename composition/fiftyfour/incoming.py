"""Positive predecessors with marked shortcut endpoints and ordinary first hits."""

from collections import Counter, defaultdict
from itertools import accumulate, product

from ..collatz_decision import offset
from ..fiftythree.clockpaths import paths
from .common import old


def incoming(root, n):
    layer = [root]
    nodes = Counter(layer)
    sizes = [1]
    for _ in range(n):
        layer = [
            x
            for y in layer
            for x in ([2 * y, (2 * y - 1) // 3] if y % 3 == 2 else [2 * y])
        ]
        assert min(layer) > 0 and len(set(layer)) == len(layer)
        nodes.update(layer)
        sizes.append(len(layer))
    return sorted(layer), nodes, sizes


def independent(root, n):
    for w in product(range(2), repeat=n):
        a, b = divmod((root << n) - offset(w), 3 ** sum(w))
        if a > 0 and b == 0:
            yield a


def boundary(x, n):
    chain, index = paths(x, n)
    # O=odd, H=scheduled halving, E=even shortcut
    marks = set(index)
    labels = "".join(
        "O" if a % 2 else ("E" if j in marks else "H") for j, a in enumerate(chain[:-1])
    )
    costs = list(accumulate((a.bit_length() for a in chain[:-1]), initial=0))
    return chain, index, labels, costs


def events(records, target=None):
    freq = Counter()
    first = {}
    dates = []
    for A, I, _, _ in records:
        x = A[0]
        events = [
            ("1", lambda a: a == 1),
            ("4", lambda a: a == 4),
            ("5", lambda a: a == 5),
            ("over", lambda a: a > 4096),
            ("higher", lambda a, x=x: a > x),
            ("lower", lambda a, x=x: a < x),
        ]
        if target:
            events.append(("root", lambda a: a == target))
        stamps = []
        for name, f in events:
            hit = next((i for i, y in enumerate(A) if f(y)), None)
            ends = next((i for i in I if f(A[i])), None)
            row = (
                "none"
                if hit is None
                else ("same" if hit == ends else ("lost" if ends is None else "late"))
            )
            stamps.append(-1 if hit is None else hit)
            freq[name, row] += 1
            if row in ("lost", "late"):
                first.setdefault(name + row, (x, hit, ends))
        dates.append(stamps)
    return [[x, y, n] for (x, y), n in sorted(freq.items())], first, dates


def bits(keys):
    return (len(keys) - 1).bit_length()


def cost(records, k, ordinary):
    left = set()
    right = set()
    states = set()
    words = set()
    clocks = Counter()
    ticks = slope = 0
    prefix = 0
    raw = 0
    exact = {}
    aliases = Counter()
    for chain, index, labels, fees in records:
        i = k if ordinary else index[k]
        phase = i not in index
        v = chain[i]
        key = (v, phase) if ordinary else v
        raw = max(raw, v.bit_length())
        states.add(key)
        head, tail = labels[:i], labels[i:]
        left.add(head)
        right.add(tail)
        words.add((head, tail))
        clocks[i] += 1
        ticks += i
        slope += fees[i]
        prefix += index[-1] if ordinary else len(index) - 1
        # Physical suffixes must agree for a given checkpoint with
        # a common number of steps to go on the specified clock.
        assert exact.setdefault(key, tail) == tail
        aliases[head, key] += 1
    assert len(aliases) == len(records)
    t = sum(z[1][-1] for z in records)
    f = sum(z[-1][-1] for z in records)
    h, r = bits(left), bits(right)
    size = raw + int(ordinary)
    return [
        k,
        len(left),
        len(right),
        max(h, r),
        len(states),
        size,
        h + r + size,
        h + r + bits(states),
        abs(2 * ticks - t),
        abs(2 * slope - f),
        len(left) * len(right) - len(words),
        min(clocks),
        max(clocks),
        abs(2 * k * len(records) - prefix),
    ]


def score(records, ordinary=False, full=False):
    if not records:
        return None
    h = (len(records[0][0]) if ordinary else len(records[0][1])) - 1
    assert h >= 2 and len({z[2] for z in records}) == len(records)
    table = [cost(records, k, ordinary) for k in range(1, h)]

    def best(i):
        low = min(r[i] for r in table)
        return low, [r[0] for r in table if r[i] == low]

    mid = best(13)[1]
    opt, keys = best(3)
    result = [
        len(records),
        opt,
        keys,
        min(table[k - 1][3] for k in mid) - opt,
        [best(j)[1] for j in (6, 7, 8, 9)],
        min(table[k - 1][6] for k in keys) - best(6)[0],
    ]
    return [result, table] if full else result


def compare(records):
    cohorts = defaultdict(list)
    for row in records:
        cohorts[len(row[2])].append(row)
    paired = []
    for ticks, rows in sorted(cohorts.items()):
        if len(rows) > 1:
            paired.append([ticks, score(rows), score(rows, True)])
    return paired


def calendar(record, c):
    # Marked checkpoints on one physical trajectory. Demand access to all
    # ordinary ticks. Replaying a tripling is allowed between checkpoints.
    a, index, _, fees = record
    maxcost = fees[-1]
    prev = {len(a): (0, 0, ())}
    for i in reversed(range(len(a))):
        if c and i not in index:
            continue
        aligned = [j for j in prev if fees[j - 1] - fees[i] <= maxcost // 4]
        if aligned:
            prev[i] = min(
                (
                    a[i].bit_length()
                    + v[0]
                    + (0 if c else 1)
                    + (len(a) - 1).bit_length(),
                    sum(fees[z] - fees[i] for z in range(i, j)) + v[1],
                    (i,) + v[2],
                )
                for j in aligned
                for v in [prev[j]]
            )
    return prev.get(0)


def incoming_row(root):
    starts, nodes, count = incoming(root, 12)
    assert starts == sorted(independent(root, 12))
    records = [boundary(x, 12) for x in starts]
    assert all(r[0][-1] == root for r in records)
    fresh = [r for r in records if root not in r[0][:-1]]
    onends = [r for r in records if all(r[0][i] != root for i in r[1][:-1])]
    assert all(r in onends for r in fresh)
    check = [(calendar(r, False), calendar(r, True)) for r in records]
    return {
        "root": root,
        "depth": count,
        "num_integers": len(nodes),
        "names": starts,
        "first": [len(fresh), len(onends)],
        "endpoint_only": [r[0][0] for r in onends if r not in fresh],
        "all": score(records, full=True),
        "first_cuts": score(fresh, full=True),
        "fixed_clock": compare(records),
        "events": events(records, root),
        "checkpoints": [[u, v] for u, v in check],
    }


def run(times, inputs):
    # Signals, prices and integer identities remain different outputs.
    data = [incoming_row(i) for i in range(1, 33)]
    forward = []
    for n in (8, 12):
        v = [boundary(x, n) for x in range(1, 2**n + 1)]
        forward.append([n, score(v, full=True), compare(v), events(v)])
    count = Counter()
    for n in range(1, 15):
        f, _, _ = events([boundary(x, n) for x in range(1, 4097)])
        for k, r, w in f:
            count[k, r] += w
    older = old("clockpaths")["ordinary"][0]
    for x, t in (("4", "first4"), ("over", "overLimit"), ("higher", "aboveStart")):
        assert count[x, "lost"] == older.get(t + "miss", 0)
        assert count[x, "late"] == older.get(t + "late", 0)
    return {
        "roots": data,
        "forward": forward,
        "full": [[x, y, n] for (x, y), n in sorted(count.items())],
    }
