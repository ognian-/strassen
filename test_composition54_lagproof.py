"""Independent forward replay of commitment and mixed-cut certificates."""

import json
from functools import cache
from itertools import product
from math import gcd
from unittest import TestCase

from composition.campaign54 import ARCHIVE
from composition.fiftyfour._lagproof import block, emit, predictor_tail, route
from composition.liv_pilot.frames import START, VALUES, G, L, change, record


@cache
def prices(mode, mixed, state, data):
    w = len(data)
    tag = int(mixed) * (1 + (w > 1))
    by_state = {state: tag + 1 + 8 * w}
    for j in range(1, 10):
        target = change(mode, state, j)
        length = len(record(state[1], int.from_bytes(data, "big"), j)) + tag
        by_state[target] = min(length, by_state.get(target, 10000))
    return tuple(by_state.items())


def forward(mode, mixed, data, s=START, *, end=None):
    """Cost by final offset. No cutoff on state differences or record counts."""
    if end is None:
        end = len(data)
    buckets = [{} for _ in range(len(data) + 1)]
    buckets[0][s] = 0
    for i in range(end):
        for w in [1, 2, 4] if mixed else [1]:
            if i + w > len(data):
                continue
            piece = data[i : i + w]
            to = buckets[i + w]
            for state, base in buckets[i].items():
                for t, c in prices(mode, mixed, state, piece):
                    if t not in to or base + c < to[t]:
                        to[t] = base + c
    return [min(b.values()) if b else 10**9 for b in buckets[end:]]


