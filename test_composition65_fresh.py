"""Direct tests on issued Jones readings and the three fresh-78 constructions."""

import json
import unittest
from functools import cache, reduce
from operator import xor
from pathlib import Path

import numpy as np

from composition.sixtyfive import fresh
from composition.sixtyfive.fresh_moves import SUPPORTS
from composition.sixtytwo.retire import read


def archive(tag=""):
    path = Path(__file__).parent / "artifacts" / "campaign65" / f"fresh{tag}.json"
    return json.loads(path.read_text())


@cache
def binary(w):
    return sum((n & 1) << j for j, n in enumerate(read(w)))


def rank(rows):
    a = {}
    for q in rows:
        while q:
            i = q.bit_length()
            if i not in a:
                a[i] = q
                break
            q ^= a[i]
    return len(a)


def rank_p(W, p):
    a = {}
    for w in W:
        q = [c % p for c in read(w)]
        for i in range(len(q)):
            if not q[i]:
                continue
            if i not in a:
                s = pow(q[i], -1, p)
                a[i] = [c * s % p for c in q]
                break
            q = [(x - q[i] * y) % p for x, y in zip(q, a[i], strict=True)]
    return len(a)


def reduce7(A):
    A = A.copy() % 7
    piv = []
    for j in range(A.shape[1]):
        k = len(piv)
        h = np.flatnonzero(A[k:, j])
        if not len(h):
            continue
        r = k + h[0]
        A[[k, r]] = A[[r, k]]
        v = A[k] * pow(int(A[k, j]), -1, 7) % 7
        A = (A - A[:, j, None] * v) % 7
        A[k] = v
        piv.append(j)
    return A, piv


@cache
def restrict7():
    O = np.array([read("o" + s) for s in fresh.QUADS])
    A, piv = reduce7(O)
    free = [j for j in range(70) if j not in piv]
    K = np.eye(70, dtype=int)[:, free]
    K[piv] = -A[: len(piv), free]
    assert len(piv) == 50 and not (O @ K % 7).any()
    return K


@cache
def physical7(w):
    return np.array(read(w)) @ restrict7() % 7


class Fresh(unittest.TestCase):
    def physical(self, W, pair):
        self.assertEqual(len(set(W)), 78)
        self.assertTrue(set(W) <= set(fresh.WORDS))
        self.assertEqual([fresh.face(w) for w in W], SUPPORTS)
        rows = [binary(w) for w in W]
        self.assertEqual(reduce(xor, rows), 0)
        self.assertEqual(rank(rows), 70)
        self.assertEqual(rank(q for j, q in enumerate(rows) if j not in pair), 69)

        # Restrict to the full O-kernel at 7. Normalize one physical basis.
        # Its weight k=1,2,3 must be supplemented by 3,2,1 nonzero entries.
        A = np.array([physical7(w) for w in W])
        _, piv = reduce7(A.T)
        self.assertEqual(len(piv), 20)
        R, _ = reduce7(np.c_[A[piv], np.eye(20, dtype=int)])
        C = np.delete(A @ R[:, 20:] % 7, piv, axis=0)
        self.assertEqual(len(reduce7(C)[1]), 20)
        self.assertGreaterEqual(int(np.count_nonzero(C, axis=0).min()), 3)
        i, j = np.triu_indices(20, 1)
        for t in range(1, 7):
            self.assertGreaterEqual(
                int(np.count_nonzero((C[:, i] + t * C[:, j]) % 7, axis=0).min()), 2
            )
        self.assertGreaterEqual(sum(sum(read(w)) % 19 != 0 for w in W), 4)

    def test_leaders(self):
        d = archive()
        self.assertEqual(d["cochains"]["ranks"], [27, 35, 20, 55])
        self.assertEqual(d["gates"], [14, 16, 0])
        opts, S, y, null = fresh.setup()
        self.assertEqual(S, SUPPORTS)
        for tag in ("eleven", "seventeen"):
            r = d["table"][tag]
            self.assertEqual(sum(r["histogram"].values()), r["passed"])
        self.assertEqual(r["passed"], 124031)
        self.assertEqual(r["histogram"]["71"], 2)
        self.assertNotEqual(r["first"], r["last"])
        for a, b in (("first", "nearest"), ("last", "other")):
            z = d[b]
            W = fresh.words(opts, y, null, r[a])
            self.assertEqual(z["words"], W)
            self.physical(W, z["pairs"][0])
            self.assertEqual(len(set(z["columns"])), 71)
            self.assertTrue(all(z["columns"]))
            self.assertEqual(rank(z["columns"]), 8)
            weights = []
            for h in range(1, 256):
                use = [j for j, t in enumerate(z["columns"]) if (h & t).bit_count() % 2]
                weights.append(len(use))
                self.assertEqual(reduce(xor, [binary(W[j]) for j in use]), 0)
            self.assertEqual(min(weights), z["shortest"])
            self.assertIn(78, weights)
            for prime, (n, lost) in z["additional"].items():
                p = int(prime)
                self.assertEqual(rank_p(W, p), n)
                if lost:
                    self.assertLess(
                        rank_p([w for i, w in enumerate(W) if i not in lost], p), 70
                    )

    def test_cubic(self):
        table = archive()["table"]
        d = archive("_moves")
        for tag, r, m, num in (("one", 1, 9, 35), ("three", 3, 11, 26)):
            h = table[f"T{r}"]
            self.assertEqual(sum(h.values()), 1 << 21)
            self.assertEqual((min(map(int, h)), h[str(m)]), (m, num))
            self.assertEqual(h, {str(56 - int(i)): q for i, q in h.items()})
            u = d[tag]
            self.assertEqual(u["changes"], [213, 0])
            v = u["result"]
            self.physical(v["words"], v["loss"])
            t = {
                s
                for s in fresh.TRIPLES
                if sum(set(w[0] + w[2:]) == set(s) for w in v["words"] if w[0] != "o")
                % 2
            }
            self.assertEqual(sorted(t), u["forced"])
            self.assertEqual(len(t), m)
            for s in fresh.QUADS:
                self.assertEqual(
                    sum(set(w) <= set(s) for w in t) % 2,
                    len(set(s) & set(fresh.V[:r])) % 2,
                )

    def test_cut(self):
        d = archive("_moves")["six"]
        a, b = d["before"], d["after"]
        for q in (a, b):
            self.physical(q["words"], q["loss"])
        changed = [
            fresh.face(w) for w, v in zip(a["words"], b["words"], strict=True) if w != v
        ]
        self.assertEqual((len(changed), len(set(changed))), (6, 6))
        self.assertEqual(
            [s for i, s in enumerate(fresh.PAIRS) if (a["p"] ^ b["p"]) >> i & 1],
            [s for s in fresh.PAIRS if len(set(s) & set("01")) == 1],
        )

    def test_price(self):
        d = archive("_price")
        self.assertEqual(d["candidates"], [127])
        self.assertEqual(len(d["tests"]), 64)
        self.assertEqual(len(d["centers"]), 18)
        for m, r in enumerate(d["tests"]):
            W = d["base"][:]
            for s, (i, old, new) in d["centers"].items():
                j = SUPPORTS.index(s)
                self.assertEqual(W[j], old)
                self.assertEqual(old[:2], new[:2][::-1])
                if m >> i & 1:
                    W[j] = new
            self.physical(W, r["pair"])
            self.assertGreaterEqual(r["shortest"], 14)
