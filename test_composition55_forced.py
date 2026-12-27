"""Verify actual integer composites and the seven-column independence bound."""

import json
import unittest
from itertools import combinations
from pathlib import Path

import numpy as np
from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from composition.fiftyfive import forced


class Pins(unittest.TestCase):
    def setUp(self):
        self.o = json.loads(
            (Path(__file__).parent / "artifacts/campaign55/forced.json").read_text()
        )

    def test_weak(self):
        B = np.array(self.o["rows"])
        V = np.array(self.o["extras"])
        M = np.array(self.o["minors"])
        I = [6, 26, 36, 37, 45, 46]
        for j in range(len(B)):
            k = next(i for i in I if abs(M[i, j]) == 6 and not (M[i] % 6).any())
            u = M[k] // M[k, j]
            u[j] = 0
            self.assertTrue(np.array_equal(V[k] * (6 // M[k, j]) - u @ B, B[j]))
        self.assertEqual(forced.corrected(B), self.o["proof"]["lift"])

    def test_strong(self):
        B = np.array(self.o["rows"])
        V = np.array(self.o["extras"])
        for I, _, rows in self.o["certificates"]:
            W = np.vstack([B, V[I]])
            for j in range(len(W)):
                self.assertEqual(
                    hermite_normal_form(Matrix(np.delete(W, j, 0)).T), forced.eye(16)
                )
            for j, terms, coef, u in rows:
                self.assertEqual(u[j], 0)
                self.assertTrue(
                    np.array_equal(np.array(coef) @ V[terms] + np.array(u) @ B, B[j])
                )

    def test_ranks(self):
        A = np.array(self.o["rows"][:-1])
        E = self.o["proof"]["records"][:14]
        U = np.array([[int(b) for b in f"{n:010b}"] for n in E])
        F = forced.quadratic(U)
        self.assertEqual(forced.rank(F), 13)
        self.assertEqual(forced.rank(A), 15)
        for s in combinations(range(14), 13):
            self.assertEqual(forced.rank(F[:, s]), 13)
        self.assertEqual(forced.shapes(), self.o["small"])
