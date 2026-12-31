import unittest

from composition.fiftynine.spirallimits import read


class Periods(unittest.TestCase):
    def test_orders(self):
        D = read("spirallimits", 59)
        self.assertEqual(D["either"]["total"], [1667, 1668, 1900])
        self.assertEqual(D["compass"]["pairs"], D["compass"]["old"])
        for j, c in enumerate(D["codes"]):
            self.assertEqual(len(c[-1]), [10, 7][j])

    def test_harmonics(self):
        D = read("spirallimits", 59)
        self.assertEqual(D["switch"][-1][-1], [1])
        self.assertTrue(all(g for a, b, g in D["periods"][0][1]))
        self.assertEqual([x[-1][:3] for x in D["compass"]["contrast"]], [[3, 1, 2]] * 2)

    def test_signed_lengths(self):
        def readout(x, n, hidden):
            mask = (1 << n) - 1

            def shift(w, j):
                return (w >> j) | (w << (n - j) & mask)

            columns = [0]
            for j in range((2 if hidden else 1) * n):
                columns.append(columns[-1] ^ shift(x, j % n))
            out = [] if hidden else [columns[n].bit_count()]
            for j in range(n):
                for k in range(n):
                    word = columns[k + n if hidden and (j + k) % 2 else k]
                    out.extend(
                        (columns[j] ^ shift(word, t)).bit_count() for t in range(n)
                    )
            return bytes(out)

        for n in range(1, 10):
            mask = (1 << n) - 1
            signed = set()
            calibrated = set()
            for x in range(1 << n):
                if any(((x >> j) | (x << (n - j) & mask)) < x for j in range(n)):
                    continue
                answer = readout(x, n, False)
                self.assertNotIn(answer, signed)
                signed.add(answer)
                if n % 2 and not x.bit_count() % 2:
                    signless = readout(x, n, True)
                    self.assertEqual(signless, answer[1:])
                    self.assertEqual(signless, readout(x ^ mask, n, True))
                    self.assertNotIn(signless, calibrated)
                    calibrated.add(signless)
                    for j in range(n):
                        u = j if j % 2 == 0 else n - j
                        for k in range(n):
                            v = k if k % 2 == 0 else n - k
                            jump = (k if k % 2 else 0) - (j if j % 2 else 0)
                            for t in range(n):
                                self.assertEqual(
                                    signless[(j * n + k) * n + t],
                                    signless[(u * n + v) * n + (t + jump) % n],
                                )
