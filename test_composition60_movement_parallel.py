"""Interleaved class names, a shadowed slot, and all small arbitrary supports."""

from itertools import combinations_with_replacement
from unittest import TestCase

from composition.fiftyseven.movement import read
from composition.sixty.movement_parallel import group, occupy, readout


class Parallel(TestCase):
    def test_examples(self):
        D = read("movement_parallel", 60)
        self.assertEqual(sum(m for _, _, m, _, _ in D["populations"]), 48)
        self.assertEqual(sum(m for _, _, _, m, _ in D["populations"]), 106)
        for jobs, _ in D["examples"]:
            decoupled = tuple(jobs[::2] + jobs[1::2])
            stars, bad = readout(decoupled)
            self.assertEqual(group(stars)[0], bad)
            self.assertNotEqual(len(bad), 0)

    def test_loop(self):
        # The compulsory job can use either original site or its own site.
        jobs = (1, 2, 1, 2, 7)
        stars, bad = readout(jobs)
        found, cert = group(stars)
        self.assertEqual(found, bad)
        self.assertEqual(bad, {(0, 2, 4), (1, 3, 4)})
        self.assertEqual(cert["loops"], [4])
        self.assertEqual(occupy((2, 7)), (3, 6))
        self.assertEqual({tuple(c) for c, _ in cert["parts"]}, {(0, 2), (1, 3)})

    def test_all(self):
        # Arbitrary nonempty supports on three sites, with five jobs.
        for jobs in combinations_with_replacement(range(1, 8), 5):
            if not any(
                occupy(tuple(x for k, x in enumerate(jobs) if k not in (i, j)))
                for j in range(5)
                for i in range(j)
            ):
                continue
            stars, bad = readout(jobs)
            self.assertEqual(group(stars)[0], bad)
