import json
from pathlib import Path
from unittest import TestCase

D = json.loads(
    (Path(__file__).parent / "artifacts/campaign59/spiralreturns.json").read_text()
)


class ReturnsTests(TestCase):
    def test_paid(self):
        for n, t, p, c, k, d, h in D["paid"]:
            self.assertEqual(sum(r[1] for r in h[0]), sum(r[1] for r in h[1]))
            self.assertEqual(d["1"][0], 0)
            self.assertGreater(c, 0)
            self.assertEqual(d[str(k[1])][1], 4)

    def test_six(self):
        self.assertEqual([x[0] for x in D["home"][-2][-3:]], [18, 15, 12])

    def test_ten(self):
        for w, edges in D["gap"]["witness"]:
            for z, (i, j, s) in zip(w[1:], edges, strict=True):
                self.assertEqual(z, w[i] + s * w[j])

    def test_orders(self):
        from collections import Counter

        for size in (7, 8):
            panels = []
            for n, _, _, _, _, _, h in D["paid"]:
                if n != size:
                    continue
                for a in h:
                    panels.extend(
                        [a, [([j + 1 - z for j, z in enumerate(u)], c) for u, c in a]]
                    )

            def view(a, m):
                g = Counter()
                for u, v in a:
                    g[tuple(t for j, t in enumerate(u) if m >> j & 1)] += v
                return tuple(sorted(g.items()))

            self.assertEqual(
                [len({view(a, m) for a in panels}) for m in range(1, 8)],
                [2, 6, 6, 2, 4, 6, 8],
            )
            self.assertEqual(
                len(
                    {(view(a, 2), view(panels[i ^ 4], 2)) for i, a in enumerate(panels)}
                ),
                8,
            )
            for a in panels:
                self.assertEqual({u[1] for u, _ in a}, {0, 1, 2})
