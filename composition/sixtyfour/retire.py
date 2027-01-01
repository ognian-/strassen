"""Retiring any signed address on the four newly classified installations."""

import numpy as np

from ..sixtyone.triples import FIRST
from ..sixtythree.integral import triples
from ..sixtythree.survive import ADVANCED, demands, elimination, read, stock
from ..sixtytwo.retire import decoder, scan
from ._write import emit


def run():
    import json
    from pathlib import Path

    panels = json.loads(
        (Path(__file__).parents[2] / "artifacts/campaign64/uneven.json").read_text()
    )["valid"]
    _, items = stock()
    block = np.array(list(map(read, items)), dtype=int)
    out = []
    for stocklist, sets in zip([FIRST, ADVANCED], panels, strict=True):
        for extra in sets:
            base = [w[1:] for w in stocklist] + ["o0123", "o4567"] + extra
            old = np.array(list(map(read, base)), dtype=int)
            h, r = elimination(old, block, 2)
            d, _ = demands(h, 2)
            assert not (d @ h.T % 2).any()
            # Each quadruple has size four. XOR all candidate responses in parallel.
            q = np.flatnonzero(d).reshape(-1) % 80
            responses = np.packbits(r.T, axis=1, bitorder="little")
            meet = np.bitwise_xor.reduce(responses[q.reshape(-1, 4)], axis=1)
            possible = []
            for j in range(72):
                selected = meet[d[:, j] != 0]
                assert len(selected) > 0
                bits = np.unpackbits(
                    np.bitwise_and.reduce(selected, axis=0), bitorder="little"
                )
                names = [items[k] for k in np.flatnonzero(bits[: len(items)])]
                assert base[j] in names
                possible.append([len(selected), [w for w in names if w != base[j]]])
            out.append(
                {
                    "extra": extra,
                    "bad": len(d),
                    "trials": possible,
                    "total": sum(len(p[1]) for p in possible),
                }
            )
    checks = []
    for j, c in enumerate(out):
        for i, (_, words) in enumerate(c["trials"]):
            for word in words:
                h, _ = decoder(ADVANCED, c["extra"] + [word], i)
                fail = triples(list(zip(*h, strict=True)), 3)
                checks.append([j, i, word, fail or scan(h)])
    return {"retired": out, "tests": checks}


if __name__ == "__main__":
    emit(run)
