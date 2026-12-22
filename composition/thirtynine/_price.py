"""Exact adaptive costs by bit-parallel weighted counting."""

from functools import cache


def pricing(A, W):
    weights = [
        sum((W[x] >> j & 1) << i for i, x in enumerate(A))
        for j in range(max(W.values()).bit_length())
    ]
    full = (1 << len(A)) - 1

    @cache
    def column(k):
        return sum((x >> k & 1) << i for i, x in enumerate(A))

    def quote(mask, bits):
        choices = [(j, column(j)) for j in bits]

        @cache
        def go(H):
            if H & mask in (0, H):
                return (0, None)
            fee = sum((H & m).bit_count() << j for j, m in enumerate(weights))
            return min(
                (fee + go(H & v)[0] + go(H & ~v)[0], k)
                for k, v in choices
                if H & v not in (0, H)
            )

        return go(full)

    return quote
