"""Re-run the retained suffix in named states. Never consult a success mask in search."""

from collections import Counter, defaultdict
from time import perf_counter
from functools import cache
from .. import metasearch_pilot as m
from .common import get


def try_bank(data, rule, retain, bill, lazy=False, negative=None, mode=None):
    digits, start, states, ban, labels, n, idx = data

    def accept(x):
        bill["prices"] += 1
        bill["price_coordinates"] += sum(len(w) for p, w in labels)
        return (
            len(
                {
                    p + sum(bool(b) and not a & b for a, b in zip(x, w, strict=True))
                    for p, w in labels
                }
            )
            == n
        )

    if isinstance(rule, tuple):
        first, second = map(m.WORDS.get, rule)
        k = 0
        if retain:
            while first[k] == second[k]:
                k += 1
        words = [first, second]
    else:
        words = []
        k = 0
        if rule != "chart":
            slot = next((i for i, j in enumerate(digits) if j == m.MARK), None)
            bill["observed"] += 6 if slot is None else slot + 1
            if slot is not None:
                if rule == "last":
                    words = [tuple(i for i in m.WORDS[9] if i != slot) + (slot,)]
                else:
                    words = [m.WORDS[m.retag(rule, slot)]]
    initial = start, states[start]
    checkpoint = None
    for j, w in enumerate(words):
        bill["attempts"] += 1
        if j and checkpoint:
            u, x = checkpoint
            bill["restored"] += k
            off = k
        else:
            u, x = initial
            off = 0
        for depth, d in enumerate(w[off:], off + 1):
            t = digits[d]
            u |= t
            bill["checks"] += 1
            if u in ban:
                break
            x = m.join(x, states[t])
            bill["joins"] += 1
            if not j and depth == k:
                checkpoint = u, x
                bill["written"] += 1
                bill["peak_payload"] = max(
                    bill["peak_payload"], (u.bit_length() + 7) // 8 + len(x)
                )
        else:
            if accept(x):
                return m.RANK[w]
    # The chart arm tabulates the target character on all remaining
    # subsets. A true entry suffices for traversal, counts are unnecessary.
    bill["chart_calls"] += 1

    if negative is not None:
        # Exact restricted prohibition table, independent of digit names.
        blocked = []
        for mask in range(64):
            bill["validation_unions"] += 1
            if (
                start | sum(t for i, t in enumerate(digits) if not mask >> i & 1)
            ) in ban:
                blocked.append(mask)

    @cache
    def possible(left, value):
        if negative is None or not left:
            return decide(left, value)
        key = (
            value,
            tuple(states[t][idx] for i, t in enumerate(digits) if left >> i & 1),
            left,
            tuple(b for b in blocked if b != left and not b & ~left),
        )
        bill["validation_coordinates"] += left.bit_count()
        bill["validation_tests"] += len(blocked)
        bill["memo_probes"] += 1
        if key in negative:
            bill["hits"] += 1
            bill["different_mode"] += negative[key] != mode
            return False
        ok = decide(left, value)
        if not ok:
            negative[key] = mode
        return ok

    def decide(left, value):
        bill["chart_states"] += 1
        if not left:
            return value == 8
        u = start | sum(j for i, j in enumerate(digits) if not (left >> i & 1))
        ok = False
        for i, j in enumerate(digits):
            if left >> i & 1:
                bill["chart_edges"] += 1
                if u | j not in ban:
                    b = states[j][idx]
                    ok |= possible(left ^ (1 << i), (value & b) or (value | b))
                    if lazy and ok:
                        return True
        return ok

    def walk(left, u, x, path):
        if not left:
            return m.RANK[path] if accept(x) else None
        for i in range(5, -1, -1):
            if not left >> i & 1:
                continue
            t = digits[i]
            bill["checks"] += 1
            if u | t in ban:
                continue
            v = states[t][idx]
            if possible(left ^ (1 << i), (x[idx] & v) or (x[idx] | v)):
                bill["joins"] += 1
                q = walk(left ^ (1 << i), u | t, m.join(x, states[t]), path + (i,))
                if q:
                    return q

    ans = walk(63, *initial, ()) if possible(63, initial[1][idx]) else None
    possible.cache_clear()
    return ans


