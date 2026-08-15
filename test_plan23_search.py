#!/usr/bin/env python3
"""Synthetic regressions for Plan 23's bounded one-connector grammar."""

from __future__ import annotations

import unittest
from types import SimpleNamespace
from unittest.mock import patch

from exact_linalg import Z
from plan22_records import SourceOwnerBinding, full_witness_class_id
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_anchor import BASE_CORNER
from u3_branch import stable_digest
from u3_plan20_ports import LiteralOperation
from u3_plan23_ingress import (
    ExistingService, _class_literal_operation, _service_class_id, _side_id,
)
from u3_plan18_cover import witness_from_rank_one
from u3_plan23_search import (
    MAX_SOURCE_READY_SUPPLIER_ARM_PAIRS,
    Plan23SearchError,
    SupplierBinding,
    SupplierRouteCampaign,
    SupplierRouteCursor,
    _entrance_cooutput_fate,
    _one_connector_join,
    _run,
    _supplier_bindings,
    compile_supplier_routes,
)
from u3_plan23_synthesis import (
    _oriented_terms,
    _sides,
    affine_signing_classes,
    compile_synthesis_shell,
)


def _service(
    operation: LiteralOperation, *, label: str,
) -> ExistingService:
    operation = _class_literal_operation(
        operation.required_terms, operation.produced_terms,
    )
    source_id = stable_digest(f"plan23-connector-source:{label}")
    provenance = (stable_digest(f"plan23-connector-provenance:{label}"),)
    required_id = _side_id(operation.required_terms)
    produced_id = _side_id(operation.produced_terms)
    return ExistingService(
        _service_class_id(operation), source_id, "z1_z2", 1, operation,
        required_id, produced_id, provenance,
    )


def _gauge_copy(witness):
    factors = (
        tuple(-value for value in witness.factors[0]),
        tuple(-value for value in witness.factors[1]),
        witness.factors[2],
    )
    return witness_from_rank_one(
        witness.column,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
    )


