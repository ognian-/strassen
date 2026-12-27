"""Reissue all eight physical requests from signed words, before reading suffix answers."""

from collections import Counter
from functools import cache
from itertools import combinations, pairwise
from struct import pack

from ..fiftyfour.shearphase import literal, transport
from ..fortyfive.exchange import e
from ..fortyseven.common import get, past
from .jetgates import kind

REQUIRES = ("predecessors", "jetgates")


def labels(meta):
    coords = {
        tuple(row): j for j, row in enumerate(past(54, "shearphase")["coordinates"][0])
    }
    packed = int.from_bytes(bytes.fromhex(meta["packed"]), "little")

    @cache
    def predict(word):
        raw = []
        exact = []
        identities = []
        for i in range(1, 9):
            x, y = divmod(i, 3)
            decoded = []
            for g in word:
                q, x, y = transport((None, x, y), g)
                if q:
                    decoded.append(q)
            f, a, b, z, _, _ = literal(decoded)
            assert a + b == len(decoded)
            l = 3 * x + y
            j = coords[f, a, b, z]
            t = (packed >> (7 * j)) & 127
            dist = meta["dictionary"][t][kind(l)]
            raw.append(6 - a - b)
            exc = b == 6 or (b == 5 and a == 0 and kind(l) == 2)
            assert dist == 28 - a - b + 14 * int(exc)
            exact.append(dist - 22)
            identities.append(8 * j + l - 1)
        return tuple(raw), tuple(exact), tuple(identities)

    return predict


def prefixes(case):
    g = e.graph(tuple(case))
    dest = case[-1]
    root = g["root"]
    edges = [{} for _ in range(429)]
    for i, j, fees in e.edges(tuple(case)):
        assert fees[1] == 1
        edges[i][j] = g["labels"][i, j][case[2]]
    assert all(len(q) == 6 and list(q) == sorted(q) for q in edges)

    # The complete native workload includes prefixes marked expensive
    # after a disabled arc. Keep their scans even though they cannot win.
    def walk(last, node, level, key, word):
        if level == 0:
            yield key, word
            return
        for j in edges[node]:
            if j == last:
                continue
            if (
                key == root + 429
                or key == dest
                or (key < 429 and j == root)
                or j not in edges[key % 429]
            ):
                after, s = key, word
            else:
                after = j + 429 * int(key >= 429 or j == dest)
                s = (*word, edges[key % 429][j])
            yield from walk(node, j, level - 1, after, s)

    return walk(None, root, 6, root, ())


