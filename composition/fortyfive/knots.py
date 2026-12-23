"""Based words, including exchanges of two branches after the shift."""

from itertools import permutations

from ..route_words import commutator, inverse, magnus, reduce_word


def run(times, inputs):
    out = []
    periods = (4, 6, 9)

    def loops(t):
        return [
            commutator((1 + sum(periods[:j]) + t % n,), (30 + j,))
            for j, n in enumerate(periods)
        ]

    A = loops(0)
    for order in permutations(range(3)):
        for t in range(36):
            B = [loops(t)[i] for i in order]
            for stem in [(40,), (40, 41, -40), commutator((40,), (41,))]:

                def based(words):
                    return [stem + q + inverse(stem) for q in words]

                U, V = based(A), based(B)
                exact = reduce_word(inverse(sum(U, ())) + sum(V, ()))
                local = reduce_word(sum((inverse(x) + y for x, y in zip(U, V)), ()))
                assert (local == exact) == (A[:2] == B[:2])
                assert reduce_word(inverse(stem) + exact + stem) == reduce_word(
                    inverse(sum(A, ())) + sum(B, ())
                )
                # Conjugating two words by the same stem preserves the first differing degree.
                out.append(
                    [
                        order,
                        t,
                        stem,
                        exact == local,
                        magnus(exact, 4) == magnus(local, 4),
                        len(exact),
                    ]
                )
    return out
