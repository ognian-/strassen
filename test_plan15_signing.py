"""Measured coverage tests for the Plan-15 coherent and affine signings."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
import unittest

from plan14_records import add_sparse
from u3_plan15_signing import (
    Plan15SigningError,
    compile_signing_overlay,
    compile_targeted_signings,
    demanded_junction_sources,
    _literal_coordinate_root_entries,
    regenerated_junction_transports,
    signing_overlay_report,
    targeted_signing_report,
)


class Plan15SigningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.overlay = compile_signing_overlay()
        cls.overlay_report = signing_overlay_report()
        cls.census = compile_targeted_signings()
        cls.census_report = targeted_signing_report()

    def test_coherent_overlay_exact_population_and_identifiers(self) -> None:
        overlay = self.overlay
        report = self.overlay_report
        self.assertEqual(len(overlay.local_classes), 48)
        self.assertEqual(len({row.local_atom_index
                              for row in overlay.local_classes}), 42)
        self.assertEqual(
            Counter(Counter(row.local_atom_index
                            for row in overlay.local_classes).values()),
            Counter({1: 36, 2: 6}),
        )
        self.assertEqual(len(overlay.embedded_lifts), 96)
        self.assertEqual(len({row.lift_id for row in overlay.embedded_lifts}), 96)
        self.assertEqual(len(overlay.transports), 96)
        self.assertEqual(len({row.transport_id for row in overlay.transports}), 96)
        self.assertEqual(sum(len(row.provenances)
                             for row in overlay.embedded_lifts), 144)
        self.assertEqual(
            Counter(len(row.provenances) for row in overlay.embedded_lifts),
            Counter({1: 48, 2: 48}),
        )
        self.assertEqual((overlay.equivariance_checks,
                          overlay.equivariance_violations), (576, 0))
        self.assertEqual(overlay.free_orbit_count, 16)
        self.assertEqual(overlay.orbit_size_histogram, ((6, 16),))
        self.assertEqual(report["embedded_inherited_agreement_count"], 24)
        self.assertEqual(report["embedded_inherited_disagreement_count"], 72)
        self.assertEqual(report["inherited_selected_local_class_count"], 12)
        self.assertEqual(report["nondestructive_additional_local_class_count"], 36)
        self.assertEqual(
            report["overlay_sha256"],
            "a13958efe40eacf5ddd40f10a72dd3524c5fb4c67cc2a3e6758e1165af29fa9f",
        )

    def test_missing_second_local_class_reaches_overlay_gate(self) -> None:
        with self.assertRaisesRegex(Plan15SigningError,
                                    "lost a local lift class"):
            replace(
                self.overlay,
                local_classes=self.overlay.local_classes[:-1],
            )

    def test_all_overlay_relations_and_transports_replay_exactly(self) -> None:
        self.assertTrue(all(
            not add_sparse(*(term.signed_entries for term in lift.terms))
            for lift in self.overlay.embedded_lifts
        ))
        self.assertTrue(all(
            add_sparse(*(term.signed_entries for term in transport.terms))
            == transport.boundary_entries
            for transport in self.overlay.transports
        ))
        self.assertTrue(all(
            (transport.source_cost, transport.target_cost) == (3, 1)
            for transport in self.overlay.transports
        ))
        self.assertEqual(
            len({transport.lift_id for transport in self.overlay.transports}),
            96,
        )
        self.assertEqual(regenerated_junction_transports(), self.overlay.transports)

    def test_symmetry_completed_demand_is_exact_and_disjoint(self) -> None:
        demands = demanded_junction_sources()
        self.assertEqual(len(demands), 96)
        self.assertEqual(len({transport_id for transport_id, _, _ in demands}), 96)
        self.assertEqual(self.overlay_report["distinct_junction_source_count"], 96)
        self.assertEqual(self.overlay_report["distinct_junction_target_count"], 96)
        self.assertEqual(self.overlay_report["source_target_overlap_count"], 0)
        self.assertEqual(self.overlay_report["distinct_goal_pair_count"], 12)

    def test_direct_entry_root_retains_three_literal_negative_slots(self) -> None:
        root = _literal_coordinate_root_entries()
        negative = tuple(sorted(
            column for column, entries in root.items()
            if next(iter(entries))[1] < 0
        ))
        self.assertEqual(negative, (8_606, 18_414, 22_684))
        self.assertEqual(len(add_sparse(*root.values())), 27)
        self.assertEqual(
            {coefficient for _, coefficient in add_sparse(*root.values())},
            {1},
        )

    def test_complete_incident_support_and_affine_class_census(self) -> None:
        census = self.census
        report = self.census_report
        self.assertEqual(census.incident_atom_record_count, 792)
        self.assertEqual(census.support_incidence_count, 864)
        self.assertEqual((census.one_demand_atom_count,
                          census.two_demand_atom_count), (720, 72))
        self.assertEqual(len(census.relations), 10_368)
        self.assertEqual(len({row.relation_id for row in census.relations}), 10_368)
        self.assertEqual(report["classes_per_embedded_support_histogram"], {
            8: 288,
            16: 504,
        })
        self.assertEqual(report["embedded_sign_system_shape_histogram"], {
            "variables_10/rank_6/nullity_4": 288,
            "variables_12/rank_7/nullity_5": 504,
        })
        self.assertTrue(all(
            not add_sparse(*(term.signed_entries for term in relation.terms))
            for relation in census.relations
        ))

    def test_exact_and_support_only_endpoint_partition_and_entry_wall(self) -> None:
        census = self.census
        report = self.census_report
        self.assertEqual(census.support_endpoint_query_count, 11_520)
        self.assertEqual(census.exact_endpoint_incidence_count, 1_440)
        self.assertEqual(len(census.incidences), 1_440)
        self.assertEqual(report["support_only_endpoint_query_count"], 10_080)
        self.assertEqual(
            census.support_endpoint_query_count,
            census.exact_endpoint_incidence_count
            + report["support_only_endpoint_query_count"],
        )
        self.assertEqual(report["entry_classification"], {
            "abstract_exact_incidence": 1_440,
        })
        self.assertEqual(report["applicability_reasons"], {
            "oriented_source_absent_from_signed_coordinate_block": 1_440,
        })
        self.assertEqual(report["direct_entry_count"], 0)
        self.assertTrue(report["direct_entry_census_complete"])
        self.assertFalse(report["chart_mediated_entry_claimed"])
        self.assertEqual(
            report["census_sha256"],
            "6227c165a4834bad66cd33a199b1a0ce6b97aa5fb8ac0ec30ad921870b156e47",
        )


if __name__ == "__main__":
    unittest.main()
