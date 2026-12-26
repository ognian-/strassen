"""All single releases and the complete two-case classification at 16 products."""

from collections import Counter, defaultdict
from io import StringIO
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftythree.lift import add, bases, charge, decompose, normal, span, src
from .common import old, past


def problem():
    panel = old("lift")
    target = panel["target"]
    v = panel["deleted"]
    goal = target[v.bit_length() - 1]
    tmp = target.copy()
    tmp[v.bit_length() - 1] = 0
    l, r, Q, *_ = panel["quotient"]
    L, R = span(l), span(r)

    def pi(y, z):
        return src.outer(normal(L, y), normal(R, z))

    assert add(pi(*t) for t in decompose(goal)) == Q and len(decompose(Q)) == 3
    lists = past(52, "split")["types"]
    assert v == 16 and len(lists) == 132
    log = StringIO()
    print(
        len(lists), v, *(u >> (9 * j) & 511 for u in target for j in range(9)), file=log
    )
    groups = {}
    summaries = []
    for i, (tag, r, t, _) in enumerate(lists):
        assert len(t) == 13 and src.tensor(t) == tmp and r == 3
        assert all(x > 0 and not x & v and not pi(y, z) for x, y, z in t)
        # Full independence proves every released column is needed on
        # at least one of the undeleted slices.
        reps = {0: 0}
        for j, (_, a, b) in enumerate(t):
            m = src.outer(a, b)
            reps.update({q ^ m: w | 1 << j for q, w in reps.items()})
        assert len(reps) == 8192
        if tag not in groups:
            ones = sorted(q for q in reps if len(decompose(q)) == 1)
            small = sorted(q for q in reps if len(decompose(q ^ goal)) == 3)
            groups[tag] = set(reps), ones, small
            summaries.append((tag, len(ones), len(small)))
            for q in small:
                for triple in bases(q ^ goal):
                    col = [pi(*a) for a in triple]
                    assert len(span(col)) == 3 and add(col) == Q
        space, ones, small = groups[tag]
        assert space == reps.keys()
        print(i, tag, len(ones), len(small) * 28, file=log)
        for x, y, z in t:
            print(x, y, z, file=log)
        for q in ones:
            print(reps[q], *decompose(q)[0], file=log)
        for q in small:
            for triple in bases(q ^ goal):
                print(reps[q], *(a for u in triple for a in u), file=log)
    return log.getvalue(), sorted(summaries)


def unpack(word):
    return [(v & 511, (v >> 9) & 511, v >> 18) for v in word]


def circuit(demands, seq, disjoint):
    A = {1 << i for i in range(9)}
    path = []
    for y in seq:
        assert 0 < y < 512 and y not in A
        x = min(x for x in A if (y ^ x) in A and (not disjoint or not x & (y ^ x)))
        A.add(y)
        path.append((y, x, y ^ x))
    assert set(demands) <= A
    return path


def transpose(column, program):
    # Accumulate back along every reversed edge. Count the additions in
    # the output circuit and compare its full binary matrix.
    R = defaultdict(list)
    for i, t in enumerate(column):
        R[t].append(1 << i)
    cost = 0
    for z, x, y in reversed(program):
        assert R[z]
        cost += len(R[z]) - 1
        w = add(R[z])
        R[x].append(w)
        R[y].append(w)
    for k in range(9):
        S = R[1 << k]
        cost += max(0, len(S) - 1)
        assert bool(S) == (k < 8)
        assert add(S) == sum(1 << i for i, a in enumerate(column) if a >> k & 1)
    assert cost == len(program) + len(column) - 8
    return cost


def decode_witnesses(D, raw, disjoint, xor):
    forms = {}
    for i, n, k, h, ok, *u in D["A"]:
        T = u[:n]
        a = circuit(T, u[n : 2 * n + k], True)
        b = circuit(T, u[2 * n + k :], False) if ok else None
        assert len(a) == n + k and (b is None or len(b) == n + h)
        forms[i] = (T, a, b, n + h)
    goal = old("lift")["target"]
    words = {}
    for i, u, v, w, *row in D["W"]:
        t = unpack(row)
        assert len(t) == 16 and src.tensor(t) == goal
        q = sum(charge(t))
        s = m = 0
        exact = True
        for j, (key, column) in enumerate(zip((u, v, w), zip(*t), strict=True)):
            T, a, b, h = forms[key]
            assert T == sorted({x for x in column if x.bit_count() > 1})
            s += len(a)
            m += h
            exact &= b is not None
            if j == 2:
                transpose(column, a)
                if b is not None:
                    transpose(column, b)
        assert q >= raw and s >= disjoint and m >= xor
        words[i] = [t, [q, s, m], exact]
    return words


def decode(text):
    D = defaultdict(list)
    for line in text.splitlines():
        D[line[0]].append(list(map(int, line[1:].split())))
    [(count, distinct, _nforms, raw, disjoint, xor)] = D["D"]
    assert sum(r[-1] for r in D["P"]) == sum(r[-1] for r in D["M"]) == distinct
    assert sum(sum(row[:3]) * row[3] for row in D["M"]) == count
    assert sum(r[3] for r in D["M"] if r[0]) == old("lift")["unique"]
    assert len(D["L"]) == 1716 + 132
    words = decode_witnesses(D, raw, disjoint, xor)
    lists = past(52, "split")["types"]
    costs = [Counter() for _ in range(3)]
    gain = Counter()
    counts = Counter()
    shared = Counter()
    for j, row in enumerate(D["L"]):
        g, A, B, C, r, d, p, w0, w1, w2, *rest = row
        assert g == j and len(rest) == 10
        release = j < 1716
        idx, omitted = divmod(j, 13) if release else (j - 1716, -1)
        t = lists[idx][2]
        required = {(y, z) for a, (_, y, z) in enumerate(t) if a != omitted}
        assert len(required) == 13 - release
        for k, w in enumerate((w0, w1, w2)):
            T, F, e = words[w]
            assert F[k] == (r, d, p)[k] and (e or k != 2)
            assert required <= {(y, z) for _, y, z in T}
        assert sum(rest[3:7]) == sum(rest[7:])
        if not release:
            continue
        for c, h in zip(costs, (r, d, p), strict=True):
            c[h] += 1
        retained = D["L"][1716 + idx]
        gain[tuple(retained[k + 4] - price for k, price in enumerate((r, d, p)))] += 1
        counts["old"] += A
        counts["one"] += B
        counts["two"] += C
        shared[tuple(bool(x) for x in rest[-3:])] += 1
    assert sum(counts.values()) == count
    assert all(min(k) >= 0 for k in gain)
    global_scores = []
    for i, *s in D["G"]:
        _, prices, e = words[i]
        global_scores.append((i, s, prices, e))
    return {
        "size": D["D"][0],
        "all": counts,
        "unique": D["M"],
        "unshared_disjoint": D["P"],
        "minima": [sorted(c.items()) for c in costs],
        "gains": sorted(gain.items()),
        "shared_sources": sorted(shared.items()),
        "global": global_scores,
        "cases": D["L"],
        "supports": D["W"],
        "programs": D["A"],
    }


def run(times, inputs):
    log, overview = problem()
    with TemporaryDirectory() as d:
        cmd = Path(d) / "release"
        source = Path(__file__).with_suffix(".cpp")
        check_output(["g++", "-std=c++20", "-O3", str(source), "-o", str(cmd)])
        text = check_output([str(cmd)], input=log, text=True)
    return {"spaces": overview, **decode(text)}
