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
            exact = reduce_word(inverse(sum(A, ())) + sum(B, ()))
            local = reduce_word(sum((inverse(x) + y for x, y in zip(A, B)), ()))
            assert (local == exact) == (A[:2] == B[:2])
            assert reduce_word(sum(A, ()) + exact) == reduce_word(sum(B, ()))
            out.append([order, t, exact == local, magnus(exact, 4) == magnus(local, 4)])
    return out
