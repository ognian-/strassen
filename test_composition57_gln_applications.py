"""Independent checks for the dependency analysis of the three separation proofs."""

import json
from itertools import product
from unittest import TestCase

from composition.lvii_pilot.gln.client import applications as app


class TestUse(TestCase):
    def test_numeric(self):
        rows = [
            b"7\tthm\tt7\t\t\n",
            b"75\tthm\tt75\t7,751\t7,75\n",
            b"175\tthm\t7\t75\t7,75,175,7775\n",
            b"77\tthm\t75\t175\t77\n",
        ]
        n, _, seen, calls = app.occurrences(rows, [7, 75])
        self.assertEqual((n, seen), (4, {7: "t7", 75: "t75"}))
        self.assertEqual(calls[7]["type"], [(75, "t75")])
        self.assertEqual(calls[75]["type"], [(175, "7")])
        self.assertEqual(calls[7]["value"], [(75, "t75"), (175, "7")])
        self.assertEqual(calls[7]["value"], calls[75]["value"])

    def test_last_edges(self):
        # Exhaust all three-vertex graphs, including cycles through the endpoint.
        roots = {1: 1, 2: 2}
        for mask in product((False, True), repeat=9):
            graph = {i: [j for j in range(3) if mask[3 * i + j]] for i in range(3)}
            rev = app.backwards(graph)
            through, total, cuts = app.omit_incoming(rev, 0, roots)
            self.assertEqual(total, 2 ** len(rev[0]))
            self.assertEqual(cuts, [[i for i in [1, 2] if mask[3 * i]]])
            for endpoint, reached in through.items():
                self.assertIn(endpoint, reached)
                self.assertEqual(
                    3 - endpoint in reached, mask[3 * (3 - endpoint) + endpoint]
                )

    def test_data(self):
        d = json.loads((app.ARCHIVE / "gln_applications.json").read_bytes())
        self.assertEqual(d["constants"], 2375809)
        r = d["records"]
        self.assertEqual(set(r), set(app.TRIALS))
        for name in app.TRIALS:
            self.assertEqual(r[name]["name"], app.TRIALS[name])
        for k, labels in {
            "general": ("use", "closed", "useG", "single", "cut"),
            "step": ("use", "closed"),
            "stepG": ("useG",),
            "pair_ram": ("step", "stepG"),
            "pair_order": ("step", "stepG"),
            "one_ram": ("core",),
            "one_order": ("core",),
            "core": ("sep",),
            "sep": ("cut", "single"),
        }.items():
            f = r[k]
            self.assertEqual(f["type_users"], [])
            direct = {app.TRIALS[x] for x in labels}
            self.assertEqual(set(f["value_users"]), direct)
            self.assertEqual(len(f["minimal_deletions"]), 1)
            self.assertEqual(set(f["minimal_deletions"][0]), direct)
            self.assertEqual(f["subset_count"], 2 ** len(direct))
            for route in f["last_edge_only"].values():
                self.assertEqual(route, list(range(1, 19)))
