"""Price profile width, lookup and a four-sample forecast on three offset blocks."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ._pages import scan


@cache
def block(n, s):
    return sorted(scan(n, s))


def support(seq, mod):
    M = {}
    for x in seq:
        v = x % mod
        if M.get(v, -1) < x:
            M[v] = x
    return sorted(M.values())


def armwords(lens, weights, guard=True):
    k = sum(weights)
    n = 0
    values = []
    earlier = 0
    for m, h in zip(lens, weights, strict=True):
        k -= h
        a = (1 << n) * 3**k
        values.append(
            [a * b for b in support(block(m, h), 3 ** (h + earlier if guard else h))]
        )
        n += m
        earlier += h
    return values


def compare(lens, w):
    mod = 3 ** sum(w)
    arms = armwords(lens, w)
    sizes = list(map(len, arms))
    perm = sorted(range(3), key=lambda j: (lens[j], j))
    rows = []
    answer = None
    for a, b, c in ((0, 1, 2), (0, 2, 1), (1, 2, 0)):
        i, j, k = perm[a], perm[b], perm[c]
        X, Y, Z = arms[i], arms[j], arms[k]
        p = len(X) * len(Y)
        front = support((x + y for x in X for y in Y), mod)
        candidate = support((h + z for h in front for z in Z), mod)
        if answer is None:
            answer = candidate
        assert answer == candidate
        q = min(4, p)
        sample = set()
        for h in range(q):
            l, r = divmod(h * p // q, len(Y))
            sample.add((X[l] + Y[r]) % mod)
        rows.append(
            [
                len(front),
                p + len(front) * len(Z),
                p,
                len(Z),
                p * (12 + (12 // q) * len(sample) * len(Z)),
                q,
                k,
            ]
        )
    assert len(set(answer)) == len(answer)
    risky = armwords(lens, w, False)
    loss = 0
    if arms != risky:
        weak = support(map(sum, product(*risky)), mod)
        loss = len(set(answer) - set(weak))
    small = min(v[0] for v in rows)
    optimal = min(v[1] for v in rows)
    narrow = min(v[1] for v in rows if v[0] == small)
    heavy = max(range(3), key=lambda i: (rows[i][3], rows[i][-1]))
    pick = (
        min(range(3), key=lambda i: rows[i][4]) if max(v[2] for v in rows) > 64 else 0
    )
    paid = sum(v[5] for v in rows) if max(v[2] for v in rows) > 64 else 0
    score = [optimal, narrow, rows[0][1], rows[heavy][1] + 3, rows[pick][1] + 3 + paid]
    return answer, score, [lens, w, sizes, rows, pick, loss]


def run(times, inputs):
    log = []
    faults = {}
    worst = {}
    for n in range(3, 15):
        counts = Counter()
        total = [0] * 5
        for i, j in combinations(range(1, n), 2):
            lens = (i, j - i, n - j)
            joint = {}
            for w in product(*(range(v + 1) for v in lens)):
                answer, score, detail = compare(lens, w)
                counts["tests"] += 1
                for a, c in enumerate(score):
                    total[a] += c
                for name, delta in (
                    ("loss", detail[-1]),
                    ("narrow", score[1] - score[0]),
                    ("sample", score[4] - score[2]),
                    ("saving", score[2] - score[4]),
                ):
                    if delta > 0:
                        counts[name] += 1
                        faults.setdefault(name, [detail, score])
                        if name not in worst or delta > worst[name][0]:
                            worst[name] = [delta, detail, score]
                joint.setdefault(sum(w), []).extend(answer)
            for s, values in joint.items():
                assert support(values, 3**s) == support(block(n, s), 3**s)
        log.append([n, counts, total])
    return {"log": log, "first": faults, "worst": worst}
