"""One common signed permutation for the complete box."""

from collections import Counter

from ..fortyfive.jones import search


def compare(sets):
    # Reflect z at width w. Coefficient signs and the affine constant
    # change, but the absolute column and row multisets are preserved.
    def key(r):
        w = r[1:11]
        rows = [r[i : i + 11] for i in range(11, len(r), 11)]
        assert all(len(q) == 11 for q in rows)
        return tuple(
            sorted((v, tuple(sorted(abs(q[i]) for q in rows))) for i, v in enumerate(w))
        ), tuple(
            sorted(
                (
                    2 * q[10] + sum(x * y for x, y in zip(w, q)),
                    tuple(sorted(map(abs, q[:10]))),
                )
                for q in rows
            )
        )

    H = Counter(key(r) for g in sets for r in g)
    return dict(
        sizes=list(map(len, sets)),
        keys=len(H),
        collisions=sum(n * (n - 1) // 2 for n in H.values()),
        reads=sum(len(r) for g in sets for r in g),
    )


def run(times, inputs):
    return search(times, 232, 1400000000, (0, 1, 2, 4, 6, 7), True, compare)