def run(times, inputs):
    panel = get("metasearch_pilot", inputs)
    r = panel["result"]
    banks = defaultdict(list)

    def visit(arm, mode, box, digits, start, states, ban, labels, n, idx, mask):
        banks[arm].append(
            (
                (
                    digits,
                    start,
                    {j: states[j] for j in [start, *digits]},
                    ban,
                    labels,
                    n,
                    idx,
                ),
                mask,
            )
        )

    start = perf_counter()
    physical = m.project(visit)
    times["reconstruction_and_oracle"] = perf_counter() - start
    assert physical == panel["projection"]
    pairs = sorted(
        {(i, i + 1) for i in r["normalized"]}
        | {(9, 62), (62, 9), (10, 9), (9, 130), (129, 10), (9, 16), (9, 52)}
    )
    prism = r["wall"]["tie"]["volumes"][0][0]
    results = []
    for arm, group in banks.items():
        rules = ["chart", 9, "last", (9, 10)]
        if arm == "native":
            rules += [p for p in pairs if p not in rules]
        if arm in ("native", "combined", "carriers"):
            rules += [i for i in prism if i not in rules]
        for rule in rules:
            for retained in [False, True] if isinstance(rule, tuple) else [False]:
                key = str((arm, rule, retained))
                rows = []
                for repeat in range(3 if arm == "native" else 1):
                    bill = Counter()
                    stamp = perf_counter()
                    ranks = [try_bank(data, rule, retained, bill) for data, _ in group]
                    times.setdefault(key, []).append(perf_counter() - stamp)
                    for (_, q), i in zip(group, ranks):
                        assert bool(i) == bool(q) and (not i or m.win(q, i))
                        if rule == "chart" and q:
                            assert i == (q & -q).bit_length()
                    rows.append((bill, ranks))
                assert all(q == rows[0] for q in rows)
                if rule == "chart":
                    original = ranks
                if not retained:
                    control = ranks
                assert control == ranks
                results.append(
                    [
                        arm,
                        rule,
                        retained,
                        bill,
                        sum(bool(t) for t in ranks),
                        sum(a != b for a, b in zip(original, ranks)),
                    ]
                )
    # Logical live versions for a common restart. One frozen start and
    # one current state, no trial shares a mutable state with a later one.
    # Repeat once with heap tracing, outside the time samples. Exclude
    # already frozen inputs and compare like-for-like output arrays.
    import tracemalloc

    memory = {}
    for rule, retain in [
        ("chart", False),
        (9, False),
        ("last", False),
        ((9, 10), False),
        ((9, 10), True),
        ((9, 62), True),
    ]:
        bill = Counter()
        tracemalloc.start()
        orders = [try_bank(data, rule, retain, bill) for data, _ in banks["native"]]
        memory[str((rule, retain))] = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        assert all(orders)
    times["native_traced_bytes"] = memory
    sets = [int(x, 16) for x in panel["projection"]["masks"]]
    native = [sets[i] for _, _, i, *_ in panel["projection"]["rows"]]
    from itertools import combinations

    hits = {sum(m.win(q, i) << k for k, q in enumerate(native)) for i in m.WORDS}
    full = (1 << len(native)) - 1
    obligations = []
    for h in sorted(
        {full ^ (a | b) for a in hits for b in hits} - {0},
        key=lambda x: (x.bit_count(), x),
    ):
        if all(v & ~h for v in obligations):
            obligations.append(h)
    assert len(obligations) == 8
    groups = [native.index(x) for x in dict.fromkeys(native)]
    covers = [
        sum(1 << j for j, t in enumerate(obligations) if t >> i & 1) for i in groups
    ]
    panels = [
        [groups[i] for i in g]
        for g in combinations(range(len(groups)), 5)
        if covers[g[0]] | covers[g[1]] | covers[g[2]] | covers[g[3]] | covers[g[4]]
        == 255
    ]
    assert len(panels) == 8
    A, B = r["families"]
    hist = Counter()
    for a, b in [p for i in A for j in B for p in [(i, j), (j, i)]]:
        shared = next(
            k for k, (x, y) in enumerate(zip(m.WORDS[a], m.WORDS[b])) if x != y
        )
        hist[1848 + (6 - shared) * sum(1 - m.win(q, a) for q in native)] += 1
    from ._proposals import proposals, restore

    paid = proposals(banks, try_bank, times)
    restored = restore(banks, prism)
    return dict(
        paid=paid,
        restored=restored,
        obligations=obligations,
        panels=panels,
        buckets=sorted(hist.items()),
        rows=results,
    )
