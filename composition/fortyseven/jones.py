"""Compare projections deleting one coefficient with its box coordinate."""

from ..fortyfive.jones import search


def compare(groups):
    count = 0
    reads = 0
    hits = []
    index = {}
    for i, G in enumerate(groups):
        for j, r in enumerate(G):
            w = r[1:11]
            rows = [r[t : t + 11] for t in range(11, len(r), 11)]
            for h in range(10):
                # Translate to the central slice of the erased coordinate.
                # Column and row incidences give a necessary common signed key.
                key = (
                    tuple(
                        sorted(
                            (b, tuple(sorted(abs(q[m]) for q in rows)))
                            for m, b in enumerate(w)
                            if m != h
                        )
                    ),
                    tuple(
                        sorted(
                            (
                                2 * q[10] + sum(x * y for x, y in zip(w, q)),
                                tuple(
                                    sorted(
                                        abs(a) for k, a in enumerate(q[:10]) if k != h
                                    )
                                ),
                            )
                            for q in rows
                        )
                    ),
                )
                reads += len(r)
                old = index.setdefault(key, [])
                for a, b, c in old:
                    if (a, b) != (i, j):
                        hits.append([[a, b, c], [i, j, h]])
                old.append((i, j, h))
                count += 1
    return dict(count=count, reads=reads, keys=len(index), hits=hits)


def run(times, inputs):
    return search(times, 232, 1400000000, (0, 1, 2, 4, 6, 7), True, compare)
