"""Reconstruct four erased directions using joint signed row summaries."""

from ..fortyfive.jones import search


def compare(groups):
    from collections import defaultdict
    from itertools import combinations

    columns = defaultdict(list)
    boxes = {}
    hits = []
    distances = []
    for i, G in enumerate(groups):
        for j, r in enumerate(G):
            w = r[1:11]
            rows = [r[t : t + 11] for t in range(11, len(r), 11)]
            sig = [(b, tuple(sorted(abs(q[m]) for q in rows))) for m, b in enumerate(w)]
            boxes[i, j] = w, rows
            for h in combinations(range(10), 4):
                columns[
                    tuple(sorted(t for m, t in enumerate(sig) if m not in h))
                ].append((i, j, h))
    restored = bound = 0
    for g in columns.values():
        if len({(i, j) for i, j, h in g}) <= 1:
            continue
        bound += len(g) * (len(g) - 1) // 2
        table = defaultdict(list)
        for i, j, h in g:
            w, rows = boxes[i, j]
            key = tuple(
                sorted(
                    (
                        2 * q[10] + sum(x * y for x, y in zip(w, q)),
                        tuple(
                            sorted(abs(a) for k, a in enumerate(q[:10]) if k not in h)
                        ),
                    )
                    for q in rows
                )
            )
            restored += 1
            for alt, prior in table.items():
                if alt == key:
                    continue
                h0 = next(k for k, (a, b) in enumerate(zip(key, alt)) if a != b)
                lengths = [
                    q for q, (a, b) in enumerate(zip(key[h0], alt[h0])) if a != b
                ]
                for u in prior:
                    if u[:2] != (i, j):
                        distances.append([u, (i, j, h), h0, lengths[0]])
            for u in table[key]:
                if u[:2] != (i, j):
                    hits.append([u, (i, j, h)])
            table[key].append((i, j, h))
    return {
        "count": 210 * len(boxes),
        "columns": len(columns),
        "restored": restored,
        "bound": bound,
        "hits": hits,
        "first": distances,
    }


def run(times, inputs):
    return search(times, 232, 1400000000, (0, 1, 2, 4, 6, 7), True, compare)
