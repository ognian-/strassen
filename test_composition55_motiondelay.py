"""Direct tests of immediate-output certificates including the repeating source."""

import json
from unittest import TestCase

import numpy as np

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import motiondelay as m
from composition.liv_pilot.frames import VALUES


def cheapest(mode, word, state, end=lambda s: 0):
    states = {state: 0}
    for x in word:
        after = {}
        for s, y in states.items():
            for j in range(10):
                charge = (
                    9
                    if j == 0
                    else 6 - 3 * (j == s[1]) + 2 * abs(x - VALUES[j - 1]).bit_length()
                )
                t = m.change(mode, s, j)
                after[t] = min(after.get(t, 10**9), y + charge)
        states = after
    return min(u + end(s) for s, u in states.items())


class Immediate(TestCase):
    def test_policies(self):
        for mode in [m.G, m.L]:
            _, N, C = m.autom(mode)
            W, T, fee = m.policy(mode, N, C)
            for a, P in enumerate(W):
                for x in range(256):
                    if x >= 55:
                        # Literal preserves both the online state and the certificate.
                        self.assertGreaterEqual(C[x, :, 1:].min(), 15)
                        self.assertTrue(np.all(P[:, 0] - P.min(axis=1) <= 2 + fee))
                        continue
                    u, v = T[a][x].T
                    nxt = np.stack([W[N[a, j]][k] for j, k in zip(u, v, strict=True)])
                    f = nxt[:, N] + C[x, a, u, None, None] - C[x]
                    self.assertTrue(np.all(f <= P[:, :, None] + 2))
                    self.assertTrue(
                        np.all(f[:, 0, :] <= P.min(axis=1)[:, None] + 2 + fee)
                    )

    def test_lower(self):
        _, N, C = m.autom(m.G)
        H, X = m.subgame(C, N, 2, 1, 1)
        for a, b in np.ndindex(X.shape):
            x = X[a, b]
            for i, extra in ((a, 0), (0, 1)):
                for j, u in enumerate(N[i]):
                    cost = C[x, i, j] + extra
                    self.assertTrue(
                        any(
                            cost - C[x, b, k] + H[u, y] >= H[a, b] + 2
                            for k, y in enumerate(N[b])
                        )
                    )

    def test_cycle(self):
        data = json.loads((ARCHIVE / "motiondelay.json").read_text())["square"][
            "periodic"
        ]
        a = data["start"]
        path = data["bytes_and_actions"]
        for n in range(1, 21):
            loop = path[:a] + n * path[a:]
            src = bytes(t[0] for t in loop)
            self.assertEqual(src, bytes([18, 1] + [7, 18, 1] * n))
            actual = []
            for j in [1, 2]:
                encoded, bits = m.emit(m.G, src, [t[j] for t in loop])
                self.assertEqual(m.decode(encoded), src)
                actual.append(sum(bits))
            self.assertEqual(actual, [16 + 22 * n, 13 + 16 * n])
            self.assertEqual(actual[1], cheapest(m.G, src, m.START))

    def test_bias_and_restarts(self):
        data = json.loads((ARCHIVE / "motiondelay.json").read_text())

        def end(s):
            return 19 - 3 * (s[1] == 4)

        for s in data["square"]["states"]:
            s = tuple(s)
            self.assertEqual(cheapest(m.G, (7, 18, 1), s), end(s))
            self.assertEqual(cheapest(m.G, (7, 18, 1), s, end), 16 + end(s))
        self.assertEqual(cheapest(m.G, (18, 1), m.START), 13)
        self.assertEqual(cheapest(m.G, (18, 1), m.START, end), 29)
        for label, mode, fees in (
            ("square", m.G, [24, 12, 6]),
            ("line", m.L, [23, 9, 8]),
        ):
            q = data[label]["whole_stream_reset"]
            x, y = q["source"]
            self.assertEqual([cheapest(mode, w, m.START) for w in [x + y, x, y]], fees)
            self.assertEqual(q["combined_then_pieces"], fees)
