"""Deterministic extended controls; opt in with ``PLAN6_EXTENDED=1``."""

from __future__ import annotations

from collections import Counter
import os
from pathlib import Path
import random
import subprocess
import sys
import unittest

from gadget_universe import build_universe, enumerate_short_syzygies
from plan6_fixtures import u2_leader_indices
from signed_incidence import solve_entry, solve_occurrence, system_from_cap2_indices


ROOT = Path(__file__).resolve().parent
EXTENDED = os.environ.get("PLAN6_EXTENDED") == "1"


def _clean_word(word: tuple[int, ...], masks: list[int], goal: int) -> bool:
    multiplicities: Counter[int] = Counter()
    for index in word:
        mask = masks[index]
        while mask:
            bit = mask & -mask
            multiplicities[bit.bit_length() - 1] += 1
            mask ^= bit
    goal_cells = {cell for cell in range(64) if (goal >> cell) & 1}
    return (
        all(multiplicities[cell] == 1 for cell in goal_cells)
        and all(count == 2 for cell, count in multiplicities.items()
                if cell not in goal_cells)
    )


@unittest.skipUnless(EXTENDED, "set PLAN6_EXTENDED=1 for deterministic censuses")
class ExtendedSignedIncidenceTests(unittest.TestCase):
    def test_deduplicated_4555_clean_word_union_with_both_solvers(self) -> None:
        _, masks, goal, *_ = build_universe(2, cap=2)
        leaders = u2_leader_indices()
        atoms = [tuple(sorted(atom))
                 for atom in enumerate_short_syzygies(masks, 3)[3]]

        one_atom = {
            tuple(sorted(set(leader) ^ set(atom)))
            for leader in leaders for atom in atoms
        }
        rng = random.Random(0)
        sampled_pairs = [tuple(sorted(rng.sample(range(len(atoms)), 2)))
                         for _ in range(20_000)]
        double_atom = {
            tuple(sorted(set(leader) ^ set(atoms[left]) ^ set(atoms[right])))
            for leader in leaders for left, right in sampled_pairs
        }
        wide = set()
        for _ in range(40_000):
            count = rng.randint(2, 5)
            word = set(leaders[0])
            for _ in range(count):
                word ^= set(atoms[rng.randrange(len(atoms))])
            wide.add(tuple(sorted(word)))

        self.assertEqual((len(one_atom), len(double_atom), len(wide)),
                         (12_000, 79_784, 39_990))
        clean_one = {word for word in one_atom if _clean_word(word, masks, goal)}
        clean_double = {word for word in double_atom if _clean_word(word, masks, goal)}
        clean_wide = {word for word in wide if _clean_word(word, masks, goal)}
        self.assertEqual((len(clean_one), len(clean_double), len(clean_wide)),
                         (2_184, 2_060, 317))
        self.assertEqual(len(one_atom & wide), 20)
        self.assertEqual(len(clean_one & clean_wide), 6)
        self.assertEqual(len(double_atom & wide), 40)
        self.assertFalse(clean_double & clean_wide)
        self.assertFalse(one_atom & double_atom)
        self.assertFalse(one_atom & clean_double)
        clean_union = clean_one | clean_double | clean_wide
        self.assertEqual(sum(map(len, (clean_one, clean_double, clean_wide))), 4_561)
        self.assertEqual(len(clean_union), 4_555)

        for word in sorted(clean_union):
            system = system_from_cap2_indices(2, word)
            entry = solve_entry(system)
            occurrence = solve_occurrence(system)
            self.assertTrue(entry.feasible)
            self.assertTrue(occurrence.feasible)
            self.assertEqual(entry.rank, occurrence.rank)
            self.assertEqual(entry.kernel_dimension, occurrence.kernel_dimension)

    def test_import_safe_regression_programs_keep_internal_assertions(self) -> None:
        scripts = (
            ("theory2_exact.py",),
            ("theory3_extend_check.py",),
            ("sign_budget.py",),
            ("linking_signed.py",),
            ("u3_search.py", "summary"),
            ("u3_lift.py",),
        )
        for command in scripts:
            with self.subTest(script=command[0]):
                completed = subprocess.run(
                    (sys.executable,) + command,
                    cwd=ROOT,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                    timeout=1_200,
                    check=False,
                    text=True,
                )
                self.assertEqual(completed.returncode, 0, completed.stderr[-2_000:])


@unittest.skipUnless(
    EXTENDED and (ROOT / "gf2_exhaustion_certificate.bin").is_file(),
    "extended GF(2) certificate is not cached",
)
class CachedExhaustionTest(unittest.TestCase):
    def test_cached_complete_gf2_exhaustion(self) -> None:
        completed = subprocess.run(
            (sys.executable, "gf2_exhaustion.py"),
            cwd=ROOT,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            timeout=1_200,
            check=False,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr[-2_000:])


if __name__ == "__main__":
    unittest.main()
