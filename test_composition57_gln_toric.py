import hashlib
import json
from unittest import TestCase

from composition.lvii_pilot.gln import checkpoint, toric


def receipt(name):
    return json.loads((toric.ARCHIVE / f"gln_{name}.json").read_text())


class ArithmeticRoutes(TestCase):
    def test_selection(self):
        a, b = receipt("terms"), receipt("toric")
        self.assertEqual(
            hashlib.sha256(toric.requests(a).encode()).hexdigest(), b["requests_sha256"]
        )
        self.assertEqual((b["vertices"], b["arcs"]), (9496, 67683))
        self.assertEqual(set(b["requests"]) - set(b["distances"]), toric.MISSING)
        for k, r in b["distances"].items():
            self.assertEqual(len(r), 29)
            rows = [i for i, d in enumerate(r, 1) if d is not None]
            self.assertEqual(
                rows,
                [26] if k == toric.OTHER else list(range(1, 19)) + list(range(20, 25)),
            )
        self.assertIsNone(b["from_branches"]["Grand.Setting.num_act"][0])

    def test_separation(self):
        b = receipt("toric")
        self.assertEqual(set(b["packing"]), set(toric.TRIALS))
        for target, methods in b["packing"].items():
            for kind, size in (("primary", 3), ("two", 2)):
                keys = b["roots"] if kind == "primary" else b["branches"]
                q = methods[kind]
                self.assertEqual(q["size"], size)
                self.assertEqual(len(q["paths"]), size)
                seen = set()
                for path in q["paths"]:
                    self.assertIn(path[0], keys)
                    self.assertEqual(b["names"][str(path[-1])], target)
                    self.assertEqual(len(path), len(set(path)))
                    self.assertTrue(seen.isdisjoint(path[:-1]))
                    seen.update(path[:-1])
                    for stage in ("early", "late"):
                        self.assertEqual(len(q[stage]), size)
                        self.assertEqual(len(set(q[stage]) & set(path[:-1])), 1)

    def test_kernel_evidence(self):
        r = receipt("checkpoint")
        for key in checkpoint.INTERRUPTED:
            self.assertEqual(r["checker_logs"][key]["outcome"], "interrupted")
        for k, v in r["elaboration"].items():
            if k not in r["generators"]:
                p = checkpoint.HERE / "lattice" / (k + ".lean")
                self.assertEqual(
                    hashlib.sha256(p.read_bytes()).hexdigest(), v["source_sha256"]
                )
        for f in (
            "Union",
            "Hull",
            "Support",
            "PolarCounts",
            "Direct",
            "Other",
            "Single",
        ):
            for t in r["elaboration"][f]["dependencies"].values():
                self.assertNotIn("sorryAx", t)
        self.assertIn(
            "sorryAx",
            r["elaboration"]["Roots"]["dependencies"]["LVII.Jacobian.via_transfer"],
        )
        self.assertEqual(r["checker_logs"]["bad"]["outcome"], "rejected control")
        for key, s in r["edited"].items():
            self.assertEqual(s["new_names"], s["common"] + s["new"])
            self.assertEqual(s["old_names"], s["common"] + s["dropped"])
            self.assertEqual(s["different"], [checkpoint.audit.CLIENTS[key]])

    def test_interruption_is_inconclusive(self):
        with self.assertRaises(AssertionError):
            checkpoint.verdict("s1", "con-leche: check 100 (94%)")
        with self.assertRaises(AssertionError):
            checkpoint.verdict("bad", "con-leche: invalid: unrelated")
        with self.assertRaises(AssertionError):
            checkpoint.axioms("'x' depends on axioms: [axiomFromElsewhere]")