class Plan23OneConnectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        target_signing = affine_signing_classes(0, BASE_CORNER)[0]
        target_required, target_produced = _sides(
            _oriented_terms(target_signing, 1),
        )
        cls.target = next(row for row in target_produced if row.column == 9)
        cls.residual = next(row for row in target_required if row.column == 0)

        connector_signing = affine_signing_classes(1, BASE_CORNER)[0]
        connector_required, connector_produced = _sides(
            _oriented_terms(connector_signing, -1),
        )
        cls.source_terms = connector_required
        cls.connector_endpoint = next(
            row for row in connector_produced if row.column == 0
        )
        cls.connector_operation = LiteralOperation(
            stable_digest("plan23-synthetic-connector-operation"),
            "tier1_producer_transport_composite",
            stable_digest("plan23-synthetic-connector-family"),
            connector_required,
            connector_produced,
            "plan23-synthetic-one-connector-test",
        )
        cls.service = _service(cls.connector_operation, label="exact")

        cls.cut_id = stable_digest("plan23-one-connector-cut")
        cls.cut = SimpleNamespace(
            cut_id=cls.cut_id,
            missing_witness=cls.target,
            missing_witness_class_id=full_witness_class_id(cls.target),
            supporting_corners=(BASE_CORNER,),
            overlap_words=("222",),
        )
        source_bindings = tuple(
            SourceOwnerBinding(
                row, (f"connector-source:{ordinal}",), "synthetic",
            )
            for ordinal, row in enumerate(cls.source_terms)
        )
        cls.cut_atlas = SimpleNamespace(
            cuts=(cls.cut,),
            source_terms=cls.source_terms,
            source_owner_bindings=source_bindings,
            atlas_id=stable_digest("plan23-one-connector-cut-atlas"),
        )
        cls.contract = SimpleNamespace(
            contract_id=stable_digest("plan23-one-connector-contract"),
            cut_id=cls.cut_id,
            suffix_compatible=True,
        )
        cls.contract_atlas = SimpleNamespace(
            contracts=(cls.contract,),
            atlas_id=stable_digest("plan23-one-connector-contract-atlas"),
        )
        cls.synthesis = compile_synthesis_shell(
            cls.cut_atlas, cls.contract_atlas,
        )
        cls.candidate = next(
            row for row in cls.synthesis.candidates
            if row.atom_index == 0
            and row.match_disposition == "exact_full_witness"
            and row.orientation == "toward_target"
            and row.missing_from_source == (cls.residual,)
        )

    def test_exact_connector_is_a_two_step_source_ready_join(self) -> None:
        join = _one_connector_join(
            self.candidate, self.service, self.source_terms,
        )
        self.assertIsNotNone(join)
        assert join is not None
        self.assertEqual(join.endpoint_disposition,
                         "exact_full_witness")
        self.assertEqual(join.residual_witness_id,
                         self.residual.term_sha256)
        self.assertEqual(join.connector_endpoint_witness_id,
                         self.connector_endpoint.term_sha256)
        self.assertFalse(join.gauge_normalizations)
        self.assertEqual(join.peak_weight, 2)
        self.assertEqual(
            join.extra_produced_witness_ids,
            tuple(row.term_sha256
                  for row in self.candidate.extra_produced_terms),
        )
        self.assertIn(self.service.service_id, join.provenance_ids)
        self.assertIn(self.candidate.candidate_id, join.provenance_ids)
        self.assertTrue(join.to_data()["exact_zero_replayed"])
        self.assertTrue(join.to_data()["source_ready"])

    def test_route_fate_reads_cooutput_cancellation_from_poststate(self) -> None:
        demanded = (self.target, self.residual)
        cut = SimpleNamespace(visible_cooutput_terms=demanded)

        def transition(*live):
            return SimpleNamespace(
                reason="applied",
                after=SimpleNamespace(view=SimpleNamespace(terms=tuple(
                    SimpleNamespace(witness=row) for row in live
                ))),
            )

        requested, surviving, fate, reason = _entrance_cooutput_fate(
            cut, transition(self.target),
        )
        self.assertEqual(requested, tuple(sorted(
            row.term_sha256 for row in demanded
        )))
        self.assertEqual(surviving, (self.target.term_sha256,))
        self.assertEqual(fate, "partially_canceled")
        self.assertIsNone(reason)

        _, surviving, fate, _ = _entrance_cooutput_fate(cut, transition())
        self.assertEqual(surviving, ())
        self.assertEqual(fate, "all_canceled")

    def test_connector_may_pass_through_an_already_live_prerequisite(self) -> None:
        signing = next(
            row for row in affine_signing_classes(0, BASE_CORNER)
            if sum(term.presentation_sign == -1 for term in row.terms) == 2
            and any(term.column_index == 0 for term in row.terms)
        )
        required, produced = _sides(_oriented_terms(signing, 1))
        target = next(row for row in produced if row.column == 9)
        residual = next(row for row in required if row.column == 0)
        companion = next(row for row in required if row != residual)
        candidate = SimpleNamespace(
            candidate_id=stable_digest("plan23-pass-through-candidate"),
            shell_id=stable_digest("plan23-pass-through-shell"),
            support_id=stable_digest("plan23-pass-through-support"),
            match_disposition="exact_full_witness",
            orientation="toward_target",
            exact_zero=True,
            relation_weight=3,
            missing_from_source=(residual,),
            required_terms=required,
            produced_terms=produced,
            target_witness=target,
            extra_produced_terms=(),
            provenance_ids=(stable_digest("plan23-pass-through-provenance"),),
        )

        # The inherited relation supplies the sole missing residual while the
        # already-live companion crosses it unchanged.  This is still one
        # connector; exact sequential replay, not a boundary-edge count,
        # determines whether the composite is lawful.
        operation = LiteralOperation(
            stable_digest("plan23-pass-through-connector-operation"),
            "tier1_producer_transport_composite",
            stable_digest("plan23-pass-through-connector-family"),
            tuple(sorted(
                self.connector_operation.required_terms + (companion,),
                key=lambda row: row.term_key,
            )),
            tuple(sorted(
                self.connector_operation.produced_terms + (companion,),
                key=lambda row: row.term_key,
            )),
            "plan23-synthetic-pass-through-connector-test",
        )
        service = _service(operation, label="pass-through")
        source = self.connector_operation.required_terms + (companion,)
        join = _one_connector_join(candidate, service, source)

        self.assertIsNotNone(join)
        assert join is not None
        self.assertEqual(join.residual_witness_id, residual.term_sha256)
        self.assertEqual(join.endpoint_disposition, "exact_full_witness")
        self.assertIn(companion.term_sha256,
                      join.extra_produced_witness_ids)
        self.assertTrue(join.to_data()["exact_zero_replayed"])
        self.assertTrue(join.to_data()["source_ready"])

    def test_gauge_endpoint_gets_an_explicit_normalization_adapter(self) -> None:
        gauge_endpoint = _gauge_copy(self.connector_endpoint)
        self.assertNotEqual(gauge_endpoint, self.connector_endpoint)
        operation = LiteralOperation(
            stable_digest("plan23-synthetic-gauge-connector-operation"),
            "tier1_producer_transport_composite",
            stable_digest("plan23-synthetic-gauge-connector-family"),
            self.connector_operation.required_terms,
            (gauge_endpoint,),
            "plan23-synthetic-gauge-connector-test",
        )
        service = _service(operation, label="gauge")
        join = _one_connector_join(
            self.candidate, service, self.source_terms,
        )
        self.assertIsNotNone(join)
        assert join is not None
        self.assertEqual(join.endpoint_disposition, "gauge_equivalent")
        self.assertEqual(len(join.gauge_normalizations), 1)
        adapter = join.gauge_normalizations[0]
        self.assertEqual(adapter.stage, "target")
        self.assertEqual(adapter.required_witness_id,
                         self.residual.term_sha256)
        self.assertEqual(adapter.live_witness_id,
                         gauge_endpoint.term_sha256)
        self.assertEqual(
            join.to_data()["gauge_normalizations"][0]["adapter_id"],
            adapter.adapter_id,
        )

    def test_binding_uses_one_existing_service_and_no_generated_chain(self) -> None:
        ingress = SimpleNamespace(
            source_ready=(),
            services=(self.service,),
            atlas_id=stable_digest("plan23-one-connector-ingress"),
        )
        bindings = _supplier_bindings(
            self.cut_atlas, self.contract_atlas, ingress, self.synthesis,
        )
        joined = tuple(row for row in bindings
                       if row.supplier_kind
                       == "weight3_atom_one_connector")
        self.assertEqual(len(joined), 1)
        binding = joined[0]
        self.assertEqual(binding.route_kind,
                         "one_connector_then_weight3_atom")
        self.assertEqual(
            tuple(row.operation_id for row in binding.operation_sequence),
            (self.service.operation.operation_id,
             self.candidate.candidate_id),
        )
        self.assertEqual(binding.target_match_disposition,
                         "exact_full_witness")
        self.assertEqual(binding.connector_join.connector_service_id,
                         self.service.service_id)
        self.assertEqual(len(binding.operation_sequence), 2)

        cursor = SupplierRouteCursor.create(
            stable_digest([row.to_data() for row in bindings]), 0,
            bindings[0].binding_id, (), (), 0,
        )
        payload = {
            "schema": "plan23_supplier_route_campaign_v1",
            "cut_atlas_id": self.cut_atlas.atlas_id,
            "contract_atlas_id": self.contract_atlas.atlas_id,
            "existing_ingress_atlas_id": ingress.atlas_id,
            "synthesis_result_id": self.synthesis.result_id,
            "binding_ids": [row.binding_id for row in bindings],
            "replay_ids": [],
            "cursor": cursor.to_data(),
            "upstream_synthesis_complete": True,
        }
        campaign = SupplierRouteCampaign(
            self.cut_atlas.atlas_id, self.contract_atlas.atlas_id,
            ingress.atlas_id, self.synthesis.result_id, bindings, (), cursor,
            True, stable_digest(payload),
        )
        compact = campaign.to_data(include_rows=False)
        self.assertEqual(compact["one_connector_binding_count"], 1)
        self.assertEqual(
            compact["source_ready_supplier_arm_pair_count"],
            len({(row.supplier_kind, row.supplier_id, row.cut_id)
                 for row in bindings}),
        )
        self.assertEqual(
            compact["maximum_contracts_per_supplier_arm_pair"], 1,
        )
        self.assertEqual(
            compact["binding_route_kind_histogram"]
            ["one_connector_then_weight3_atom"],
            1,
        )
        self.assertEqual(
            compact["connector_endpoint_histogram"],
            {"exact_full_witness": 1},
        )

    def test_ungrounded_connector_and_capped_alphabet_are_rejected(self) -> None:
        self.assertIsNone(_one_connector_join(
            self.candidate, self.service, self.source_terms[:1],
        ))
        capped = compile_synthesis_shell(
            self.cut_atlas, self.contract_atlas,
            maximum_signing_candidates=1,
        )
        ingress = SimpleNamespace(
            source_ready=(), services=(self.service,),
            atlas_id=stable_digest("plan23-one-connector-capped-ingress"),
        )
        bindings = _supplier_bindings(
            self.cut_atlas, self.contract_atlas, ingress, capped,
        )
        self.assertFalse(tuple(
            row for row in bindings
            if row.supplier_kind == "weight3_atom_one_connector"
        ))

    def test_supplier_arm_ceiling_counts_supplier_kind(self) -> None:
        cut_id = stable_digest("plan23-pair-cap-cut")
        contract_id = stable_digest("plan23-pair-cap-contract")
        supplier_ids = tuple(
            stable_digest(f"plan23-pair-cap-supplier:{ordinal}")
            for ordinal in range(MAX_SOURCE_READY_SUPPLIER_ARM_PAIRS)
        )
        bindings = tuple(
            SimpleNamespace(
                supplier_kind="existing_service", supplier_id=supplier_id,
                cut_id=cut_id, contract_id=contract_id,
            )
            for supplier_id in supplier_ids
        ) + (
            # This shares supplier/cut identity with the first row but is a
            # different production kind, hence a distinct scientific pair.
            SimpleNamespace(
                supplier_kind="weight3_atom", supplier_id=supplier_ids[0],
                cut_id=cut_id, contract_id=contract_id,
            ),
        )
        with patch(
            "u3_plan23_search._supplier_bindings", return_value=bindings,
        ), self.assertRaisesRegex(
            Plan23SearchError, "supplier/arm pair ceiling exceeded",
        ):
            _run(None, None, None, None, None, maximum_attempts=0)

    def test_sixteen_contracts_are_one_supplier_arm_pair(self) -> None:
        contract_ids = tuple(
            stable_digest(f"plan23-pair-contract:{ordinal}")
            for ordinal in range(16)
        )
        bindings = tuple(sorted((
            SupplierBinding.create(
                supplier_kind="existing_service",
                supplier_id=self.service.service_id,
                cut_id=self.cut_id,
                contract_id=contract_id,
                operation=self.connector_operation,
                target_witness_id=self.residual.term_sha256,
                target_endpoint_witness_id=(
                    self.connector_endpoint.term_sha256
                ),
                target_match_disposition="exact_full_witness",
            )
            for contract_id in contract_ids
        ), key=lambda row: row.binding_id))
        cut_atlas = SimpleNamespace(
            atlas_id=stable_digest("plan23-pair-cut-atlas"),
            cuts=(SimpleNamespace(cut_id=self.cut_id),),
        )
        contract_atlas = SimpleNamespace(
            atlas_id=stable_digest("plan23-pair-contract-atlas"),
            contracts=tuple(SimpleNamespace(
                contract_id=contract_id, cut_id=self.cut_id,
            ) for contract_id in contract_ids),
        )
        ingress = SimpleNamespace(
            atlas_id=stable_digest("plan23-pair-ingress-atlas"),
        )
        synthesis = SimpleNamespace(
            result_id=stable_digest("plan23-pair-synthesis"), complete=True,
        )
        with patch(
            "u3_plan23_search._supplier_bindings", return_value=bindings,
        ):
            campaign = _run(
                cut_atlas, contract_atlas, ingress, synthesis, None,
                maximum_attempts=0,
            )
        report = campaign.to_data(include_rows=False)
        self.assertEqual(report["source_ready_supplier_arm_pair_count"], 1)
        self.assertEqual(report["maximum_contracts_per_supplier_arm_pair"], 16)

        seventeenth = SupplierBinding.create(
            supplier_kind="existing_service",
            supplier_id=self.service.service_id,
            cut_id=self.cut_id,
            contract_id=stable_digest("plan23-pair-contract:16"),
            operation=self.connector_operation,
            target_witness_id=self.residual.term_sha256,
            target_endpoint_witness_id=self.connector_endpoint.term_sha256,
            target_match_disposition="exact_full_witness",
        )
        with patch(
            "u3_plan23_search._supplier_bindings",
            return_value=tuple(sorted(
                bindings + (seventeenth,), key=lambda row: row.binding_id,
            )),
        ), self.assertRaisesRegex(
            Plan23SearchError, "sixteen declared continuations",
        ):
            _run(None, None, None, None, None, maximum_attempts=0)

    def test_route_cursor_binds_results_and_split_resume_equals_one_shot(
        self,
    ) -> None:
        contract_ids = tuple(
            stable_digest(f"plan23-resume-contract:{ordinal}")
            for ordinal in range(3)
        )
        bindings = tuple(sorted((
            SupplierBinding.create(
                supplier_kind="existing_service",
                supplier_id=self.service.service_id,
                cut_id=self.cut_id,
                contract_id=contract_id,
                operation=self.connector_operation,
                target_witness_id=self.residual.term_sha256,
                target_endpoint_witness_id=(
                    self.connector_endpoint.term_sha256
                ),
                target_match_disposition="exact_full_witness",
            )
            for contract_id in contract_ids
        ), key=lambda row: row.binding_id))
        cut_atlas = SimpleNamespace(
            atlas_id=stable_digest("plan23-resume-cut-atlas"),
            cuts=(SimpleNamespace(cut_id=self.cut_id),),
        )
        contract_atlas = SimpleNamespace(
            atlas_id=stable_digest("plan23-resume-contract-atlas"),
            contracts=tuple(SimpleNamespace(
                contract_id=contract_id, cut_id=self.cut_id,
            ) for contract_id in contract_ids),
        )
        ingress = SimpleNamespace(
            atlas_id=stable_digest("plan23-resume-ingress-atlas"),
        )
        synthesis = SimpleNamespace(
            result_id=stable_digest("plan23-resume-synthesis"), complete=True,
        )
        foundation = SimpleNamespace()

        def replay(binding, *_args):
            return SimpleNamespace(
                binding_id=binding.binding_id,
                replay_id=stable_digest({
                    "schema": "plan23-synthetic-retained-route-result",
                    "binding_id": binding.binding_id,
                }),
            )

        with patch(
            "u3_plan23_search._supplier_bindings", return_value=bindings,
        ), patch("u3_plan23_search._replay", side_effect=replay):
            capped = compile_supplier_routes(
                cut_atlas, contract_atlas, ingress, synthesis, foundation,
                maximum_attempts=1,
            )
            self.assertIsNotNone(capped.cursor)
            cursor = capped.cursor
            assert cursor is not None
            self.assertEqual(
                cursor.processed_result_prefix_sha256,
                stable_digest([
                    [row.binding_id, row.replay_id] for row in capped.replays
                ]),
            )
            resumed = compile_supplier_routes(
                cut_atlas, contract_atlas, ingress, synthesis, foundation,
                maximum_attempts=3, resume_cursor=cursor,
            )
            one_shot = compile_supplier_routes(
                cut_atlas, contract_atlas, ingress, synthesis, foundation,
                maximum_attempts=3,
            )
            self.assertEqual(resumed.campaign_id, one_shot.campaign_id)
            self.assertEqual(
                {(row.binding_id, row.replay_id) for row in resumed.replays},
                {(row.binding_id, row.replay_id) for row in one_shot.replays},
            )

            forged_payload = cursor._payload()
            forged_payload["processed_result_prefix_sha256"] = stable_digest([
                [capped.replays[0].binding_id,
                 stable_digest("plan23-forged-retained-result")],
            ])
            forged = SupplierRouteCursor(
                schedule_sha256=cursor.schedule_sha256,
                next_ordinal=cursor.next_ordinal,
                next_binding_id=cursor.next_binding_id,
                processed_prefix_sha256=cursor.processed_prefix_sha256,
                processed_result_prefix_sha256=forged_payload[
                    "processed_result_prefix_sha256"
                ],
                maximum_attempts=cursor.maximum_attempts,
                cursor_id=stable_digest(forged_payload),
            )
            with self.assertRaisesRegex(
                Plan23SearchError, "does not replay its exact prefix",
            ):
                compile_supplier_routes(
                    cut_atlas, contract_atlas, ingress, synthesis, foundation,
                    maximum_attempts=3, resume_cursor=forged,
                )


if __name__ == "__main__":
    unittest.main()
