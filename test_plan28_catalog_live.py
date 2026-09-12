#!/usr/bin/env python3
"""Focused live-transfer tests for Plan 28's bounded causal families."""

from __future__ import annotations

from dataclasses import replace
import unittest

from plan17_records import term_sum
from plan28_bridge_records import BridgeNode
from u3_compiler import compile_columns
from u3_branch import stable_digest
from u3_flexible_lift import FLEXIBLE_PROFILES
from u3_plan14_blocks import (
    coordinate_block26_control, sheared_block26_control,
)
from u3_plan18_cover import witness_from_rank_one
from u3_plan28_catalog import (
    aggregate_flexible_closure_attempts, compile_port_catalog,
    discover_rectangular_transitions,
    dynamic_flexible_closure, flexible_closure_counts,
    recovered_integral_specialization,
    verify_flexible_closure_attempt,
    verify_rectangular_transition_evidence,
)
from u3_plan28_controls import rectangular_sector_family
from u3_plan28_decoder import scalar_decoder


class Plan28LiveCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sector = (0, 0, 1)
        cls.family = rectangular_sector_family(cls.sector)
        cls.decoder = scalar_decoder(cls.family)
        cls.zero = tuple(
            witness for _slot, witness in recovered_integral_specialization(
                cls.family, cls.decoder, (0,),
            )
        )
        cls.one = tuple(
            witness for _slot, witness in recovered_integral_specialization(
                cls.family, cls.decoder, (1,),
            )
        )

    def test_live_scan_recovers_points_and_reconstructs_joint_slots(self) -> None:
        discovery = discover_rectangular_transitions(
            self.zero + self.one, (self.one[0],),
        )
        self.assertEqual(len(discovery.nodes), 2)
        self.assertEqual(
            dict(discovery.matched_points)[self.sector], (0, 1),
        )
        for node, evidence in zip(
            discovery.nodes, discovery.evidence, strict=True,
        ):
            self.assertEqual(node.interface_width, 1)
            self.assertEqual(node.family_id, self.family.family_id)
            self.assertEqual(node.decoder_id, self.decoder.decoder_sha256)
            self.assertFalse(node.observational_byproducts)
            self.assertEqual(
                node.physical_cooutput_terms, node.produced_terms,
            )
            self.assertTrue(verify_rectangular_transition_evidence(
                evidence, node, self.zero + self.one, (self.one[0],),
            ))

        catalog = compile_port_catalog(
            literal_terms=self.zero + self.one,
            demand_terms=(self.one[0],),
        )
        self.assertEqual(catalog.decoded_nodes, discovery.nodes)
        self.assertEqual(catalog.bridge_nodes, discovery.nodes)
        self.assertEqual(
            catalog.transition_discovery.discovery_id,
            discovery.discovery_id,
        )

    def test_evidence_semantic_mutation_is_rejected(self) -> None:
        discovery = discover_rectangular_transitions(
            self.zero + self.one, (self.one[0],),
        )
        node, evidence = discovery.nodes[0], discovery.evidence[0]
        mutated = replace(
            evidence, target_demand_match_ids=("0" * 64,), evidence_id="",
        )
        object.__setattr__(mutated, "evidence_id", stable_digest(
            mutated._payload(),
        ))
        self.assertFalse(verify_rectangular_transition_evidence(
            mutated, node, self.zero + self.one, (self.one[0],),
        ))
        wrong_point = BridgeNode.create(
            operation_id=node.operation_id, role=node.role,
            required_terms=node.required_terms,
            produced_terms=node.produced_terms,
            resource_ids=node.resource_ids,
            provenance_ids=node.provenance_ids,
            observational_byproducts=node.observational_byproducts,
            physical_cooutput_terms=node.physical_cooutput_terms,
            joint_realization_id=node.joint_realization_id,
            interface_width=node.interface_width,
            family_id=node.family_id, decoder_id=node.decoder_id,
            source_parameters=node.source_parameters,
            target_parameters=((-1, 1),),
        )
        self.assertFalse(verify_rectangular_transition_evidence(
            evidence, wrong_point, self.zero + self.one, (self.one[0],),
        ))

    def test_dynamic_flexible_closure_is_real_and_guarded(self) -> None:
        self.assertEqual(aggregate_flexible_closure_attempts(()), ())
        coordinate = coordinate_block26_control()
        sheared = sheared_block26_control()
        records = compile_columns()
        reference = tuple(
            witness_from_rank_one(column, term)
            for column, term in zip(
                coordinate.indices, coordinate.decomposition.terms,
                strict=True,
            )
        )
        known = tuple(
            witness_from_rank_one(column, term)
            for column, term in zip(
                sheared.indices, sheared.decomposition.terms, strict=True,
            ) if records[column].profile not in FLEXIBLE_PROFILES
        )
        fixture_gauge_demanded = tuple(
            witness_from_rank_one(column, term)
            for column, term in zip(
                sheared.indices, sheared.decomposition.terms, strict=True,
            ) if records[column].profile in FLEXIBLE_PROFILES
        )
        # The shear fixture fixes a different factor gauge on its flexible
        # terms.  Derive the exact missing literals from the deterministic
        # absorption theorem rather than pretending aggregate equality makes
        # those gauges interchangeable.
        calibrated = dynamic_flexible_closure(
            reference_terms=reference, support_columns=sheared.indices,
            known_nonlinear_terms=known,
            nonlinear_residual_complete=True,
        )
        self.assertTrue(calibrated.applicable)
        demanded = calibrated.node.produced_terms
        gauge_mismatch = dynamic_flexible_closure(
            reference_terms=reference, support_columns=sheared.indices,
            known_nonlinear_terms=known,
            demanded_terms=fixture_gauge_demanded,
            nonlinear_residual_complete=True,
        )
        self.assertEqual(
            gauge_mismatch.reason, "lift_does_not_realize_demanded_terms",
        )
        self.assertFalse(gauge_mismatch.applicable)
        self.assertTrue(verify_flexible_closure_attempt(gauge_mismatch))
        success = dynamic_flexible_closure(
            reference_terms=reference, support_columns=sheared.indices,
            known_nonlinear_terms=known,
            demanded_terms=demanded,
            nonlinear_residual_complete=True,
        )
        self.assertTrue(success.applicable)
        self.assertTrue(success.lift_invoked)
        self.assertEqual(success.reason, "exact_flexible_closure")
        self.assertEqual(success.node.role, "flexible_closure")
        self.assertFalse(success.node.physical_cooutput_terms)
        self.assertEqual(success.reference_terms, tuple(sorted(
            reference, key=lambda row: (row.term_key, row.term_sha256),
        )))
        self.assertEqual(success.demanded_term_ids, tuple(sorted(
            row.term_sha256 for row in demanded
        )))
        self.assertEqual(success.demanded_entries, term_sum(demanded))
        self.assertEqual(success.lift_payload["lift_sha256"], success.lift_sha256)
        self.assertEqual(
            success.to_data()["result_node"]["node_id"], success.node.node_id,
        )
        self.assertTrue(verify_flexible_closure_attempt(success))

        premature = dynamic_flexible_closure(
            reference_terms=reference, support_columns=sheared.indices,
            known_nonlinear_terms=known,
            demanded_terms=demanded,
            nonlinear_residual_complete=False,
        )
        cooutput = dynamic_flexible_closure(
            reference_terms=reference, support_columns=sheared.indices,
            known_nonlinear_terms=known,
            demanded_terms=demanded,
            nonlinear_residual_complete=True,
            outstanding_physical_cooutputs=(reference[0],),
        )
        self.assertFalse(premature.lift_invoked)
        self.assertFalse(cooutput.lift_invoked)
        self.assertTrue(verify_flexible_closure_attempt(premature))
        self.assertTrue(verify_flexible_closure_attempt(cooutput))
        self.assertEqual(flexible_closure_counts((success, premature, cooutput)), (
            ("exact_flexible_closure", 1),
            ("nonlinear_residual_incomplete", 1),
            ("outstanding_physical_cooutputs", 1),
        ))
        aggregated = aggregate_flexible_closure_attempts((
            success, success, premature, cooutput,
        ))
        self.assertEqual(sum(row.multiplicity for row in aggregated), 4)
        self.assertEqual(flexible_closure_counts(aggregated), (
            ("exact_flexible_closure", 2),
            ("nonlinear_residual_incomplete", 1),
            ("outstanding_physical_cooutputs", 1),
        ))
        self.assertTrue(all(
            verify_flexible_closure_attempt(row) for row in aggregated
        ))

        # Re-hashing the outer row cannot turn a non-flexible literal into an
        # admissible absorption demand.
        mutated = replace(
            success, demanded_terms=(known[0],), attempt_id="",
        )
        object.__setattr__(mutated, "attempt_id", stable_digest(
            mutated._payload(),
        ))
        self.assertFalse(verify_flexible_closure_attempt(mutated))


if __name__ == "__main__":
    unittest.main()
