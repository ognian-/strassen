"""The retained basis exchange and exhaustive residual kernel test."""

from collections import Counter
from itertools import combinations, pairwise, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftynine.gocsteplifts import decode, normal, outer, span, tensor
from ..fiftyseven.rightsets import read
from ..fiftysix.sevenlabels import basis_products, matrank, quotient
from .rightsets_common import emit

FIX = (195, 32, 6)
FULL = (1 << 81) - 1


def expand(B):
    L = [0]
    for v in B:
        L.extend([x ^ v for x in L])
    return L


def key(B):
    return tuple(
        normal({i: v for i, v in B.items() if i != k}, B[k]) for k in sorted(B)
    )


def one(x):
    first = (x & -x).bit_length() - 1
    row = (x >> (9 * (first // 9))) & 511
    y = 0
    while x:
        k = ((x & -x).bit_length() - 1) // 9
        if x >> (9 * k) & 511 != row:
            return None
        y |= 1 << k
        x ^= row << (9 * k)
    return y, row


def lift(A, goal):
    D = {}
    for j, u in enumerate(A):
        m = 1 << j
        while u:
            k = u.bit_length() - 1
            if k not in D:
                D[k] = (u, m)
                break
            v, t = D[k]
            u ^= v
            m ^= t
        if not u:
            return
    labels = [0] * 14
    for bit, x in enumerate(goal):
        while x:
            k = x.bit_length() - 1
            v, t = D[k]
            x ^= v
            for j in range(14):
                labels[j] ^= (t >> j & 1) << bit
    assert min(labels) > 0
    return tuple(sorted([(x, *one(y)) for x, y in zip(labels, A, strict=True)] + [FIX]))


def setup():
    seed = [decode(v[1:]) for v in read("sevenlabels")["packed"]]
    extra = read("rightsets_rank", 58)["flips"]
    old = seed + [decode(v[3]) for v in extra]
    T = tensor(seed[0])
    goal = [((T ^ tensor([FIX])) >> (81 * j)) & FULL for j in range(9)]
    Q = span(goal)
    assert len(Q) == 8
    groups = [
        {outer(y, z) for _, y, z in Z if (y, z) != (32, 6)}
        for _, _, Z, _ in read("split", 52)["types"]
    ]
    U = {q: normal(Q, q) for G in groups for q in G}
    assert len(groups) == 132 and len(U) == 33
    assert all(len(span(G)) == 12 for G in groups)
    for u in U:
        y, z = one(u)
        assert not ((y & 54).bit_count() % 2 or z & 260)
    lifted = {}
    low = {}
    for G in groups:
        for B in combinations(sorted(G), 4):
            if B not in lifted:
                lifted[B] = set()
                low[B] = span(U[x] for x in B)
            lifted[B].update(x for x in G if x not in B and not normal(low[B], U[x]))
    keep = sorted(B for B, v in lifted.items() if not v)
    summary = Counter((len(low[B]), len(c)) for B, c in lifted.items())
    spaces = set()
    allold = set()
    for W in old:
        assert FIX in W and tensor(W) == T
        assert len(span(outer(x, y) for x, y, z in W)) == 15
        B = span(outer(y, z) for x, y, z in W if (x, y, z) != FIX)
        assert len(B) == 14
        spaces.add(key(B))
        allold.add(tuple(sorted(W)))
    assert len(allold) == 387 and len(spaces) == 9
    recovered = set()
    info = []
    for B in sorted(spaces):
        pool = [u for u in expand(B)[1:] if one(u)]
        size = 0
        for A in combinations(pool, 14):
            W = lift(A, goal)
            if W:
                size += 1
                recovered.add(W)
        info.append([B, len(pool), size])
    assert recovered == allold
    return T, goal, groups, allold, keep, sorted(summary.items()), info


def compact(u):
    v = 0
    for i in range(9):
        x = u >> (9 * i) & 511
        if i != 5:
            v |= (x & 3 | ((x & 248) >> 1)) << (8 * (i - int(i > 5)))
    return v


def restore(v):
    u = 0
    for i in range(8):
        x = v >> (8 * i) & 255
        row = x & 3 | ((x & 124) << 1)
        u |= row << (9 * (i + int(i >= 5)))
        if 54 >> (i + int(i >= 5)) & 1:
            u ^= row << 45
    return u


def cases(B, goal):
    S = quotient(B, goal)
    n = len(S)
    lifts = basis_products(B)
    ranks = [min(matrank(y ^ t) for t in lifts) for y in S.values()]
    L = [0]
    while len(L) < n:
        p = max(
            (i for i in S if i not in L),
            key=lambda j: sum(1 << ranks[h ^ j] for h in L),
        )
        L.extend([p ^ i for i in L])
    A = [*B, *[S[j] for j in L[1:]]]
    assert all(restore(compact(u)) == u for u in A)
    return n, ranks, [n, *map(compact, A)]


def solve():
    T, goal, groups, old, Bs, summary, info = setup()
    extra = (8, 8404992, 25769803776, 1315051091192184905)
    assert extra not in Bs and any(set(extra) <= G for G in groups)
    sets = {W: {outer(y, z) for _, y, z in W} for W in old}
    expected = {W for W, Y in sets.items() if set(extra) < Y}
    assert len(expected) >= 20
    Bs = [*Bs, extra]
    problems = [cases(B, goal) for B in Bs]
    with TemporaryDirectory() as d:
        path = Path(d) / "labels"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_name("rightsets_ten.cpp")),
                "-o",
                str(path),
            ]
        )
        text = "".join(
            " ".join(map(str, [j, *row])) + "\n"
            for j, (_, _, row) in enumerate(problems)
        )
        output = check_output([path], input=text.encode()).splitlines()
    fresh = set()
    result = []
    for i, (B, prob, report) in enumerate(zip(Bs, problems, output, strict=True)):
        j, labels, wide, *tail = map(int, report.split())
        nodes = tail[:11]
        count = tail[11]
        assert i == j and len(tail) == 12 + 10 * count
        lifts = expand(B)
        hits = set()
        for u in range(count):
            cosets = tail[12 + 10 * u : 22 + 10 * u]
            L = [[v ^ restore(w) for v in lifts if one(v ^ restore(w))] for w in cosets]
            assert all(L)
            for A in product(*L):
                W = lift(B + A, goal)
                assert W and tensor(W) == T
                hits.add(W)
                if W not in old:
                    fresh.add(W)

        if B == extra:
            assert hits == expected
            control = [B, prob[0], sum(prob[1]), labels, wide, nodes, count, len(hits)]
            continue
        assert hits & old == {W for W, Y in sets.items() if set(B) < Y}
        result.append([B, prob[0], sum(prob[1]), labels, wide, nodes, count, len(hits)])
    freshrows = []
    for W in sorted(fresh):
        assert len(span(outer(x, y) for x, y, z in W)) == 15
        Y = {outer(y, z) for x, y, z in W}
        counts = [len(Y & G) for G in groups]
        freshrows.append(
            [W, max(counts), [j for j, n in enumerate(counts) if n == max(counts)]]
        )
    return {
        "exchange": summary,
        "spaces": info,
        "cases": result,
        "old": len({W for W, Y in sets.items() if any(set(B) < Y for B in Bs[:-1])}),
        "check": control,
        "new": freshrows,
    }


