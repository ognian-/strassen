"""Focused discovery-atlas tests for Plan 23."""

from __future__ import annotations

from types import SimpleNamespace
import unittest

from u3_branch import stable_digest
from u3_plan20_ports import LiteralOperation
from u3_plan23_analysis import (
    ambiguity_atlas, residual_companion_atlas, route_pareto_atlas,
)
from test_plan23_search import Plan23OneConnectorTests


class Plan23AnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        Plan23OneConnectorTests.setUpClass()
        cls.fixture = Plan23OneConnectorTests

    def test_residual_atlas_retains_all_co_minimal_candidates(self) -> None:
        row = residual_companion_atlas(self.fixture.synthesis)
        self.assertTrue(row["synthesis_complete"])
        self.assertEqual(
            row["exact_target_candidate_count"],
            len(row["candidate_residual_rows"]),
        )
        self.assertEqual(row["minimum_missing_companion_count"], 1)
        self.assertGreater(row["co_minimal_candidate_count"], 0)
        self.assertGreater(row["full_witness_quotient_count"], 0)
        self.assertGreater(row["co_minimal_family_count"], 0)
        self.assertEqual(
            sum(len(item["candidate_ids"]) for item in row["classes"]),
            row["co_minimal_candidate_count"],
        )
        self.assertEqual(
            sum(len(item["candidate_ids"]) for item in row["families"]),
            row["co_minimal_candidate_count"],
        )
        self.assertEqual(
            {item["candidate_id"] for item in row["candidate_residual_rows"]},
            {
                item.candidate_id for item in self.fixture.synthesis.candidates
                if item.exact_zero and item.orientation == "toward_target"
                and item.match_disposition
                in {"exact_full_witness", "gauge_equivalent"}
            },
        )

    def test_same_prefix_ambiguity_is_an_exact_spanning_relation(self) -> None:
        witness = self.fixture.source_terms[0]
        operations = tuple(
            LiteralOperation(
                stable_digest(f"plan23-ambiguity-operation:{index}"),
                "tier1_producer_transport_composite",
                stable_digest(f"plan23-ambiguity-family:{index}"),
                (witness,), (witness,), "synthetic_ambiguity",
            )
            for index in range(2)
        )
        bindings = tuple(SimpleNamespace(
            binding_id=stable_digest(f"plan23-ambiguity-binding:{index}"),
            supplier_id=stable_digest(f"plan23-ambiguity-supplier:{index}"),
            operation_sequence=(operation,), operation=operation,
            supplier_kind="existing_service",
        ) for index, operation in enumerate(operations))
        replays = tuple(SimpleNamespace(
            binding_id=binding.binding_id,
            cut_id=stable_digest("plan23-ambiguity-cut"),
            prefix_state_key_id=stable_digest("plan23-common-prefix"),
        ) for binding in bindings)
        routes = SimpleNamespace(
            campaign_id=stable_digest("plan23-ambiguity-campaign"),
            bindings=bindings, replays=replays,
        )
        row = ambiguity_atlas(routes)
        self.assertEqual(row["spanning_relation_count"], 1)
        self.assertTrue(row["rows"][0]["coefficientwise_zero"])
        self.assertEqual(
            row["rows"][0]["difference_boundary_nonzero_cell_count"], 0,
        )
        self.assertTrue(
            row["rows"][0]["difference_required_witness_ids"]
        )
        self.assertTrue(
            row["rows"][0]["difference_produced_witness_ids"]
        )
        self.assertFalse(row["recursive_grammar_feed"])

    def test_pareto_retains_equal_scientific_ties(self) -> None:
        operation = self.fixture.connector_operation
        cut_id = stable_digest("plan23-pareto-cut")
        contract_id = stable_digest("plan23-pareto-contract")
        bindings = tuple(SimpleNamespace(
            binding_id=stable_digest(f"plan23-pareto-binding:{index}"),
            supplier_kind="existing_service", operation=operation,
            cut_id=cut_id, contract_id=contract_id,
        ) for index in range(2))
        replays = tuple(SimpleNamespace(
            binding_id=binding.binding_id,
            replay_id=stable_digest(f"plan23-pareto-replay:{index}"),
            prefix_sealed_anchor_preserved=True,
            prefix_protected_m_preserved=True,
            damaged_v_cells=(), result_weight=25, peak_weight=25,
        ) for index, binding in enumerate(bindings))
        routes = SimpleNamespace(
            campaign_id=stable_digest("plan23-pareto-campaign"),
            bindings=bindings, replays=replays,
        )
        cuts = (SimpleNamespace(
            cut_id=cut_id,
            visible_cooutput_terms=(self.fixture.connector_endpoint,),
        ),)
        row = route_pareto_atlas(routes, cuts)
        self.assertEqual(row["retained_count"], 2)
        self.assertTrue(row["scientific_ties_retained"])
        self.assertTrue(all(
            value["cut_id"] == cut_id
            and value["contract_id"] == contract_id
            and value["entrance_cooutput_context"][
                "visible_cooutput_witness_ids"
            ] == [self.fixture.connector_endpoint.term_sha256]
            for value in row["rows"]
        ))


if __name__ == "__main__":
    unittest.main()