def unmix(bits, mode):
    """Read the mixed body directly, with no supplied segmentation or names."""
    q = START
    stream = iter(bits)
    data = bytearray()
    for c in stream:
        w = 1 if c == "0" else (2 if next(stream) == "0" else 4)
        if next(stream) == "0":
            x = int("".join(next(stream) for _ in range(8 * w)), 2)
        else:
            j = q[1]
            if next(stream) == "1":
                rank = int("".join(next(stream) for _ in range(3)), 2)
                j = [i for i in range(1, 10) if i != j][rank]
            size = 0
            while next(stream) == "0":
                size += 1
            z = int("1" + "".join(next(stream) for _ in range(size)), 2)
            x = VALUES[j - 1] + (z // 2 if z % 2 else -(z // 2))
            q = change(mode, q, j)
        data.extend(x.to_bytes(w, "big"))
    return bytes(data)


class TestLagProof(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proof = json.loads((ARCHIVE / "lagproof.json").read_text())

    def models(self):
        for name, mode in (("line", L), ("square", G)):
            for kind, mixed in (("single", False), ("mixed", True)):
                yield mode, mixed, self.proof[name][kind]

    def test_signed_extrema(self):
        for name, mode in (("line", L), ("square", G)):
            rows = self.proof[name]["offsets"]
            self.assertEqual(
                [x["difference"] for x in rows], [-6, 6, -16, 16, -25, 12, -35, 11]
            )
            for row in rows:
                for key, offset in (("full", 0), ("short", row["drop"])):
                    data = tuple(row["data"][offset:])
                    self.assertEqual(
                        forward(mode, True, data, tuple(row[key]["initial"])),
                        [row[key]["bits"]],
                    )
                self.assertEqual(
                    row["short"]["bits"] - row["full"]["bits"], row["difference"]
                )

    def test_bellman(self):
        for mode, mixed, proof in self.models():
            head = tuple(proof["head"])
            for branch in proof["branches"]:
                for k in (4, 8):
                    end = (255,) * k + tuple(branch["ending"])
                    for i, vector in enumerate(branch["suffix"]):
                        seq = end[i:] + head[:3]
                        for s, base in zip(proof["states"], vector, strict=True):
                            table = forward(
                                mode, mixed, seq, tuple(s), end=len(end) - i
                            )
                            self.assertEqual(
                                min(c - 4 * j for j, c in enumerate(table)),
                                base + (k // 4 - 1) * proof["increase_per_four"],
                            )

    def test_incoming(self):
        for mode, mixed, proof in self.models():
            head = tuple(proof["head"])
            allowed = (1, 2, 4) if mixed else (1,)
            source = head + (255,) * (max(allowed) - 1)
            for r, vector in enumerate(proof["prefix"]):
                for target, expected in zip(proof["states"], vector, strict=True):
                    # Restrict the terminal state and offset and work backwards.
                    n = len(head) + r
                    dp = [{} for _ in range(n)] + [{tuple(target): 0}]
                    candidates = []
                    for i in reversed(range(len(head))):
                        for k in proof["states"]:
                            state = tuple(k)
                            best = min(
                                (
                                    c + dp[i + w][t]
                                    for w in allowed
                                    if i + w <= n
                                    for t, c in prices(
                                        mode, mixed, state, source[i : i + w]
                                    )
                                    if t in dp[i + w]
                                ),
                                default=None,
                            )
                            if best is not None:
                                dp[i][state] = best
                                if i < max(allowed):
                                    candidates.append(best + 4 * i)
                    self.assertEqual(min(candidates, default=None), expected)

    def test_mixed_mergers(self):
        for name, mode in (("line", L), ("square", G)):
            row = self.proof[name]["mergers"]
            prefix = tuple(row["tied"])
            self.assertEqual(forward(mode, True, prefix), [row["cost"]])
            for case in row["winners"]:
                bits, state = emit(mode, True, prefix, case["path"])
                self.assertEqual(unmix(bits, mode), bytes(prefix))
                self.assertEqual(list(state), case["state"])
                for other in row["winners"]:
                    tail = tuple(other["suffix"])
                    cost = forward(mode, True, tail, state)[0]
                    self.assertEqual(cost == 8, case == other)
                    self.assertEqual(
                        forward(mode, True, prefix + tail), [row["cost"] + 8]
                    )
            for gap in row["gaps"]:
                data = tuple(gap["prefix"] + gap["suffix"])
                self.assertEqual(forward(mode, True, data), [gap["minimum"]])
                for plan in gap["whole"]:
                    code, _ = emit(mode, True, data, plan)
                    self.assertEqual(len(code), gap["minimum"])
                    self.assertEqual(unmix(code, mode), bytes(data))

    def test_repeated(self):
        for mode, mixed, proof in self.models():
            for word in product((0, 1), repeat=3):
                k = 12
                src = tuple(x for b in word for x in block(mode, k, b))
                cost = sum(
                    proof["branches"][b]["optimum"] + 2 * proof["increase_per_four"]
                    for b in word
                )
                for extra in (0, 1, 7):
                    data = src + predictor_tail(mode, extra)
                    self.assertEqual(
                        forward(mode, mixed, data), [cost + (3 + int(mixed)) * extra]
                    )
                if mixed:
                    for guesses in (word, (0, 0, 0)):
                        path = [
                            a
                            for b, g in zip(word, guesses, strict=True)
                            for a in route(mode, True, k, b, g)
                        ]
                        code, state = emit(mode, True, src, path)
                        self.assertEqual(state, START)
                        self.assertEqual(
                            len(code),
                            cost
                            + sum(b != g for b, g in zip(word, guesses, strict=True)),
                        )
                        self.assertEqual(unmix(code, mode), bytes(src))

    def test_all_modes(self):
        for mode, mixed, proof in self.models():
            trial = proof["sizes"][0]
            base = trial["constant_strategy_bits"]
            self.assertEqual(base % 8, 0)
            for bit in (0, 1):
                data = block(mode, trial["separator"], bit) + predictor_tail(
                    mode, trial["tail"]
                )
                self.assertEqual(len(data), trial["source"])
                self.assertEqual(forward(mode, mixed, data), [base - bit])
                self.assertGreater(
                    min(8 * len(data), forward(L + G - mode, mixed, data)[0]), base
                )

    def test_mixed_zeros(self):
        data = (0, 0, 0, 5, 0, 6, 0, 255, 255, 255, 255)
        path = [(4, 3), (2, 2), (1, 8), (4, 0)]
        for mode in (L, G):
            bits, _ = emit(mode, True, data, path)
            self.assertEqual(unmix(bits, mode), bytes(data))

    def test_patch(self):
        for name in ("line", "square"):
            rows = self.proof[name]["overwrites"]
            for row in rows:
                h = row["disclosed_after"]
                self.assertGreaterEqual(16 * row["unavoidable"], 9 * h - 32)
                self.assertLessEqual(16 * max(row["writes"]), 9 * h + 112)
        for row in self.proof["pilot"]:
            self.assertEqual(row["writes"], 1)

    def test_passage(self):
        def exact(h, w, k):
            if not h:
                return 0
            z = h * w
            d = (z + 22 * k + 63) // 64
            p = (h - 1) * gcd(64, w) // 64
            s = 0 if z % 2 else (k + 31 - ((-3 * z // 2) % 32)) // 32
            return 4 + 8 * d + 2 * h + k + d - 1 - p - s

        one = exact(1, 24, 0)
        row = self.proof["passage_cut"]
        self.assertEqual(row["base"], exact(4096, 13, 4096))
        self.assertEqual(row["odd"], exact(2047, 13, 2047) + exact(2049, 13, 2049))
        self.assertEqual(
            row["two_singletons"],
            exact(2046, 13, 2046) + 2 * one + exact(2048, 13, 2048),
        )
        for w in range(2, 25):
            for a, b in product((0, 2, 6, 30, 62, 68), (0, 1, 7, 9, 65, 112)):
                for x in range(3):
                    for i, j in product((0, a // 2, a), (0, b // 3, b)):
                        before = exact(a + b + 2, w, i + j + x)
                        after = exact(a, w, i) + exact(b, w, j) + 2 * one
                        self.assertLessEqual(after - before, 40)
