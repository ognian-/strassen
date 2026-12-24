"""Both service orders with adaptive stopping on noisy equality replies."""

from functools import cache

from ..fortyone.common import past


def run(
    times, inputs, grouped=False, perturb=True, offset=0, *, only=None, examples=None
):
    result = []
    for i, A0, B0, rate, *rest in (
        past(35, "quotes")[offset :: 8 if perturb else 1]
        if examples is None
        else examples
    ):
        if only is not None and i != only:
            continue
        first = [x + (k % 2) for k, x in enumerate(A0)]
        second = [x + int(k % 3 == 0) for k, x in enumerate(B0)]
        if not perturb:
            first, second = A0, B0
        controls = []
        for A, B in [(first, second), (second, first)]:
            ordinary = min(max(a + b for a, b in zip(A, B)), max(A) + rate)

            rows = []
            for fee in range(4):

                def offer(marker, rent, policy):
                    @cache
                    def play(U, d, disagree, current, reply=0):
                        fixed = max(A[j] + B[j] for j, e in U)
                        switch = max(A[j] for j, e in U) + rate
                        stop = min(fixed, switch)
                        if disagree and rent is not None:
                            reverse = max(B[j] for j, e in U) + rate + rent
                            if policy < 0:
                                stop = min(stop, reverse)
                            elif policy >> (2 * (d - 2) + reply) & 1:
                                stop = reverse
                        if d == 3:
                            return stop

                        def try_marker(m):
                            V = [
                                tuple(
                                    (j, e + int((A[j] == m) != y))
                                    for j, e in U
                                    if e + int((A[j] == m) != y) <= 1
                                )
                                for y in (0, 1)
                            ]
                            if not all(V):
                                return stop
                            return (fee if d else 0) + max(
                                play(
                                    v,
                                    d + 1,
                                    disagree or (d >= 1 and all(e for j, e in v)),
                                    m,
                                    y,
                                )
                                for y, v in enumerate(V)
                            )

                        return min(
                            stop,
                            min(
                                try_marker(m)
                                for m in (sorted(set(A)) if d else [current])
                            ),
                        )

                    return play(tuple((j, 0) for j in range(len(A))), 0, False, marker)

                rows.append(
                    [
                        [
                            min((offer(m, r, policy), m) for m in sorted(set(A)))
                            for policy in [-1, *range(16)]
                        ]
                        for r in range(4)
                    ]
                )
            controls.append([ordinary, rows])
        for fee in range(4):
            for r in range(4):
                a, b = [t[1][fee][r] for t in controls]
                joint = [a[h][0] + b[h][0] for h in range(17)]
                old = min(joint[k + 1] for k in (0, 3, 12, 15))
                exception = min(
                    (a[1 + k][0] + b[1 + other][0], k, other)
                    for k in range(16)
                    for other in range(16)
                    if (k ^ other).bit_count() <= 1
                )
                result.append(
                    [i, fee, r, old, exception[0], a, b]
                    if grouped
                    else [i, fee, r, joint[0], old, min(joint[1:]), exception]
                )
    return result
