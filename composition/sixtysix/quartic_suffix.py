"""LXVI. Explicit signed extensions after affine propagation."""

from itertools import product

from ..sixtyfive.quartic import PANEL, balanced
from ._write import emit
from .quartic import bit, demands

CASES = [[23, 57, 92, 101], [30, 43, 77, 120], [57, 85, 108, 120], [60, 85, 90, 99]]


def signs(cases):
    req = demands(PANEL, 1)
    result = []
    for cc in cases:
        choices = []
        for i, c in enumerate(cc):
            rows = []
            for h in range(128):
                if all(
                    bit(t, u, c, h) == v
                    for t, _, ds in req
                    if balanced(t, c) and sum(balanced(t, x) for x in cc) == 1
                    for u, v in ds
                ):
                    rows.append(h)
            choices.append(rows)
        rr = [(t, u, v) for t, _, ds in req for u, v in ds]
        mask = (1 << len(rr)) - 1
        covered = [
            [
                (
                    h,
                    sum(
                        1 << j
                        for j, (t, u, v) in enumerate(rr)
                        if balanced(t, c) and bit(t, u, c, h) == v
                    ),
                )
                for h in hs
            ]
            for c, hs in zip(cc, choices)
        ]
        # Index the settings of the last two by covered obligations.
        later = [(j, k, r | s) for (j, r), (k, s) in product(*covered[2:])]
        # Replicate a right-side pattern over every left index, and
        # fill the whole block for any successful left-side pattern.
        rows = []
        m = len(covered[3])
        block = (1 << m) - 1
        repeat = ((1 << len(later)) - 1) // block
        for a in range(len(rr)):
            right = sum(1 << d for d, (_, v) in enumerate(covered[3]) if v >> a & 1)
            left = sum(
                block << (m * d) for d, (_, v) in enumerate(covered[2]) if v >> a & 1
            )
            rows.append(left | right * repeat)
        count = 0
        examples = []
        for (i, p), (b, q) in product(*covered[:2]):
            rest = mask & ~(p | q)
            opts = (1 << len(later)) - 1
            while rest and opts:
                bit0 = rest & -rest
                opts &= rows[bit0.bit_length() - 1]
                rest ^= bit0
            count += opts.bit_count()
            while opts and len(examples) < 8:
                bit0 = opts & -opts
                j, k, _ = later[bit0.bit_length() - 1]
                examples.append([i, b, j, k])
                opts ^= bit0
        result.append([cc, list(map(len, choices)), count, examples])
    return result


def run():
    return {"candidates": signs(CASES)}


if __name__ == "__main__":
    emit(run)
