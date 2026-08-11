from collections import Counter
from dataclasses import replace
import unittest

from plan8_records import current_manifest
from u3_anchor import (
    anchored_roots,
    corner_split_report,
    fixed_anchor,
    flexible_margin_domains,
    independent_boundary_census,
    independent_root_edge_keys,
    low_edges,
    nonlinear_margin_escape_report,
    residual_edges,
    root_census,
    seed_boundary_incidence_report,
    verify_anchored_root,
)
from u3_compiler import compile_columns


class Plan8AnchorTests(unittest.TestCase):
    def test_corner_anchor_and_residual_graph(self) -> None:
        split = corner_split_report()
        self.assertEqual(
            {key: (value["columns"], *value["goal_buckets"])
             for key, value in split["classes"].items()},
            {
                "pure": (1000, 552, 384, 64),
                "junction": (26000, 18908, 6688, 404),
                "margin": (64125, 52981, 10613, 531),
            },
        )
        anchor = fixed_anchor()
        self.assertEqual(len(anchor.indices), 7)
        self.assertEqual(anchor.corner_stabilizer_order, 48)
        self.assertEqual(anchor.support_stabilizer_order, 12)
        edges = residual_edges()
        self.assertEqual(len(edges), 171)
        self.assertEqual(Counter(edge.distance for edge in edges),
                         Counter({1: 45, 2: 78, 3: 48}))
        self.assertEqual(len(low_edges()), 45)
        self.assertEqual(sum(len(edge.seed_indices) for edge in edges), 531)

    def test_domains_have_one_zero_and_24_unique_one_junk_options(self) -> None:
        records = compile_columns()
        domains = flexible_margin_domains()
        self.assertEqual(len(domains), 19)
        for indices in domains.values():
            self.assertEqual(len(indices), 25)
            self.assertEqual(Counter(len(records[index].junk_cells)
                                     for index in indices), Counter({1: 24, 0: 1}))
            labels = [records[index].junk_cells[0] for index in indices
                      if records[index].junk_cells]
            self.assertEqual(len(labels), len(set(labels)))

    def test_low_seed_ports_are_endpoint_local(self) -> None:
        report = seed_boundary_incidence_report()
        self.assertEqual(report["seed_junk_incidence_count"], 90)
        self.assertEqual(report["foreign_goal_incidence_count"], 0)
        self.assertEqual(set(report["profile_pair_counts"].values()), {30})

    def test_two_enumerators_and_all_root_exclusion(self) -> None:
        roots = anchored_roots()
        self.assertEqual(len(roots), 7633)
        self.assertEqual(
            tuple(sorted(root.edge_ordinals for root in roots)),
            independent_root_edge_keys(),
        )
        self.assertTrue(all(root.boundary_mask.bit_count() == 6 for root in roots))
        self.assertTrue(all((root.boundary_mask & root.covered_mask) == 0
                            for root in roots))
        self.assertTrue(all(root.uncovered_mask == root.boundary_mask for root in roots))
        census = root_census()
        self.assertEqual(census["exact_zero_solution_roots"], 7633)
        independent = independent_boundary_census()
        self.assertEqual(independent["root_count"], 7633)
        self.assertEqual(independent["uncovered_boundary_size_histogram"], {6: 7633})

    def test_root_digest_and_rebuild_reject_mask_mutation(self) -> None:
        root = anchored_roots()[0]
        forged = replace(
            root,
            covered_mask=root.boundary_mask,
            uncovered_mask=0,
        )
        self.assertNotEqual(forged.root_sha256, root.root_sha256)
        with self.assertRaises(Exception):
            verify_anchored_root(forged)

    def test_smallest_escape_is_nonlinear_margin(self) -> None:
        report = nonlinear_margin_escape_report()
        self.assertEqual(report["nonlinear_margin_port_incidence_count"], 3834)
        self.assertEqual(report["nonlinear_margin_profile_counts"], {
            "122": 118, "212": 118, "221": 118, "222": 3480,
        })
        self.assertEqual(report["foreign_flexible_junction_port_incidences"], 0)
        self.assertEqual(report["root_local"]["root_count"], 7633)
        self.assertEqual(
            report["root_local"]["reachable_boundary_size_histogram"],
            {"6": 7633},
        )
        self.assertEqual(report["root_local"]["port_incidence_minimum"], 142)
        self.assertEqual(report["root_local"]["port_incidence_maximum"], 270)
        self.assertFalse(report["automatic_flexible_lift_survives"])

    def test_manifest_binds_live_anchor(self) -> None:
        manifest = current_manifest()
        self.assertEqual(manifest.anchor_sha256, fixed_anchor().anchor_sha256)
        self.assertEqual(len(manifest.manifest_id), 64)


if __name__ == "__main__":
    unittest.main()
