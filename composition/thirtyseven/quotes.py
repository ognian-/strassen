"""Both service orders with adaptive stopping on noisy equality replies."""

from .common import past
from functools import cache


def run(times, inputs):
    result = []
    for i, first, second, rate, late, *rest in past(35, "quotes"):
        controls = []
        for A, B in [(first, second), (second, first)]:
            costs = []
            for marker in sorted(set(A)):
                for fee in (0, 1, 2, 3):

                    @cache
                    def play(U, d):
                        fixed = max(A[j] + B[j] for j, e in U)
                        switch = max(A[j] for j, e in U) + rate
                        stop = min(fixed, switch)
                        if d == 3:
                            return stop, ()
                        V = [
                            tuple(
                                (j, e + int((A[j] == marker) != y))
                                for j, e in U
                                if e + int((A[j] == marker) != y) <= 1
                            )
                            for y in [0, 1]
                        ]
                        if not all(V):
                            return stop, ()
                        answers = tuple(play(v, d + 1) for v in V)
                        return min(
                            (stop, ()),
                            ((fee if d else 0) + max(v for v, t in answers), answers),
                        )

                    # Initial equality is included. Each further observation
                    # carries its own fee on that transcript.
                    root = tuple((j, 0) for j in range(len(A)))
                    v, tree = play(root, 0)
                    assert v <= max(a + b for a, b in zip(A, B))
                    costs.append([marker, fee, v, tree])
            controls.append(
                [min(t[2] for t in costs if t[1] == fee) for fee in range(4)]
            )
        result.append([i, late, controls])
    return result
