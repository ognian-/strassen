"""Cross-check every 13-term projection and its entire lift rank histogram."""

import json
from pathlib import Path

from _records import R

from composition.fortyfour.lift import reduce_matrix
from composition.twentyeight.double import tensor

P = Path(__file__).parent
rows = json.loads((R / "large.json").read_text())
original = json.loads(Path("artifacts/campaign43/eleventh.json").read_text())["walks"]

profiles = {}
for key, family in rows["short"].items():
    i = int(key)
    assert i in (12, 19)
    v = 16

    def project(a):
        return a ^ v if a & v else a

    inp = original[i][2]
    projected = tensor([[project(a), b, c] for a, b, c in inp if project(a)])
    histograms = []
    for z in family:
        assert len(z) == 13
        parts = [(t & 511, (t >> 9) & 511, (t >> 18) & 511) for t in z]
        assert all(not a & v for a, b, c in parts)
        assert tensor(parts) == projected
        target = [0] * 9
        for a, b, c in inp:
            if a & v:
                for j in range(9):
                    if b >> j & 1:
                        target[j] ^= c
        flips = [[c if b >> j & 1 else 0 for j in range(9)] for a, b, c in parts]
        counts = [0] * 10
        for k in range(1 << 13):
            if k:
                change = flips[(k & -k).bit_length() - 1]
                target = [x ^ y for x, y in zip(target, change)]
            counts[len(reduce_matrix(target))] += 1
        assert counts[:2] == [0, 0]
        histograms.append(counts)
    profiles[i] = histograms
print(json.dumps(profiles))
