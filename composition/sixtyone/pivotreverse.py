"""Swap component counts while keeping the LX marked addresses fixed."""

from itertools import permutations, product

from ..sixty.choicesbase import emit
from .pivotrect import family, two


def symmetries():
    P, Q = [[x[:2] for x in group] for group in family(2)]
    p = sum(P, ())
    count = 0
    matching = []
    for order in permutations(Q):
        for flips in product([1, -1], repeat=3):
            dst = sum((x[::f] for x, f in zip(order, flips, strict=True)), ())
            linear = {0: 0}
            for x, y in zip(p, dst, strict=True):
                linear.update({a ^ x: b ^ y ^ dst[0] for a, b in linear.items()})
            if len(set(linear.values())) != 16 or any(
                linear[x] ^ dst[0] != y for x, y in zip(p, dst, strict=True)
            ):
                continue
            assert all(
                linear[x] ^ linear[y] == linear[x ^ y]
                for x, y in product(range(16), repeat=2)
            )
            count += 1
            tr = [
                sum(((linear[1 << i] & y).bit_count() % 2) << i for i in range(4))
                for y in range(16)
            ]
            for shift in range(16):
                back = [tuple(sorted(tr.index(y) ^ shift for y in pair)) for pair in Q]
                if sorted(back) == sorted(P):
                    matching.append([dst, shift, back])
    return [count, matching]


def run():
    return {"exchange": symmetries(), "reversed": two(reverse=True)}


if __name__ == "__main__":
    emit(run)