def price():
    from ..fiftyeight.rightsets_rank import replay, stock
    from ..fiftynine.gocstepthree import schedule
    from ..fiftyseven.rightsets_rank import ORDER
    from ..fiftysix.sevenprice import ORDER as smaller

    data = [V for r, V in stock() if r == 7]
    W = data[26]

    def guard(T, slots, model=W):
        reg = [None] * slots
        paid = Counter()
        live = [0] * 15
        used = set()
        flags = []
        repeats = []
        for j, (op, k, u, v) in enumerate(T):
            paid[op] += 1
            if op in ("x", "y"):
                assert all(t.bit_count() == 1 or (op, t) in reg for t in (u, v))
                reg[k] = (op, u ^ v)
            else:
                if op == "p":
                    assert u not in used
                    used.add(u)
                    assert all(
                        t.bit_count() == 1 or (a, t) in reg
                        for a, t in zip(("x", "y"), model[u][:2], strict=True)
                    )
                    form = 1 << u
                else:
                    if slots == 2:
                        # LVI two-slot sums always read both registers.
                        u = 1 - k
                    assert op == "s" and reg[k][0] == reg[u][0] == "p"
                    form = reg[k][1] ^ reg[u][1]
                reg[k] = ("p", form)
                for i in range(15):
                    if form >> i & 1:
                        if live[i] & v:
                            repeats.append([j, i, live[i] & v])
                        live[i] ^= v
                paid["push"] += v.bit_count()
            for i, b in enumerate(live):
                if z := b & ~model[i][2]:
                    flags.append([j, i, z])
        assert repeats == ([[flags[-1][0] + 1, 14, 8]] if flags else [])
        assert live == [z for x, y, z in model] and len(used) == 15
        return sum(paid.values()) - 23, flags

    sep = [0, 3, 8, 10, 15, 18, 30, 46]
    blocks = [ORDER[j:k] for j, k in pairwise(sep)]
    assert len(ORDER) == 46
    entries = {}
    for m in range(64):
        order = (
            [i for i in range(6) if m >> i & 1]
            + [6]
            + [i for i in range(6) if not m >> i & 1]
        )
        T = [t for i in order for t in blocks[i]]
        cost, bad = guard(T, 2)
        h = sum(len(blocks[i]) for i in range(6) if m >> i & 1)
        assert cost == 44 and bad == [[k, 14, 8] for k in range(h + 7, h + 15)]
        entries.setdefault(h, order)
    ranges = [set(range(h + 7, h + 15)) for h in sorted(entries)]
    split = [0, 8, 16, 24]
    pay = [14, 22, 30, 38]
    assert set(split) <= set(entries)
    assert all(R.intersection(pay) for R in ranges)
    clean = []
    for op, k, u, v in ORDER:
        if op == "p":
            v = {13: 8, 14: 0, 3: 26, 10: 8}.get(u, v)
        if op == "s" and v == 73:
            v = 65
        clean.append((op, k, u, v))
    assert replay(W, clean)[1] == 45 and replay(data[51], smaller)[1] == 44
    assert guard(clean, 2) == (45, [])
    assert guard(schedule(), 3) == (41, [])
    assert guard(smaller, 2, data[51]) == (44, [])
    return {
        "blocks": blocks,
        "shifts": sorted(entries.items()),
        "disjoint": split,
        "checks": pay,
        "control": [45, 41, 44],
    }


def run():
    return {"labels": solve(), "payment": price()}


if __name__ == "__main__":
    emit(run)
