"""Small independent controls on the GL_n handoff, without the large exports."""

from unittest import TestCase

from composition.fiftynine import _exports as audit


class TestExports(TestCase):
    def test_inventory(self):
        manifest = audit.load(audit.OUT / "exports.json")
        self.assertEqual(len(set(manifest["justifications"])), 493)
        self.assertEqual(len(manifest["public"]), 6)
        self.assertLessEqual(set(manifest["public"]), set(manifest["justifications"]))
        self.assertEqual(manifest["checker_sha256"], audit.checks.CHECKER)
        self.assertEqual(
            manifest["frozen_rejection"]["reason"],
            "type mismatch in theorem LVIITypeCheck17Forward",
        )
        for stem, row in manifest["inputs"].items():
            self.assertEqual(sum(row["by_kind"].values()), row["constants"])
            self.assertEqual(row["direct_admissions"], 493 if stem == "panel" else 0)
            if stem in audit.PLAIN:
                self.assertEqual(row["required"], sorted(audit.PLAIN[stem][1]))
            else:
                self.assertEqual(row["extra_theorems"], 58)

    def test_prefix_is_no_verdict(self):
        evidence = audit.load(audit.OUT / "exports.json")
        for name, (count, _) in audit.PLAIN.items():
            text = f"con-leche: reading {name}.ndjson\ncon-leche: check done: {count} declarations\n"
            end = f"con-leche: accepted {count} declarations (--verified)\n"
            self.assertEqual(
                audit.verdict(name, text + end, evidence), {"accepted": count}
            )
            for bad in [
                text,
                text + end + end,
                text + end.replace(str(count), str(count - 1)),
                (text + end).replace(name, "other"),
                text + end + "con-leche: invalid: failed\n",
            ]:
                with self.assertRaises(AssertionError):
                    audit.verdict(name, bad, evidence)

    def test_wrong_justification(self):
        evidence = audit.load(audit.OUT / "exports.json")
        names = evidence["justifications"]
        spec, proof = 114424, 386044
        lines = [
            "con-leche: reading panelbridged.ndjson",
            "con-leche: reading bothbridged.ndjson",
            f"con-leche: check done: {proof} declarations",
            f"con-leche: check done: {spec} declarations",
            f"con-leche: accepted {spec} declarations, 493 axioms justified by the solution bothbridged.ndjson ({proof} declarations accepted) (--verified)",
        ]
        lines.extend(f"con-leche: theorem {s} justified by the solution" for s in names)
        self.assertEqual(
            audit.verdict("both", "\n".join(lines), evidence)["justified"], 493
        )
        for replacement in [
            "",
            lines[-2],
            "con-leche: theorem different justified by the solution",
        ]:
            with self.assertRaises(AssertionError):
                audit.verdict("both", "\n".join([*lines[:-1], replacement]), evidence)

    def test_all_seven_fresh_checks(self):
        results = audit.verify(audit.OUT)
        self.assertEqual(results, audit.load(audit.OUT / "verdicts.json"))
        self.assertEqual(
            {k: v["accepted"] for k, v in results.items() if k != "both"},
            {
                "g1": 120582,
                "qb": 126655,
                "realperiod": 67218,
                "tpu": 372819,
                "tpualt": 372834,
                "five": 378971,
            },
        )
        self.assertEqual(
            [
                results["both"][key]
                for key in ("solution", "specification", "justified")
            ],
            [386044, 114424, 493],
        )
