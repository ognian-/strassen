"""One physical A or B cut between successive windows of a joined experiment."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftyseven.movement import read
from ..sixtytwo import waves_seam as old
from ._write import emit

law = old.law


def persist(base, books, move):
    pre = {i: m for m, i in base}
    post = {
        i: sum(((m >> j) & 1) << k for k, j in enumerate(move)) for i, m in pre.items()
    }
    profiles = {}
    for i, signature in enumerate(zip(*books, strict=True)):
        profiles.setdefault(signature, i)

    def fixed(hidden):
        for n in range(3, 6):
            for h in range(n):
                for a in combinations(pre, h):
                    for b in combinations(post, n - h - 1):
                        tests = [*(pre[i] for i in a), *(post[i] for i in b)]
                        rivals = [
                            (i, j)
                            for i, j in combinations(range(8), 2)
                            if all(not ((z >> i ^ z >> j) & 1) for z in tests)
                        ]
                        for seq, u in profiles.items():

                            def bits(i, seq=seq):
                                return {z >> i & 1 for z in seq}

                            if hidden:
                                hit = all(not bits(i) & bits(j) for i, j in rivals)
                            else:
                                hit = all(
                                    (z >> i ^ z >> j) & 1
                                    for i, j in rivals
                                    for z in seq
                                )
                            if hit:
                                return [n, a, u, b, rivals]
        raise AssertionError

    # Physical adaptive continuation. The product at each later question is
    # the one delivered by the cut, with no free reversal.
    logs = []
    for j, row in enumerate(books, 1):
        long = j >= 3
        prices = []
        for i in range(8):
            first = bool(pre[0] >> i & 1)
            g = move[i] if first else i
            second = (
                bool(pre[38] >> g & 1) if long or not first else bool(row[38] >> i & 1)
            )
            last = bool(pre[121 if second else 1] >> g & 1)
            prices.append([int(first), int(second), int(last), 3 + int(first and long)])
        assert len({tuple(p[:3]) for p in prices}) == 8
        logs.append([j, prices])
    return {
        "signatures": len(profiles),
        "timeline": logs,
        "forever": fixed(True),
        "after": fixed(False),
    }


def run():
    frames = old.e.frames()[:8]
    sets = []
    for g in frames:
        a = {x: law.alphas(x, g)[0] for x in law.BITS}
        sets.append([tuple(a[b] for b in law.bitkeys(h)) for h in law.STATES])
    archive = read("waves_exact", 61)["groups"][0]
    words = law.family(8)
    tags = {
        p: old.check(p, words[0])[0] for frame in sets for row in frame for p in row
    }
    for p, v in tags.items():
        assert v in {"E", "T"} and old.check(p, words[1])[0] == v
    for g in range(8):
        assert [
            "".join(str(int(tags[a] == "E")) for a in word) for word in sets[g]
        ] == archive[g]["codes"]
    cuts = read("waves_product", 62)["cuts"]
    records = {}
    labels = []
    books = []
    good = set()
    arcs = set()
    by = Counter()
    for name, move in zip("IAB", [list(range(8)), *cuts], strict=True):
        for j in [6] if name == "I" else range(1, 6):
            catalog = {}
            raw = []
            for i in range(243):
                m = 0
                for a, b in enumerate(move):
                    w = sets[a][i][:j] + sets[b][i][j:]
                    if any(tags[p] == "E" for p in w):
                        m |= 1 << a
                    else:
                        good.update(w)
                        arcs.update(zip(w, w[1:] + w[:1], strict=True))
                if m not in (0, 255):
                    catalog.setdefault(m, i)
                    records.setdefault(m, [name, j, i])
                by[name, j, m] += 1
                raw.append(m)
            if name == "B":
                books.append(raw)
            rows = sorted(catalog.items())
            classes = sorted({tuple((m >> g) & 1 for m in catalog) for g in range(8)})
            labels.append([name, j, len(classes), rows])
    trap = old.trap(words, good, arcs)
    assert trap

    def fixed(menu):
        for n in range(3, 8):
            for probes in combinations(menu, n):
                if len({tuple((q >> g) & 1 for q in probes) for g in range(8)}) == 8:
                    return [records[q] for q in probes]
        return []

    def path(menu):
        @cache
        def win(pool):
            if pool.bit_count() == 1:
                return [(0, 0, pool.bit_length() - 1)]
            grid = {}
            for q in menu:
                if pool & q in (0, pool):
                    continue
                for n, t, a in win(pool & q):
                    for l, u, b in win(pool & ~q):
                        tag = (max(n, l) + 1, max(t, u) + int(records[q][0] != "I"))
                        grid.setdefault(tag, [records[q], a, b])
            return [
                (n, t, v)
                for (n, t), v in grid.items()
                if not any(j <= n and k <= t and (n, t) != (j, k) for j, k in grid)
            ]

        return win(255)

    single = [m for m, x in records.items() if x[0] == "I"]
    first = [m for m, x in records.items() if x[0] != "B"]
    assert len(single) == 6 and not path(single)
    return {
        "words": words,
        "labels": labels,
        "trap": trap,
        "edges": len(arcs),
        "old": single,
        "without_B": path(first),
        "full": path(records),
        "fixed": fixed(records),
        "pair": [x for m, x in records.items() if bool(m & 4) != bool(m & 64)][:4],
        "pools": len(tags),
        "joins": sum(by.values()),
        "persistent": persist(labels[0][3], books, cuts[1]),
    }


if __name__ == "__main__":
    emit(run)
