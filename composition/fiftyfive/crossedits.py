"""Two independent labeled edits. Retain all common clades per response."""

from collections import Counter
from itertools import combinations
from struct import pack

from ..fiftyfour.spr import BANK, FOREST, branch, direct, nni, regraft, swaps
from ..fortyseven.common import past

OLD = (1 << 33) - 1
JOINT = (OLD ^ (1 << 29)) | (1 << 34)
PANELS = [
    (1 << 26) - 1,
    OLD,
    (OLD ^ (1 << 29)) | (1 << 33),
    JOINT,
    OLD | (1 << 35),
    JOINT | (1 << 35),
    (1 << 36) - 1,
]


def panel():
    cert = past(53, "jointtrees")["certificate"]
    book = BANK + [tuple(x) if isinstance(x, list) else x for x in cert["bank"]]
    return book + [
        (1 << 3, 1 << 7, 1 << 96),
        (1 << 3, 1 << 60, 1 << 7),
        (1 << 9) | (1 << 57),
    ]


def inventory(i, book, index):
    source = FOREST[i]
    counted = {}
    facts = {}
    samples = {}
    attempts = []
    for j, f in enumerate((swaps, nni, regraft, branch, lambda t: branch(t, False))):
        n = m = 0
        for e, h in f(source):
            n += 1
            if h in FOREST:
                m += 1
                continue
            key = pack("94I", *sorted(index.setdefault(a, len(index)) for a in h))
            if key not in counted:
                z = direct(h, book)
                counted[key] = [z, 0]
                samples.setdefault(z, [j, e])
                x = z & JOINT
                if x not in facts:
                    facts[x] = [set(h), set(h), 0]
                r = facts[x]
                r[0].intersection_update(h)
                r[1].update(h)
                r[2] += 1
            counted[key][1] |= 1 << j
        attempts.append([n, m])
    return counted, facts, samples, attempts


def compare(L, R):
    out = []
    for p in PANELS:
        cnt = Counter()
        example = None
        for a, x in sorted(L.items()):
            for b, y in sorted(R.items()):
                d = ((a ^ b) & p).bit_count()
                cnt[d] += x * y
                if example is None or d < example[0]:
                    example = [d, a, b]
        assert sum(cnt.values()) == sum(L.values()) * sum(R.values())
        out.append([sorted(cnt.items()), example])
    return out


def run(times, inputs):
    index = {}
    book = panel()
    base = [direct(T, book) for T in FOREST]
    raw = [inventory(i, book, index) for i in range(5)]
    baseline = past(54, "spr")
    counts = []
    for j in range(5):
        sets = [{k for k, (v, m) in r.items() if m >> j & 1} for r, *_ in raw]
        counts.append([sum(z[j][0] for *_, z in raw), len(set.union(*sets))])
    assert counts == [
        [r["moves"]["attempts"], r["topologies"]] for r in baseline["cases"]
    ]
    pairs = []
    for i, j in combinations(range(5), 2):
        X, _, a, _ = raw[i]
        Y, _, b, _ = raw[j]
        both = X.keys() & Y.keys()
        assert all(X[k][0] == Y[k][0] for k in both)
        A = Counter(v for v, m in X.values())
        B = Counter(v for v, m in Y.values())
        single = [compare(A, {base[j]: 1}), compare({base[i]: 1}, B)]
        assert all(s[3][1][0] >= 3 and s[4][1][0] >= 3 for s in single)
        spr = compare(
            Counter(v for v, m in X.values() if m & 28),
            Counter(v for v, m in Y.values() if m & 28),
        )
        allmoves = compare(A, B)
        _, x, y = allmoves[3][1]
        pairs.append(
            [i, j, len(both), [z[3] for z in single], spr, allmoves, [a[x], b[y]]]
        )
    common = set.union(*(r[0] for _, T, *_ in raw for r in T.values()))
    questions = sorted(common - {q for q in book[:33] if isinstance(q, int)})
    inventory_ids = {q: i for i, q in enumerate(questions)}

    def bits(S):
        return hex(sum(1 << inventory_ids[q] for q in S if q in inventory_ids))

    classes = [
        [i, x, n, bits(a), bits(b)]
        for i, (_, T, *_) in enumerate(raw)
        for x, (a, b, n) in sorted(T.items())
    ]
    return {
        "size": [len(row[0]) for row in raw],
        "origins": base,
        "counts": counts,
        "pairs": pairs,
        "possible": questions,
        "classes": classes,
    }
