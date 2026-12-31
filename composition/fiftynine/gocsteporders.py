"""Price the middle of physical commutations. Ask for alternative purchases."""

from collections import Counter
from functools import cache
from itertools import product

from ..fiftyseven.choicesbase import normalized, past


def square():
    from ..fiftyfour import _signed as s
    from ..fiftysix import paidbase as b

    P, w, _, _ = b.instance()
    axis = [s.axis(*s.label(*q[1:])) for q in w]
    root = b.advance(P[2], 0, frozenset(P[0]), ())

    @cache
    def step(state, i):
        return b.take(P[2], state, w[i])

    def play(word):
        slots = [root]
        counts = [0]
        hits = {}
        for j, i in enumerate(word):
            t = step(slots[-1], i)
            assert t is not None and len(t[1]) + len(t[2]) <= 31
            slots.append(t)
            c = counts[-1] + 1
            if j + 1 < len(word):
                for v in hits.get(t, ()):
                    if len({axis[a] for a in word[v : j + 1]}) <= 2:
                        c = min(c, counts[v])
            hits.setdefault(t, []).append(j + 1)
            counts.append(c)
        assert not counts[-1] % 2
        return counts[-1] // 2, slots

    panels = []
    for a, (span, W, _) in enumerate(past(57, "scans")["witnesses"]):
        initial, ref = play(W)
        assert not s.ledger([w[j] for j in W])
        V = W[:]
        if span == 0:
            V.remove(702)
            V.insert(V.index(690), 702)
        if span == 18:
            V.remove(676)
            V.insert(V.index(678) + 1, 676)
            i = V.index(701)
            assert V[i + 1] == 702
            V[i], V[i + 1] = V[i + 1], V[i]
        value, states = play(V)
        assert states[-1] == ref[-1]
        q = V.index(92)
        r = V.index(116)
        first = list(range(93, 97))
        last = list(range(117, 121))
        prices = []
        for i, j in product((False, True), repeat=2):
            X = V.copy()
            X[q : q + 6] = ([97, 92] if i else [92, 97]) + first
            X[r : r + 6] = last + ([121, 116] if j else [116, 121])
            assert sorted(X) == sorted(V)
            fee, U = play(X)
            assert all(
                t == z
                for h, (t, z) in enumerate(zip(U, states, strict=True))
                if not (q < h < q + 6 or r < h < r + 6)
            )
            prices.append(fee)
        assert prices[0] == value < min(prices[1:3])
        panels.append([a, span, initial, value, q, r + 4, prices])
    step.cache_clear()
    return panels


def irredundant(U, q, offers):
    choices = [i for i in range(1, U + 1) if i & ~U == 0 and i.bit_count() <= q]
    forbidden = [
        sum(1 << j for j, D in enumerate(choices) if D & H == 0) for H in offers
    ]
    current = {0}
    for G in forbidden:
        remaining = {x for x in current if x & G}
        for z in current - remaining:
            t = G
            while t:
                b = t & -t
                t -= b
                v = z | b
                if not any((x & v) == x for x in remaining):
                    remaining.add(v)
        current = {
            x for x in remaining if not any(z != x and (z & x) == z for z in remaining)
        }
    words = [tuple(D for j, D in enumerate(choices) if h >> j & 1) for h in current]
    return [
        sorted(Counter(map(len, words)).items()),
        max(words, key=lambda p: (len(p), p), default=()),
    ]


@cache
def arities(A, offers):
    U = 0
    for v in offers:
        U |= v
    maximal = tuple(x for x in offers if all(x == t or x & ~t for t in offers))
    broad = tuple(U ^ x for x in maximal) if len(maximal) > 1 else ()
    answer = [irredundant(U, q, maximal) for q in (1, 2)]
    for p in (answer[0][-1], answer[1][-1], broad):
        for i, x in enumerate(p):
            survivors = [
                M for M in maximal if all(M & v for j, v in enumerate(p) if i != j)
            ]
            assert survivors and all(not M & x for M in survivors)
    return [maximal, answer, broad]


def boards():
    # The prior receipts retain the actual labelled schedules, alternatives
    # are credited to one common receipt only.
    old = past(58, "choicesgates")["priority"]
    stats = Counter()
    tables = []
    for j, d in enumerate(old, 1):
        a = []
        for live, n, cap, _, F, oldrules in d["panels"]:
            maximal, answers, allp = arities(tuple(d["actions"]), tuple(F))
            profile = tuple(len(h[1]) for h in answers) + (len(allp),)
            assert list(profile) == sorted(profile)
            stats[profile] += 1
            a.append([live, n, cap, maximal, profile, answers, allp, len(oldrules[2])])
        tables.append([j, d["actions"], a])
    return {"stats": [[*k, c] for k, c in sorted(stats.items())], "tables": tables}


def pappus():
    from ..fiftyseven.contextdate import BAD

    triples = [i for i in range(512) if i.bit_count() == 3 and i not in BAD]
    panels = []
    for offers in (triples, [511 ^ x for x in triples], [3, 5, 6]):
        d = {}
        for z in range(512):
            d[z] = any(z & H == z for H in offers)
        conflicts = [
            z
            for z in range(512)
            if not d[z]
            and z.bit_count() > 1
            and all(d[z ^ b] for b in (1 << j for j in range(9)) if z & b)
        ]
        panels.append(
            [
                len(offers),
                sorted(Counter(v.bit_count() for v in conflicts).items()),
                conflicts,
            ]
        )
    return panels


def dc():
    # Keep only adjacent swaps of the three named chains with peak one.
    perms = [""]
    L = ("Aa", "Bb", "DCcd")
    for p in perms:
        for t in L:
            v = sum(x in p for x in t)
            if v < len(t):
                perms.append(p + t[v])
    H = {p for p in perms if len(p) == 8 and p[:2] not in ("AB", "BA")}
    nodes = {p for p in H if p[:2] != "DC"}
    W = [p for p in nodes if p[:2] == "Aa"]
    seen = set(W)
    for p in W:
        for i in range(7):
            q = p[:i] + p[i + 1] + p[i] + p[i + 2 :]
            if q in nodes - seen:
                seen.add(q)
                W.append(q)
    return [len(H), len(nodes), len(seen), sum(q[:2] == "Bb" for q in seen)]


def run(times=None, inputs=None):
    return normalized(
        {"physical": square(), "boards": boards(), "controls": pappus(), "dc": dc()}
    )
