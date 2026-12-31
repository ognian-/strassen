"""Install nine truthful cuts or two fewer host rows before choosing a service."""

from collections import Counter
from itertools import combinations

from ..fiftyseven.rightsets import read
from .rightsets_common import emit


def advice(i, j, a=7):
    # Nine protected centres, two ordinary, two missing.
    b, c = (25, 30) if a == 7 else (19, 28)
    if i >= 9 and j >= 13:
        free = (
            [20, 10, 0, 23, 14, 7, 29, 26, 25]
            if a == 7
            else [24, 4, 0, 30, 15, 13, 26, 21, 19]
        )
        cost = 2
    else:
        cost = max(3, (18 - j + 1) // 2 - 1)
        free = (
            [a] * (9 - 2 * cost) + [c] * cost + [b] * cost
            if cost <= 4
            else [c] * 4 + [b] * 5
        )
    free.insert(i - 6, 0)
    free.insert(j - 6, a)
    return cost, free + [b, c]


def classify(code, unpaid):
    return next(
        (
            [u + 6, v + 6, r]
            for u, v in combinations(range(13), 2)
            if u + 6 in unpaid
            for r in range(32)
            if max((code[u] ^ r).bit_count(), (code[v] ^ r).bit_count()) <= 1
        ),
        None,
    )


def replay(i, j, code):
    hidden = (i, j, 17, 18)
    assert classify(code, hidden) is None
    load = []
    bills = Counter()
    for r in range(32):
        options = [a for a, w in enumerate(code, 6) if (r ^ w).bit_count() <= 1]
        assert set(options[:-1]).isdisjoint(hidden)
        load.append(len(options))
        for a in options:
            for faulty in [None, i, j]:
                used = 0
                decide = options[-1]
                for b in options[:-1]:
                    used += 1
                    if (a == b) ^ (faulty == b):
                        decide = b
                        break
                assert decide == a
                bills[used] += 1
    assert sum(bills.values()) == 234
    return load, sorted(bills.items())


def execution():
    from ..fiftysix.causalbill import bill

    rows = []
    for i, j in combinations(range(6, 17), 2):
        for a in (7, 15):
            cost, code = advice(i, j, a)
            load, bills = replay(i, j, code)
            assert max(load) - 1 == cost == bills[-1][0]
            tests = []
            for h in range(6, 17):
                if h in (i, j):
                    continue
                for m in (17, 18):
                    # Harden the old missing date and withdraw h, retaining the advice.
                    tests.append([h, m, classify(code, {i, j, h, 35 - m})])
            rows.append([i, j, cost, code, load, bills, tests])
    old = []
    for cost in read("servicecost", 59)["execution"]["by_last"]:
        end, _, prior, word, *_ = cost
        data = bill(3, tuple(word), 0, 2)
        assert [max(x[4] for x in data if x[0] == k) for k in (11, 18)] == [prior, end]
        old.append([word, prior, end, max(x[4] for x in data)])
    return {
        "rows": rows,
        "prices": sorted(Counter(x[2] for x in rows[::2]).items()),
        "shared": old,
    }


def floor_cost(a, b, k):
    n = a + b - k
    return n + min(a, n) - max(0, a - k)


def fold():
    from ..fiftyfive.otherorigins import build, minimum
    from ..fiftysix.oneslot import BITS, OUT, PHASE, intersections, repeat

    groups = read("fibrecost", 54)["groups"]
    contexts = read("dispatch", 24)["cells"]
    assert len(contexts) == 25
    roots = sorted((p, tuple(q)) for p, L, *_ in read("oneslot")["banks"] for q in L)
    assert len(roots) == 28 and len(groups) == 128
    baseline = read("servicecost", 59)["fold"]
    assert len(baseline["disjoint"]) == 120
    perms = Counter(tuple(u for u, _ in p) for v, p, k, _ in groups if k in (2, 3))
    assert [[list(a), b] for a, b in sorted(perms.items())] == baseline["templates"]
    saved = {q for _, q in roots}
    G, H, _ = build(groups, contexts, ())
    assert len(G) == 249 and repeat(G, H, contexts)[0]
    # Reorder intact hosts once. Only the identity of the appended rows varies.
    core = [i for i, g in enumerate(G) if tuple(g) not in saved]
    pos = {x: j for j, x in enumerate(core)}
    fixed = [[pos[v] for v in H[i]] for i in core]
    completion = {x: j for j, i in enumerate(core) for x in G[i] if x & 258 == 258}
    assert len(core) == 221 and len(completion) == 128
    for p, q in roots:
        assert q[1] == q[0] | p
        assert minimum([q[0] | t for t in (0, 2, 256, 258)], q, contexts) == 1
    for g in G:
        assert all(intersections(g, contexts))
    for x, s in completion.items():
        for j, t in enumerate(BITS):
            assert fixed[s][j] == completion[x | t]
        paths = []
        for order in (OUT, OUT[::-1]):
            u = completion[258]
            seen = set()
            for b in order:
                if x & b:
                    seen.add((u, b))
                    u = fixed[u][BITS.index(b)]
            assert u == s
            paths.append(seen)
        assert len(paths[0]) < 2 or paths[0].isdisjoint(paths[1])
    phase = [BITS.index(b) for b in PHASE]
    tables = set()
    variation = [[set() for _ in PHASE] for _ in range(26)]
    schedules = []
    for pair in combinations(range(28), 2):
        order = [q for i, (p, q) in enumerate(roots) if i not in pair]
        groups_now = [G[i] for i in core] + order
        rows = [*fixed]
        for j, q in enumerate(order, len(core)):
            rows.append(
                [
                    completion[q[0] | 258] if b == 258 ^ (q[0] ^ q[1]) else j
                    for b in BITS
                ]
            )
        # Every initializer, including after any number of repetitions.
        assert sum(map(len, groups_now)) == 508
        for s, g in enumerate(groups_now):
            for y in g:
                for t in phase:
                    assert y | BITS[t] in groups_now[rows[s][t]]
                    assert (
                        rows[rows[s][t]][phase[1 - phase.index(t)]]
                        == completion[y | 258]
                    )
        layout = tuple(tuple(row[i] for i in phase) for row in rows[len(core) :])
        tables.add(layout)
        for j, w in enumerate(layout):
            for k, d in enumerate(w):
                variation[j][k].add(d)
        schedules.append([pair, layout])
    assert len(tables) == 378
    widths = [[len(v) for v in z] for z in variation]
    assert sum(n > 1 for w in widths for n in w) == floor_cost(14, 14, 2)
    return {
        "roots": roots,
        "core": [G[i] for i in core],
        "fixed": fixed,
        "schedules": schedules,
        "widths": widths,
        "letters": BITS,
        "types": sorted(perms.items()),
        "multiplicity": [floor_cost(14, 14, k) for k in range(1, 29)],
    }


def steering():
    from ..fiftyeight._rightsets_service import latch
    from ..fiftysix.swapsafe import BLOCKS, buy, rates, serve

    # Inverse swaps and one lost register update, including the last attempted update.
    z, o, t = latch()
    assert not set(o + z) & set(t) and t
    raw_data = read("swapstreams")
    results = []
    for changing in (False, True):
        ceiling = 4 if changing else 1
        for name, _, raw, tapes, ids in raw_data:
            tariff = Counter(ids)
            data = [(len(w), bytes.fromhex(v)) for w, v in raw]
            possibilities = []
            for j, tape in enumerate(tapes):
                pair = None
                checks = []
                net = 5
                for k, idx in enumerate(tape):
                    w, V = data[idx]
                    p, q = rates(k, changing)
                    saved, scan = serve(V, pair if w < 2 else None)
                    if pair:
                        assert checks or (w > 0 and net == 4 and k == 1)
                        if not checks:
                            net -= 1
                        assert (w <= 1) == bool(saved)
                        before = net
                        net += saved - 2 * min(w, 2) - q
                        checks.append([k, w, q, before, saved, net])
                    else:
                        assert scan == BLOCKS
                    option = buy(V, scan, "ack")
                    if len(checks) == 2:
                        possibilities.append((j, checks, p if option else 0, option))
                        break
                    if option:
                        pair = option
                        net -= p
                    else:
                        pair = None
                assert len(checks) == 2
            # Reserve the posted upper bound outside both locks. Also quote at actual
            # tape rates as a separate lower control.
            robust = max(4 + ceiling - x[3] for _, C, _, _ in possibilities for x in C)
            actual = max(4 + x[2] - x[3] for _, C, _, _ in possibilities for x in C)

            payments = []
            for taped, face in enumerate((robust, actual)):

                def charged(net, p, face=face):
                    return p + 4 if p and net + face >= p + 4 else 0

                pay = []
                for after in (False, True):
                    margins = [
                        C[-1][-1] - (charged(C[-1][-1], p) if after else 0)
                        for _, C, p, _ in possibilities
                    ]
                    grant = max(0, -min(margins))
                    assert grant <= face
                    book = Counter()
                    traces = []
                    for (j, C, p, option), margin in zip(
                        possibilities, margins, strict=True
                    ):
                        net = C[-1][-1]
                        for _, w, q, before, saved, end in C:
                            assert (
                                before + face
                                >= 4 + (q if taped else ceiling)
                                >= 2 * min(w, 2) + q
                            )
                            assert before + saved - q - 2 * min(w, 2) == end
                        post = net + grant
                        lock = charged(net, p) if after else charged(post - face, p)
                        pair = option if lock else None
                        if pair:
                            post -= p
                        assert post >= 4 * bool(pair)
                        low = post
                        success = sum(bool(a[4]) for a in C)
                        for k in range(C[-1][0] + 1, len(tapes[j])):
                            w, V = data[tapes[j][k]]
                            p, q = rates(k, changing)
                            ask = bool(pair) and post >= 4 + q
                            saved, scan = serve(V, pair if ask and w < 2 else None)
                            success += bool(saved)
                            post += (
                                saved
                                - (q if ask else 0)
                                - (2 * min(2, w) if pair else 0)
                            )
                            pair = buy(V, scan, "ack") if post >= p + 4 else None
                            if pair:
                                post -= p
                            assert post >= 4 * bool(pair)
                            low = min(low, post)
                        traces.append(
                            [tariff[j], C, margin, lock, success, low, 5 + grant - post]
                        )
                        book["short"] += tariff[j] * (margin < 0)
                        book["success"] += tariff[j] * success
                        book["excess"] += tariff[j] * (5 + grant - post)
                    pay.append([int(after), grant, book, traces])
                payments.extend((face, pay))
            results.append([int(changing), name, *payments])
    return {"latch": [z, o, t], "accounts": results}


def run():
    return {"execution": execution(), "fold": fold(), "steering": steering()}


if __name__ == "__main__":
    emit(run)
