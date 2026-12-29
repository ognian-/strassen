"""Independent short certificate for the failure of four fixed five-row banks."""

from collections import Counter
from itertools import combinations, permutations

from ..fiftysix.twostars import menus

WEIGHT = (7, 12, 17, 19, 21, 22, 22)


def maximal(U):
    A = []
    for S in sorted(set(U), key=lambda q: (-len(q), tuple(sorted(q)))):
        if not any(S <= w for w in A):
            A.append(S)
    return A


def inexpensive(T):
    """Enumerate by intersections. No sliding identities or other banks."""
    full = [v for v in T if len(v) == 16]
    assert len(full) == 11
    known = frozenset()
    states = {frozenset()}
    while full:
        q = min(full, key=lambda v: len(v - known))
        full.remove(q)
        seen = q & known
        new = q - known
        actions = {t: [] for t in range(5)}
        for t in range(5):
            for z in combinations(sorted(new), 4 - t):
                if sum(i in z for i in WEIGHT) < 2:
                    actions[t].append(frozenset(z))
        nxt = set()
        for S in states:
            u = len(S & seen)
            if u > 4:
                continue
            for z in actions[u]:
                v = S | z
                if sum(i in v for i in WEIGHT) < 2 and all(len(v & t) <= 4 for t in T):
                    nxt.add(v)
        states = nxt
        known |= q
    # Letters in no full receiver can always be dropped when
    # constructing the minimal obstructions.
    for a in sorted(set(range(32)) - known):
        states |= {S | {a} for S in states if all(len((S | {a}) & t) <= 4 for t in T)}
    mins = []
    for q in sorted(states, key=lambda t: (len(t), tuple(sorted(t)))):
        if not any(t <= q for t in mins):
            mins.append(q)
    return len(states), mins


def trees():
    # Build the actual decoder first. A tree is accepted on the
    # exact two versus three balance, then inverted at parity.
    H = [v for v in range(32) if v.bit_count() == 2]
    E = [v for v in range(1, 32) if v.bit_count() % 2 == 0]
    Z = set()
    for t in combinations(H, 4):
        if not any(all((v & c).bit_count() == 1 for c in t) for v in H):
            continue
        D = {tuple((v & c).bit_count() % 2 for c in t): v for v in E}
        if len(D) != 15:
            continue
        Z.add(tuple(sorted(D[tuple(int(i == j) for i in range(4))] for j in range(4))))
    assert len(Z) == 120
    first = []
    for count in (2, 3):
        q = min(z for z in Z if sum(x.bit_count() == 4 for x in z) == count)
        first.extend(permutations(q))
    # Verify both shape orbits directly, before fixing the first tree.
    assert {
        tuple(sorted(sum(1 << g[i] for i in range(5) if x >> i & 1) for x in q))
        for q in first[::24]
        for g in permutations(range(5))
    } == Z
    next_labels = Counter()
    for z in Z:
        for i in range(4):
            for s in combinations(z, i):
                a = sum(1 << v for v in s)
                next_labels[a] |= sum(1 << v for v in z if v not in s)
    return first, next_labels


def decide(U, first, allowed):
    F = [tuple(sorted(S)) for S in U if len(S) == 4]
    G = [tuple(sorted(S)) for S in U if 2 <= len(S) < 4]
    start = set(F[0])
    order = list(F[0])
    rules = []
    # Only variables that occur on saturated faces are needed first.
    while True:
        rest = set().union(*F) - start
        if not rest:
            break
        x = max(
            sorted(rest),
            key=lambda i: sum(100 ** len(start.intersection(t)) for t in F if i in t),
        )
        rules.append((x, [tuple(j for j in t if j in start) for t in F if x in t]))
        start.add(x)
        order.append(x)
    outsiders = sorted(set().union(*G) - start)
    assert all(len(q) == 4 for q in F)
    answers = 0
    failed = []

    # Each shorter restriction can disqualify one or many assignments.
    def check(i):
        if i == len(rules):
            nonlocal answers
            answers += 1
            invalid = 0
            for u, t in enumerate(G):
                if any(a in outsiders for a in t):
                    continue
                a = [color[z] for z in t]
                if len(set(a)) < len(t) or (len(a) == 3 and a[0] ^ a[1] ^ a[2] == 0):
                    invalid |= 1 << u
            if invalid:
                failed.append(invalid)
            return
        x, tests = rules[i]
        options = allowed[0]
        for t in tests:
            # Previously assigned labels on this face are distinct.
            options &= allowed[sum(1 << color[j] for j in t)]
            if not options:
                return
        while options:
            v = options & -options
            options -= v
            color[x] = v.bit_length() - 1
            check(i + 1)

    color = [0] * 32
    for z in first:
        for x, y in zip(order[:4], z, strict=True):
            color[x] = y
        check(0)
    if not answers:
        return None
    assert len(failed) == answers
    winner = next(
        p
        for n in range(1, len(G) + 1)
        for p in combinations(range(len(G)), n)
        if all(mask & sum(1 << i for i in p) for mask in failed)
    )
    return {
        "bases": F,
        "representatives": answers,
        "smaller": [G[i] for i in winner],
        "unused": outsiders,
    }


def run(times, inputs):
    # Reconstruct the menus independently of the colour/forest census.
    T = maximal(frozenset(q) for q in menus()[1])
    size, U = inexpensive(T)
    first, allowed = trees()
    paths = []
    for B in U:
        detail = decide(maximal(q & B for q in T), first, allowed)
        if detail:
            paths.append(dict(bank=sorted(B), **detail))
    return {
        "weights": WEIGHT,
        "maximal": len(T),
        "cheap": size,
        "minimal": len(U),
        "short": paths,
    }
