import json
import unittest
from pathlib import Path

import numpy as np

from composition.fiftysix.wavearcs import components


class TestArcs(unittest.TestCase):
    def test_projections(self):
        rng = np.random.default_rng(34)
        x, z = rng.normal(size=(2, 88))
        ok = np.arange(len(x)) % 2 == 1
        parts = components(x, z, ok)
        arc = np.arange(len(x)) // 11
        for i, sides in enumerate((arc * 0, arc % 2, arc)):
            p = np.stack((x, z)).copy()
            for s in np.unique(sides):
                v = (sides == s) & ok
                p[:, v] -= p[:, v].mean(axis=1, keepdims=True)
            np.testing.assert_allclose(
                p[:, ok] @ p[:, ok].T, parts[i + 1 :].sum(axis=0), atol=1e-11
            )

    def test_overlap(self):
        def read(name):
            return json.loads(
                Path("artifacts/campaign56/" + name + ".json").read_text()
            )

        old = read("waveblind")["results"]
        for k, r in read("wavearcs").items():
            for c, t in r.items():
                for name, row in (
                    ("cumulative", 0),
                    ("within", 2),
                    ("prime", 0),
                    ("odd", 2),
                ):
                    cases = [old[k][c][name + "/" + s]["primary"] for s in "AB"]
                    p = sum(v[0] * v[-1][0] for v in cases) / sum(v[0] for v in cases)
                    self.assertAlmostEqual(
                        t["cumulative" if name == "within" else name][row][-1],
                        p,
                        delta=1e-10,
                    )
