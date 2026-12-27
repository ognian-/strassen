"""Survival of all 146-bit pilot directory identities under one append."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import prod
from time import perf_counter

from ..liv_pilot.bytebook import N, best_rows, canonical, decode, gamma, pack, pieces
from ._bookupdate import Group, column_masks, failures, greedy, maximal_count
from ._compass import book


def receipt(groups, patch):
    codes = {}
    for C in groups:
        z = patch.get(C.sites[0], C.plans[0])
        codes.update(C.lengths(z))
    assert sum(1 << (14 - b) for b in codes.values()) == 12418
    return canonical(codes)


def stream(code, x):
    prices, winners = best_rows(code)

    def word(y):
        if prices[y] == 17:
            return "0" + format(y, "016b")
        k = min(winners[y], key=lambda v: (abs(v - y), v))
        return "1" + code[k] + gamma(y - k)

    old = "".join(map(word, range(N)))
    assert len(old) == sum(prices)
    file = pack(old)
    added = word(x)
    assert len(added) == prices[x]
    boundary, carry = divmod(len(old), 8)
    last = format(file[boundary], "08b")[:carry] if carry else ""
    updated = file[:boundary] + pack(last + added)
    assert updated == pack(old + added)
    target = b"".join(y.to_bytes(2) for y in range(N))
    assert decode(file, N, code) == target
    assert decode(updated, N + 1, code) == target + x.to_bytes(2)
    return {
        "word": x,
        "append": added,
        "bits_before": len(old),
        "bits_after": len(old) + len(added),
        "bytes_before": len(file),
        "bytes_after": len(updated),
        "digest": [sha256(b).hexdigest() for b in (file, updated)],
        "boundary": [boundary, file[boundary:].hex(), updated[boundary:].hex()],
    }


def add_counts(a, b):
    c = Counter()
    for i, w in a.items():
        for j, t in b.items():
            c[i + j] += w * t
    return c


def conflicts(cols):
    pairs = triples = 0
    pair = triple = None
    for i, j in combinations(cols, 2):
        if not (cols[i] & cols[j]):
            pairs += 1
            if pair is None:
                pair = [i, j]
    for i, j, k in combinations(cols, 3):
        a, b, c = cols[i], cols[j], cols[k]
        if a & b and b & c and c & a and not (a & b & c):
            triples += 1
            if triple is None:
                triple = [i, j, k]
    return pairs, triples, pair, triple


def summarize(groups, domain, impossible, total):
    partial = {}
    placements = {}
    maximal = Counter()
    histogram = Counter({0: 1})
    n_pairs = n_triples = 0
    first_pair = first_triple = None
    for C in groups:
        if len(C.plans) == 1:
            maximal[1] += 1
            continue
        mask = C.active if domain == "active" else -1
        miss = [C.obligations(z) & mask for z in C.plans]
        # Distinct centres selected in a symmetric difference witness
        # different old-optimum status on an active request.
        assert len(set(miss)) == len(miss)
        cols = {C.start + x: v for x, v in column_masks(miss).items()}
        assert all(cols.values())
        maximal[maximal_count(cols, miss)] += 1
        for x, v in cols.items():
            partial[x] = total // len(miss) * v.bit_count()
        histogram = add_counts(histogram, Counter(z.bit_count() for z in miss))
        pairs, triples, pair, triple = conflicts(cols)
        n_pairs += pairs
        n_triples += triples
        first_pair = first_pair or pair
        first_triple = first_triple or triple
        placements[C.sites[0]] = [C.plans[i] for i in greedy(C, miss)]
        if C.sites[0] == 2:
            clique = [4, 7, 10, 13, 29, 30]
            assert all(cols[i] & cols[j] == 0 for i, j in combinations(clique, 2))
    n = sum(len(C.sites) for C in groups) if domain == "active" else N
    assert not set(partial).intersection(impossible)
    assert max(map(len, placements.values())) == 6 == len(clique)
    assert sum(histogram.values()) == total
    assert sum(k * w for k, w in histogram.items()) == sum(
        total - v for v in partial.values()
    )
    simultaneous = prod(k**v for k, v in maximal.items())
    return {
        "unanimous": n - len(partial) - len(impossible),
        "none": len(impossible),
        "partial": partial,
        "patterns": total,
        "misses_including_unserviceable": {
            k + len(impossible): w for k, w in sorted(histogram.items())
        },
        "pairs": [n_pairs, first_pair],
        "minimal_triples": [n_triples, first_triple],
        "maximal_local_counts": dict(sorted(maximal.items())),
        "maximal_simultaneous": [simultaneous, (simultaneous - 1).bit_length()],
        "clique": clique,
        "sizes_found": dict(sorted(Counter(map(len, placements.values())).items())),
        "menu": {
            C.sites[0]: [C.coordinates(z) for z in placements[C.sites[0]]]
            for C in groups
            if C.sites[0] in placements
        },
    }, placements


def run(times, inputs):
    begin = perf_counter()
    active = [x for x, _ in book() if x < N]
    groups = [Group.make(C) for C in pieces(active)]
    total = prod(len(C.plans) for C in groups)
    score = sum(C.score for C in groups)
    load = sum(C.load for C in groups)
    gain = (score + 5 * load) // 6
    bits = 17 * N - gain
    assert (score, load, total) == (
        29512,
        12418,
        52907793607425320455539393943162667296358400,
    )
    assert (bits + 14 + 7) // 8 == (bits + 17 + 7) // 8
    hard = failures(groups)
    forced = {
        x: C for C in groups for x in C.coordinates(C.active & ~(C.short | C.long))
    }
    assert set(forced) == set(hard)
    needs_compensation = [x for x, C in forced.items() if 0 not in C.frontier(x)]
    for x in forced:
        assert len(hard[x]) == 1 + (x in needs_compensation)
    result = {
        "active_words": len(active),
        "optimum": [score, load, gain, total, (total - 1).bit_length(), bits],
        "local_counts": dict(sorted(Counter(len(C.plans) for C in groups).items())),
        "nonlocal": needs_compensation,
        "changes": {
            x: {
                C.sites[0]: C.coordinates(p[C.sites[0]])
                for C in groups
                if C.sites[0] in p
            }
            for x, p in hard.items()
        },
    }
    for domain in ("active", "all"):
        result[domain], slots = summarize(groups, domain, hard, total)
    times["optimization"] = perf_counter() - begin
    start = perf_counter()
    receipts = []
    for i in range(6):
        p = {key: L[i % len(L)] for key, L in slots.items()}
        # Every menu member must answer a distinct member of the clique.
        excluded = groups[0].coordinates(groups[0].obligations(p[2]))
        chosen = next(x for x in result["all"]["clique"] if x not in excluded)
        r = stream(receipt(groups, p), chosen)
        assert r["bits_before"] == bits and r["bits_after"] == bits + (
            15 if chosen < 29 else 14
        )
        receipts.append(r)
    assert sorted(r["word"] for r in receipts) == result["all"]["clique"]
    x = min(hard)
    old = stream(receipt(groups, {}), x)
    new = stream(receipt(groups, hard[x]), x)
    assert old["bits_before"] == bits and new["bits_before"] == bits + 1
    assert old["bits_after"] == new["bits_after"] + 1 == bits + 16
    result.update(menu_files=receipts, no_survivor=[old, new])
    times["actual_files"] = perf_counter() - start
    return result
