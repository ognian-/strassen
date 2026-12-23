"""One policy for two hidden loss scenarios with opposite state-specific costs."""

from itertools import product

from ..fortythree.phase import forget, get, observe


def run(times, inputs):
    _, S, loss, _ = get("optics")["phase"][1]
    out = []
    for mask in (1, 2, 3, 7):
        L = [
            [
                loss[(idx + int(j >= 3)) % len(loss)][j % 3][
                    (j // 3) ^ ((mask >> (j % 3)) & 1)
                ]
                for j in range(6)
            ]
            for idx, row in enumerate(loss)
        ]
        for c in (0, 256, 4096):
            bills = [
                forget(L, 256 * S, c * S, False, (0, 1, 2), mode, S, True)[0]
                for mode in (0, 1, 2)
            ]
            assert bills[0][0] >= bills[1][0] >= bills[2][0]
            partitions = []
            for cost, k, q, u, v, h in bills:

                def charge(t):
                    def ask(d, z):
                        return int(z is not None and observe(t, d, z))

                    a, r, sub = [u, v][ask(1, q)]
                    bit = ask(2, r)
                    m = sub[bit]
                    _, cut, answers = next(
                        tail for group, tail in h if (bit, m) in group
                    )
                    z = answers[ask(3, None if cut == -1 else cut)][1]
                    decisions.append(z)
                    return S * (
                        len(h)
                        + 256 * ((q is not None) + (r is not None) + (cut != -1))
                        + c * ((k != a) + (a != m) + (m != z))
                    ) + sum(L[x][s] for x, s in zip([a, m, z], t[1:]))

                decisions = []
                assert cost == max(
                    charge(t)
                    for i in [0, 3]
                    for t in product(range(i, i + 3), repeat=4)
                    if all(x != y for x, y in zip(t, t[1:]))
                )
                partitions.append([decisions.index(z) for z in decisions])
            out.append([mask, c, bills, partitions])
    return out