def addresses(records):
    # All obligations between a profitable and an unprofitable installation.
    # An external address can separate several of them simultaneously.
    import numpy as np

    keys = np.array([np.frombuffer(w, dtype="<u4") for w, _, _ in records])
    assert int(keys.max()) < 1 << 24
    signs = []
    for _, _, gains in records:
        x, y = (h - m for m, h, c in gains)
        assert x * y > 0
        signs.append(int(x > 0))
    pairs = [(i, j) for i, a in enumerate(signs) for j, b in enumerate(signs) if a < b]
    assert len(pairs) == 96
    marks = np.array([keys[i] != keys[j] for i, j in pairs])

    def maximal(matrix):
        bits = np.packbits(matrix.T, axis=1, bitorder="little")
        covers = {}
        for i, b in enumerate(bits):
            covers.setdefault(int.from_bytes(b, "little"), []).append(i)
        masks = []
        for m in sorted(covers, key=int.bit_count, reverse=True):
            if not any((m & k) == m for k in masks):
                masks.append(m)
        full = (1 << len(pairs)) - 1
        holes = next(
            (i, j)
            for i, j in combinations(range(len(pairs)), 2)
            if all(not ((v >> i) & (v >> j) & 1) for v in masks)
        )
        # Two disjoint obligations force at least three reads apiece
        # under an arbitrary corrupted response. Realise all six reads
        # on different prefixes, even when individual addresses are sold.
        choices = max(
            ((x, y) for x, y in combinations(masks, 2) if x | y == full),
            key=lambda p: min(len(covers[q]) for q in p),
        )
        selected = []
        width = 8 if len(matrix[0]) == len(keys[0]) else 1
        for color in choices:
            used = 0
            for addr in covers[color]:
                if all(addr // width != v // width for v in selected):
                    selected.append(addr)
                    used += 1
                if used == 3:
                    break
            assert used == 3
        assert min(map(int, matrix[:, selected].sum(axis=1))) >= 3
        targets = [pairs[k] for k in holes]
        assert not np.any(matrix[holes[0]] & matrix[holes[1]])
        return [
            len(covers),
            [[m.bit_count(), len(covers[m])] for m in masks],
            targets,
            selected,
        ]

    per_key = maximal(marks)
    per_path = maximal(marks.reshape(len(pairs), -1, 8).any(axis=2))
    codebook = keys[:, per_key[-1]].tolist()
    return {
        "keys": per_key,
        "paths": per_path,
        "codes": [
            [case, b, x]
            for (_, case, _), b, x in zip(records, signs, codebook, strict=True)
        ],
    }


def price(records):
    # Partition by the complete sequence of node + moving-state keys
    # seen so far. Lexicographically adjacent records suffice to recover
    # the exact cuts where the partition changes.
    rows = sorted(records)
    size = len(rows[0][0]) // 4
    cuts = {0, 512, size}
    for (x, *_), (y, *_) in pairwise(rows):
        if x == y:
            continue
        lo, hi = 0, size
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if x[: 4 * mid] == y[: 4 * mid]:
                lo = mid
            else:
                hi = mid
        cuts.add(hi)
    output = []
    for k in sorted(cuts):
        groups = {}
        for word, key, gains in rows:
            groups.setdefault(word[: 4 * k], []).append((key, gains))
        bill = []
        for cap in range(2):
            samples = [[g[cap] for _, g in entries] for entries in groups.values()]
            terms = []
            for setup in (0, 1):
                positive = negative = ambiguous = penalty = largest = 0
                for a in samples:
                    delta = [h - m - setup * c for m, h, c in a]
                    y = sum(x for x in delta if x > 0)
                    z = sum(-x for x in delta if x < 0)
                    positive += y
                    negative += z
                    ambiguous += int(y > 0 and z > 0)
                    penalty += min(y, z)
                    largest = max(largest, min(max(delta), -min(delta)))
                terms.append([positive, negative, ambiguous, penalty, largest])
            bill.append(terms)
        output.append([k, len(groups), bill])
    return {
        "size": size,
        "addresses": addresses(records),
        "changes": output,
        "terminal": [entries for entries in groups.values()],
    }


def run(times, inputs):
    predict = labels(get("jetgates", inputs))
    groups = [{} for _ in range(4)]
    result = []
    groups_by_size = {3750: [], 15000: []}
    for case, h, lanes in get("predecessors", inputs):
        X = [[], []]
        for j, (key, word) in enumerate(prefixes(case)):
            X[int(j % 5 != 0)].append((key, predict(word)))
        checks = []
        for (n, first, selection, *slots, bill), records in zip(lanes, X, strict=True):
            assert len(records) == n
            keys = records[:64]
            count = sum(v[0].count(0) for _, v in keys)
            corrected = sum(v[1].count(0) for _, v in keys)
            assert first == count and selection == int(count <= 128)
            signatures = [
                count,
                corrected,
                tuple(v[1] for _, v in keys),
                tuple((k, v[2]) for k, v in keys),
            ]
            idcodes = [
                index.setdefault((n, sig), len(index))
                for index, sig in zip(groups, signatures, strict=True)
            ]
            raw = Counter(t for _, v in records for t in v[0])
            exact = Counter(t for _, v in records for t in v[1])
            for i in range(h - 22):
                assert bill[1][i][0] == sum(exact[j] for j in range(i + 1))
                assert bill[2][i][0] == sum(raw[j] for j in range(i + 1))
            wire = b"".join(
                pack("<8I", *(16464 * k + u for u in v[2])) for k, v in records
            )
            paid = [
                [sum(x[3] for x in log), sum(x[4] for x in log), cap]
                for log, cap in zip(bill[3:], slots, strict=True)
            ]
            groups_by_size[n].append((wire, case, paid))
            checks.append(
                [
                    n,
                    count,
                    corrected,
                    idcodes,
                    sorted(raw.items()),
                    sorted(exact.items()),
                ]
            )
        result.append([case, h, checks])
    return {
        "signatures": list(map(len, groups)),
        "lanes": result,
        "contexts": [price(G) for G in groups_by_size.values()],
    }
