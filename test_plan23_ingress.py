"""Focused endpoint, context, and ordering tests for Plan-23 ingress."""

from __future__ import annotations

from collections import Counter
import importlib.util
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from exact_linalg import Z
from plan18_records import DirectedExactRelation
from plan22_records import full_witness_class_id
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_plan18_cover import negate_witness, witness_from_rank_one
from u3_plan20_ports import LiteralOperation
from u3_plan23_ingress import (
    ExistingIngressAtlas, ExistingIngressIncidence, ExistingService,
    Plan23IngressError, _compile,
    _adapt_service_source,
    _context_application_reason, _endpoint_classification,
    _plan21_service_families,
    _service, _service_classes, compile_existing_ingress,
)


def _id(label: str) -> str:
    return stable_digest({"plan23-ingress-test": label})


def _literal_witness(column: int):
    record = compile_columns()[column]
    factors = tuple(tuple(
        1 if mask & (1 << index) else 0 for index in range(9)
    ) for mask in record.factor_support_masks)
    return witness_from_rank_one(column, RankOneTerm(
        MatrixFormat(3, 3, 3).tensor_space(Z), factors,
    ))


def _gauge_variant(witness):
    first, second, third = witness.factors
    return witness_from_rank_one(witness.column, RankOneTerm(
        MatrixFormat(3, 3, 3).tensor_space(Z),
        (tuple(-value for value in first),
         tuple(-value for value in second), third),
    ))


def _wrapped_directed_relation(witness, provenance_ids):
    directed_id = stable_digest({
        "schema": "plan18_directed_exact_relation_v1",
        "required": [[
            witness.term_key[0],
            [list(entry) for entry in witness.term_key[1]],
        ]],
        "produced": [[
            witness.term_key[0],
            [list(entry) for entry in witness.term_key[1]],
        ]],
    })
    relation = DirectedExactRelation(
        directed_id, _id("wrapped-directed-relation"),
        (witness,), (witness,), (_id("wrapped-move"),),
        ("synthetic",), tuple(sorted(set(provenance_ids))),
    )
    return LiteralOperation(
        relation.directed_id, "directed_relation", relation.relation_id,
        relation.required_terms, relation.produced_terms,
        "synthetic_wrapped_directed_relation", None, relation,
    )


def _identity_service(witness, label: str):
    operation = LiteralOperation(
        _id(f"operation:{label}"), "tier1_producer_transport_composite",
        _id(f"family:{label}"), (witness,), (witness,),
        "synthetic_plan23_ingress_test",
    )
    return _service(operation, source_kind="z1_z2", orientation=1)


def _witness_for_masks(masks: tuple[int, int, int]):
    record = next(
        row for row in compile_columns()
        if row.factor_support_masks == masks
    )
    return _literal_witness(record.index)


def _split_service(label: str):
    """Return ``e0 + e1 -> (e0+e1)`` on one factor support."""

    left = _witness_for_masks((1, 1, 1))
    right = _witness_for_masks((2, 1, 1))
    target = _witness_for_masks((3, 1, 1))
    operation = LiteralOperation(
        _id(f"operation:{label}"), "tier1_producer_transport_composite",
        _id(f"family:{label}"),
        tuple(sorted((left, right), key=lambda row: row.term_key)),
        (target,), "synthetic_plan23_ingress_split_test",
    )
    return left, right, target, _service(
        operation, source_kind="z1_z2", orientation=1,
    )


def _foundation(source, *, a_plus, x_plus, r1_minus=None):
    occurrences = tuple(SimpleNamespace(
        witness=row, owners=(f"owner:{index}",), origin="synthetic",
    ) for index, row in enumerate(source))
    roles = {
        "A_plus": a_plus, "X_plus": x_plus,
        "R1_minus": x_plus if r1_minus is None else r1_minus,
    }
    interface = SimpleNamespace(
        witness_for=lambda name: roles[name],
    )
    return SimpleNamespace(
        source_state=SimpleNamespace(view=SimpleNamespace(
            terms=occurrences, source_future_id=_id("source-future"),
        )),
        interface_atlas=interface,
    )


def _cut(target, label: str):
    return SimpleNamespace(cut_id=_id(f"cut:{label}"),
                           missing_witness=target)


def _contract(cut, label: str, *, protected=(), compatible: bool = True):
    return SimpleNamespace(
        contract_id=_id(f"contract:{label}"), cut_id=cut.cut_id,
        suffix_compatible=compatible,
        protected_source_witness_ids=tuple(sorted(protected)),
    )


def _compile_synthetic(cuts, contracts, foundation, services):
    cut_atlas = SimpleNamespace(
        atlas_id=_id("cut-atlas"), cuts=tuple(cuts),
    )
    contract_atlas = SimpleNamespace(
        atlas_id=_id("contract-atlas"), contracts=tuple(contracts),
    )
    with patch("u3_plan23_ingress._service_rows", return_value=(
        tuple(services), (), (("synthetic", len(services)),),
    )):
        return _compile(cut_atlas, contract_atlas, foundation)


class Plan23IngressSyntheticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.witnesses = tuple(_literal_witness(index) for index in range(8))

    def test_endpoint_classification_uses_full_factor_witnesses(self) -> None:
        target = self.witnesses[0]
        gauge = _gauge_variant(target)
        self.assertEqual(target.term_key, gauge.term_key)
        self.assertEqual(
            full_witness_class_id(target), full_witness_class_id(gauge),
        )
        self.assertEqual(
            _endpoint_classification(target, target), "exact_full_witness",
        )
        self.assertEqual(
            _endpoint_classification(target, gauge),
            "gauge_equivalent_full_witness",
        )
        self.assertIsNone(
            _endpoint_classification(target, negate_witness(target)),
        )

    def test_equal_sides_share_one_service_but_keep_every_source_row(self) -> None:
        witness = self.witnesses[0]
        operations = tuple(
            LiteralOperation(
                _id(f"provenance-operation:{index}"),
                "tier1_producer_transport_composite",
                _id("shared-provenance-family"),
                (witness,), (witness,), "synthetic_provenance_distinction",
            )
            for index in range(2)
        )
        adaptations = tuple(
            _adapt_service_source(
                operation, source_kind="z1_z2", orientation=orientation,
            )
            for operation in operations for orientation in (-1, 1)
        )
        retained = _service_classes(adaptations)
        self.assertEqual(len(adaptations), 4)
        self.assertEqual(len({row.adaptation_id for row in adaptations}), 4)
        self.assertEqual(len(retained), 1)
        self.assertEqual(
            {(row.source_id, row.orientation) for row in adaptations},
            {(operation.operation_id, orientation)
             for operation in operations for orientation in (-1, 1)},
        )
        self.assertEqual(
            retained[0].source_adaptation_ids,
            tuple(sorted(row.adaptation_id for row in adaptations)),
        )

    def test_opposite_pair_reduction_is_traced_after_raw_shape_census(
        self,
    ) -> None:
        canceling = self.witnesses[0]
        survivor = self.witnesses[1]
        opposite = negate_witness(canceling)
        value = SimpleNamespace(
            normal_form_id=_id("opposite-pair-source"),
            required_terms=(canceling, opposite, survivor),
            produced_terms=(survivor,), boundary_entries=(),
            identity=False, provenance_ids=(),
        )
        adaptation = _adapt_service_source(
            value, source_kind="plan21_closed_normal_form", orientation=1,
        )
        self.assertEqual(
            adaptation.raw_shape_disposition,
            "repeated_required_endpoint_not_coordinate_applicable",
        )
        self.assertEqual(
            adaptation.raw_required_collision_columns,
            ((canceling.column, 2),),
        )
        self.assertEqual(len(adaptation.canceled_opposite_witness_pairs), 1)
        self.assertEqual(
            adaptation.reduced_required_terms, (survivor,),
        )
        self.assertEqual(adaptation.reduced_produced_terms, (survivor,))
        self.assertEqual(
            adaptation.reduced_shape_disposition, "coordinate_executable",
        )
        self.assertIsNotNone(adaptation.service_id)
        services = _service_classes((adaptation,))
        self.assertEqual(len(services), 1)
        self.assertEqual(
            services[0].source_adaptation_ids, (adaptation.adaptation_id,),
        )

    def test_opposite_reduction_is_multiplicity_aware_and_reversal_safe(
        self,
    ) -> None:
        canceling = self.witnesses[0]
        opposite = negate_witness(canceling)
        survivor = self.witnesses[1]
        value = SimpleNamespace(
            normal_form_id=_id("opposite-multiplicity-source"),
            required_terms=(opposite, canceling, canceling, survivor),
            produced_terms=(canceling, survivor), boundary_entries=(),
            identity=False, provenance_ids=(),
        )
        forward = _adapt_service_source(
            value, source_kind="plan21_closed_normal_form", orientation=1,
        )
        reverse = _adapt_service_source(
            value, source_kind="plan21_closed_normal_form", orientation=-1,
        )
        self.assertEqual(len(forward.canceled_opposite_witness_pairs), 1)
        self.assertEqual(
            forward.reduced_required_terms, forward.reduced_produced_terms,
        )
        self.assertEqual(
            reverse.reduced_required_terms, forward.reduced_produced_terms,
        )
        self.assertEqual(
            reverse.reduced_produced_terms, forward.reduced_required_terms,
        )
        self.assertEqual(
            {row[0] for row in forward.canceled_opposite_witness_pairs},
            {"required"},
        )
        self.assertEqual(
            {row[0] for row in reverse.canceled_opposite_witness_pairs},
            {"produced"},
        )

    def test_nonopposite_same_column_witnesses_never_cancel(self) -> None:
        witness = _witness_for_masks((3, 1, 1))
        first, second, third = witness.factors
        nonzero = tuple(index for index, value in enumerate(first) if value)
        self.assertGreaterEqual(len(nonzero), 2)
        changed = list(first)
        changed[nonzero[1]] *= -1
        variant = witness_from_rank_one(witness.column, RankOneTerm(
            MatrixFormat(3, 3, 3).tensor_space(Z),
            (tuple(changed), second, third),
        ))
        self.assertEqual(witness.column, variant.column)
        self.assertNotEqual(witness.term_key, variant.term_key)
        self.assertNotEqual(negate_witness(witness).term_key, variant.term_key)
        value = SimpleNamespace(
            normal_form_id=_id("nonopposite-column-source"),
            required_terms=tuple(sorted(
                (witness, variant), key=lambda row: row.term_key,
            )),
            produced_terms=tuple(sorted(
                (witness, variant), key=lambda row: row.term_key,
            )),
            boundary_entries=(), identity=False, provenance_ids=(),
        )
        adaptation = _adapt_service_source(
            value, source_kind="plan21_closed_normal_form", orientation=1,
        )
        self.assertFalse(adaptation.canceled_opposite_witness_pairs)
        self.assertEqual(
            adaptation.reduced_shape_disposition,
            "repeated_required_endpoint_not_coordinate_applicable",
        )
        self.assertIsNone(adaptation.service_id)

    def test_same_sign_multiplicity_remains_indexed_but_inapplicable(
        self,
    ) -> None:
        witness = self.witnesses[0]
        gauge = _gauge_variant(witness)
        value = SimpleNamespace(
            normal_form_id=_id("same-sign-multiset-source"),
            required_terms=(witness, gauge),
            produced_terms=(gauge, witness), boundary_entries=(),
            identity=False, provenance_ids=(),
        )
        adaptation = _adapt_service_source(
            value, source_kind="plan21_closed_normal_form", orientation=1,
        )
        self.assertEqual(
            adaptation.raw_shape_disposition,
            "repeated_required_endpoint_not_coordinate_applicable",
        )
        self.assertEqual(
            adaptation.reduced_shape_disposition,
            "repeated_required_endpoint_not_coordinate_applicable",
        )
        self.assertFalse(adaptation.canceled_opposite_witness_pairs)
        self.assertIsNone(adaptation.service_id)
        self.assertFalse(adaptation.coordinate_executable)
        self.assertEqual(_service_classes((adaptation,)), ())
        payload = adaptation.to_data(include_terms=True)
        self.assertEqual(
            payload["raw_required_witness_ids"],
            [row.term_sha256 for row in adaptation.raw_required_terms],
        )
        self.assertTrue(payload["exact_729_replay"])

    def test_legacy_provenance_handles_are_preserved_and_normalized(
        self,
    ) -> None:
        witness = self.witnesses[0]
        native_id = _id("native-provenance")
        orientation_handle = f"{native_id}:1"
        label_handle = "P-L0-synthetic-legacy-label"
        value = SimpleNamespace(
            normal_form_id=_id("legacy-provenance-source"),
            required_terms=(witness,), produced_terms=(witness,),
            boundary_entries=(), identity=False,
            provenance_ids=(orientation_handle, label_handle, native_id),
        )
        adaptations = tuple(
            _adapt_service_source(
                value, source_kind="z1_z2", orientation=orientation,
            )
            for orientation in (-1, 1)
        )
        expected_bindings = tuple(sorted((
            (orientation_handle, stable_digest({
                "schema": "plan23_legacy_provenance_handle_v1",
                "raw_handle": orientation_handle,
            })),
            (label_handle, stable_digest({
                "schema": "plan23_legacy_provenance_handle_v1",
                "raw_handle": label_handle,
            })),
        )))
        for adaptation in adaptations:
            self.assertEqual(
                adaptation.legacy_provenance_bindings, expected_bindings,
            )
            self.assertIn(native_id, adaptation.provenance_ids)
            self.assertNotIn(orientation_handle, adaptation.provenance_ids)
            self.assertNotIn(label_handle, adaptation.provenance_ids)
            self.assertTrue(
                {stable_id for _raw, stable_id in expected_bindings}
                <= set(adaptation.provenance_ids)
            )
            payload = adaptation.to_data()
            self.assertEqual(
                payload["schema"],
                "plan23_existing_service_adaptation_v2",
            )
            self.assertEqual(
                payload["legacy_provenance_bindings"],
                [list(row) for row in expected_bindings],
            )
        services = _service_classes(adaptations)
        self.assertEqual(len(services), 1)
        self.assertFalse(
            {orientation_handle, label_handle}
            & set(services[0].provenance_ids)
        )
        self.assertTrue(
            {stable_id for _raw, stable_id in expected_bindings}
            <= set(services[0].provenance_ids)
        )

    def test_empty_or_nonstring_provenance_handle_is_rejected(self) -> None:
        witness = self.witnesses[0]
        for ordinal, bad_value in enumerate(("", 17)):
            value = SimpleNamespace(
                normal_form_id=_id(f"bad-provenance-source-{ordinal}"),
                required_terms=(witness,), produced_terms=(witness,),
                boundary_entries=(), identity=False,
                provenance_ids=(bad_value,),
            )
            with self.assertRaisesRegex(
                Plan23IngressError, "empty or non-string",
            ):
                _adapt_service_source(
                    value, source_kind="z1_z2", orientation=1,
                )

    def test_wrapped_directed_relation_provenance_is_not_erased(self) -> None:
        witness = self.witnesses[0]
        native_id = _id("wrapped-native-provenance")
        legacy_handle = "open:transport:synthetic-wrapped-provenance"
        operation = _wrapped_directed_relation(
            witness, (native_id, legacy_handle),
        )
        adaptation = _adapt_service_source(
            operation, source_kind="plan20_relation", orientation=1,
        )
        expected_stable_id = stable_digest({
            "schema": "plan23_legacy_provenance_handle_v1",
            "raw_handle": legacy_handle,
        })
        self.assertEqual(
            adaptation.legacy_provenance_bindings,
            ((legacy_handle, expected_stable_id),),
        )
        self.assertTrue({
            operation.operation_id, native_id, expected_stable_id,
        } <= set(adaptation.provenance_ids))
        self.assertNotIn(legacy_handle, adaptation.provenance_ids)

        hostile = _wrapped_directed_relation(witness, (17,))
        with self.assertRaisesRegex(
            Plan23IngressError, "empty or non-string",
        ):
            _adapt_service_source(
                hostile, source_kind="plan20_relation", orientation=1,
            )

    def test_atlas_rejects_forged_service_source_aggregate(self) -> None:
        witness = self.witnesses[0]
        operation = LiteralOperation(
            _id("aggregate-source-operation"),
            "tier1_producer_transport_composite",
            _id("aggregate-source-family"), (witness,), (witness,),
            "synthetic_aggregate_source_test",
        )
        adaptations = tuple(sorted((
            _adapt_service_source(
                operation, source_kind="z1_z2", orientation=-1,
            ),
            _adapt_service_source(
                operation, source_kind="z1_z2", orientation=1,
            ),
        ), key=lambda row: row.adaptation_id))
        service = _service_classes(adaptations)[0]
        cut_id = _id("aggregate-cut-atlas")
        contract_id = _id("aggregate-contract-atlas")
        source_id = _id("aggregate-source-future")
        payload = {
            "schema": "plan23_existing_ingress_atlas_v1",
            "cut_atlas_id": cut_id,
            "contract_atlas_id": contract_id,
            "source_future_id": source_id,
            "service_ids": [service.service_id],
            "adaptation_ids": [row.adaptation_id for row in adaptations],
            "incidence_ids": [],
            "raw_source_counts": [["z1_z2", 1]],
        }
        atlas = ExistingIngressAtlas(
            cut_id, contract_id, source_id, (service,), adaptations, (),
            (("z1_z2", 1),), stable_digest(payload),
        )
        self.assertEqual(atlas.services, (service,))

        forged = ExistingService(
            service.service_id, _id("forged-aggregate-source"),
            service.source_kind, service.orientation, service.operation,
            service.required_side_id, service.produced_side_id,
            service.provenance_ids, service.source_adaptation_ids,
        )
        with self.assertRaisesRegex(Plan23IngressError, "malformed"):
            ExistingIngressAtlas(
                cut_id, contract_id, source_id, (forged,), adaptations, (),
                (("z1_z2", 1),), stable_digest(payload),
            )

    def test_gauge_source_is_accepted_but_cannot_evade_live_protection(
        self,
    ) -> None:
        left, right, target, service = _split_service("gauge-protection")
        live_left = _gauge_variant(left)
        cut = _cut(target, "gauge-protection")
        protected = _contract(
            cut, "gauge-protected",
            protected=(live_left.term_sha256,),
        )
        clear = _contract(cut, "gauge-clear")
        a_plus, x_plus = self.witnesses[6:8]
        atlas = _compile_synthetic(
            (cut,), (protected, clear),
            _foundation(
                (live_left, right), a_plus=a_plus, x_plus=x_plus,
            ),
            (service,),
        )
        by_status = {row.source_status: row for row in atlas.incidences}
        self.assertEqual(set(by_status), {
            "protected_context_conflict", "source_ready",
        })
        expected_resolution = ((left.term_sha256, live_left.term_sha256),)
        self.assertEqual(
            by_status["source_ready"].source_gauge_resolutions,
            expected_resolution,
        )
        self.assertFalse(by_status["source_ready"].missing_source_witness_ids)
        self.assertEqual(
            by_status["protected_context_conflict"]
            .protected_context_conflict_ids,
            (live_left.term_sha256,),
        )
        self.assertEqual(
            by_status["protected_context_conflict"].source_gauge_resolutions,
            expected_resolution,
        )

    def test_literal_context_rejects_restored_protected_owner_expansion(
        self,
    ) -> None:
        protected, named_m = self.witnesses[:2]

        def occurrence(witness, owners):
            return SimpleNamespace(
                witness=witness, term_key=witness.term_key,
                owners=tuple(owners), origin="synthetic",
            )

        source_view = SimpleNamespace(terms=(
            occurrence(protected, ("protected-owner",)),
            occurrence(named_m, ("m-owner",)),
        ))
        after_view = SimpleNamespace(terms=(
            occurrence(protected, ("foreign-owner", "protected-owner")),
            occurrence(named_m, ("m-owner",)),
        ))
        source_state = SimpleNamespace(view=source_view)
        after_state = SimpleNamespace(view=after_view)
        foundation = SimpleNamespace(source_state=source_state)
        contract = SimpleNamespace(
            chart_resource_ids=(),
            protected_source_witness_ids=(protected.term_sha256,),
        )
        service = _identity_service(protected, "protected-owner-expansion")
        transition = SimpleNamespace(after=after_state, reason="applied")
        with (
            patch(
                "u3_plan23_ingress.ExactContextState.create",
                return_value=source_state,
            ),
            patch(
                "u3_plan23_ingress.apply_context_operation",
                return_value=transition,
            ),
            patch(
                "u3_plan21_grammar.compile_named_bindings",
                return_value=SimpleNamespace(m=named_m),
            ),
            patch(
                "u3_plan23_ingress.fixed_anchor",
                return_value=SimpleNamespace(indices=()),
            ),
        ):
            reason = _context_application_reason(
                foundation, service, contract,
            )
        self.assertEqual(reason, "protected_source_owner_changed")

    def test_circular_dependency_precedes_protected_and_missing(self) -> None:
        left, _right, target, service = _split_service("circular")
        x_plus = self.witnesses[7]
        cut = _cut(target, "circular")
        contract = _contract(
            cut, "circular", protected=(left.term_sha256,),
        )
        atlas = _compile_synthetic(
            (cut,), (contract,),
            _foundation((), a_plus=left, x_plus=x_plus), (service,),
        )
        self.assertEqual(len(atlas.incidences), 1)
        row = atlas.incidences[0]
        self.assertEqual(row.source_status,
                         "circular_downstream_dependency")
        self.assertEqual(row.circular_downstream_witness_ids,
                         (left.term_sha256,))
        self.assertEqual(row.protected_context_conflict_ids,
                         (left.term_sha256,))
        self.assertIn(left.term_sha256, row.missing_source_witness_ids)

    def test_protected_conflict_precedes_an_ordinary_missing_source(self) -> None:
        left, _right, target, service = _split_service("protected")
        a_plus, x_plus = self.witnesses[6:8]
        cut = _cut(target, "protected")
        contract = _contract(
            cut, "protected", protected=(left.term_sha256,),
        )
        atlas = _compile_synthetic(
            (cut,), (contract,),
            _foundation((), a_plus=a_plus, x_plus=x_plus),
            (service,),
        )
        row = atlas.incidences[0]
        self.assertEqual(row.source_status, "protected_context_conflict")
        self.assertFalse(row.circular_downstream_witness_ids)
        self.assertTrue(row.protected_context_conflict_ids)
        self.assertTrue(row.missing_source_witness_ids)

    def test_r1_requirement_is_a_circular_downstream_dependency(self) -> None:
        left, _right, target, service = _split_service("r1-circular")
        a_plus, x_plus = self.witnesses[6:8]
        cut = _cut(target, "r1-circular")
        contract = _contract(cut, "r1-circular")
        atlas = _compile_synthetic(
            (cut,), (contract,),
            _foundation(
                (), a_plus=a_plus, x_plus=x_plus, r1_minus=left,
            ),
            (service,),
        )
        self.assertEqual(
            atlas.incidences[0].source_status,
            "circular_downstream_dependency",
        )

    def test_protection_is_classified_per_contract_not_union_widened(self) -> None:
        left, right, target, service = _split_service("per-contract")
        a_plus, x_plus = self.witnesses[6:8]
        cut = _cut(target, "per-contract")
        protected = _contract(
            cut, "per-contract-protected",
            protected=(left.term_sha256,),
        )
        clear = _contract(cut, "per-contract-clear")
        atlas = _compile_synthetic(
            (cut,), (protected, clear),
            _foundation(
                (left, right), a_plus=a_plus, x_plus=x_plus,
                r1_minus=x_plus,
            ),
            (service,),
        )
        by_status = {row.source_status: row for row in atlas.incidences}
        self.assertEqual(set(by_status), {
            "protected_context_conflict", "source_ready",
        })
        self.assertEqual(
            by_status["protected_context_conflict"].contract_ids,
            (protected.contract_id,),
        )
        self.assertEqual(
            by_status["source_ready"].contract_ids,
            (clear.contract_id,),
        )

    def test_source_ready_requires_every_literal_source_and_no_conflict(self) -> None:
        target, a_plus, x_plus = self.witnesses[:3]
        cut = _cut(target, "ready")
        contract = _contract(cut, "ready")
        atlas = _compile_synthetic(
            (cut,), (contract,),
            _foundation((target,), a_plus=a_plus, x_plus=x_plus),
            (_identity_service(target, "ready"),),
        )
        row = atlas.incidences[0]
        self.assertTrue(row.source_ready)
        self.assertFalse(row.missing_source_witness_ids)
        self.assertFalse(row.protected_context_conflict_ids)
        self.assertFalse(row.circular_downstream_witness_ids)

    def test_recomputed_id_cannot_hide_a_nonready_incidence(self) -> None:
        target, a_plus, x_plus = self.witnesses[:3]
        cut = _cut(target, "forgery")
        contract = _contract(cut, "forgery")
        atlas = _compile_synthetic(
            (cut,), (contract,),
            _foundation((), a_plus=a_plus, x_plus=x_plus),
            (_identity_service(target, "forgery"),),
        )
        row = atlas.incidences[0]
        self.assertEqual(row.source_status, "source_missing")
        payload = row._payload()
        payload["source_status"] = "source_ready"
        with self.assertRaisesRegex(Plan23IngressError, "malformed"):
            ExistingIngressIncidence(
                stable_digest(payload), row.cut_id, row.contract_ids,
                row.missing_witness, row.service,
                row.endpoint_classification, "source_ready",
                row.missing_source_witness_ids,
                row.protected_context_conflict_ids,
                row.circular_downstream_witness_ids,
                row.source_gauge_resolutions,
                row.context_application_reason,
                row.extra_produced_witness_ids,
            )

    def test_input_order_does_not_change_the_ingress_atlas(self) -> None:
        first, second, a_plus, x_plus = self.witnesses[:4]
        cuts = (_cut(first, "first"), _cut(second, "second"))
        contracts = (
            _contract(cuts[0], "first"),
            _contract(cuts[1], "second"),
        )
        services = (
            _identity_service(first, "first"),
            _identity_service(second, "second"),
        )
        foundation = _foundation(
            (first, second), a_plus=a_plus, x_plus=x_plus,
        )
        forward = _compile_synthetic(
            cuts, contracts, foundation, services,
        )
        reverse = _compile_synthetic(
            tuple(reversed(cuts)), tuple(reversed(contracts)), foundation,
            tuple(reversed(services)),
        )
        self.assertEqual(forward.atlas_id, reverse.atlas_id)
        self.assertEqual(
            tuple(row.incidence_id for row in forward.incidences),
            tuple(row.incidence_id for row in reverse.incidences),
        )


@unittest.skipUnless(
    importlib.util.find_spec("u3_plan23_cuts") is not None,
    "live Plan-23 cut compiler is not available yet",
)
class Plan23IngressLiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        from u3_plan22_actions import compile_action_census
        from u3_plan22_context import compile_context_foundation
        from u3_plan22_interfaces import compile_interface_atlas
        from u3_plan23_contracts import compile_hole_contracts
        from u3_plan23_cuts import compile_cut_atlas

        cls.interface = compile_interface_atlas()
        cls.foundation = compile_context_foundation(
            cls.interface, compile_action_census(),
        )
        cls.cuts = compile_cut_atlas(
            interface_atlas=cls.interface,
            source_state=cls.foundation.source_state,
        )
        cls.contracts = compile_hole_contracts(cls.cuts, cls.foundation)
        cls.atlas = compile_existing_ingress(
            cls.cuts, cls.contracts, cls.foundation,
        )

    def test_every_incidence_has_an_exact_factor_endpoint(self) -> None:
        for row in self.atlas.incidences:
            classifications = tuple(filter(None, (
                _endpoint_classification(row.missing_witness, witness)
                for witness in row.service.operation.produced_terms
            )))
            self.assertTrue(classifications)
            expected = (
                "exact_full_witness"
                if "exact_full_witness" in classifications
                else "gauge_equivalent_full_witness"
            )
            self.assertEqual(row.endpoint_classification, expected)

    def test_source_status_fields_replay_the_declared_precedence(self) -> None:
        for row in self.atlas.incidences:
            expected = (
                "circular_downstream_dependency"
                if row.circular_downstream_witness_ids
                else "protected_context_conflict"
                if row.protected_context_conflict_ids
                else "source_missing"
                if row.missing_source_witness_ids
                else "coordinate_context_blocked"
                if row.context_application_reason != "applied"
                else "source_ready"
            )
            self.assertEqual(row.source_status, expected)

    def test_existing_ingress_is_an_index_not_a_new_closure_search(self) -> None:
        report = self.atlas.to_data(include_rows=True)
        self.assertFalse(report["closure_search_performed"])
        self.assertFalse(report["raw_open_presentation_promoted"])
        self.assertEqual(report["source_ready_count"],
                         len(self.atlas.source_ready))

    def test_plan21_difference_and_nonalias_descendant_shelves_are_separate(
        self,
    ) -> None:
        counts = dict(self.atlas.raw_source_counts)
        self.assertEqual(counts["plan21_same_boundary_difference"], 595)
        self.assertEqual(counts["plan21_closed_normal_form"], 681)
        kinds = {row.source_kind for row in self.atlas.adaptations}
        self.assertTrue({
            "plan21_same_boundary_difference",
            "plan21_closed_normal_form",
        } <= kinds)

        differences, descendants = _plan21_service_families()
        expected = set()
        for kind, values in (
            ("plan21_same_boundary_difference", differences),
            ("plan21_closed_normal_form", descendants),
        ):
            for value in values:
                expected.update((kind, value.normal_form_id, orientation)
                                for orientation in (-1, 1))
        actual = {
            (row.source_kind, row.source_id, row.orientation)
            for row in self.atlas.adaptations
            if row.source_kind in {
                "plan21_same_boundary_difference",
                "plan21_closed_normal_form",
            }
        }
        self.assertEqual(actual, expected)
        self.assertTrue(all(
            type(row.operation) is LiteralOperation
            for row in self.atlas.services
        ))

        forward_descendants = tuple(
            row for row in self.atlas.adaptations
            if row.source_kind == "plan21_closed_normal_form"
            and row.orientation == 1
        )
        self.assertEqual(len(forward_descendants), 681)
        self.assertEqual(dict(Counter(
            row.raw_shape_disposition for row in forward_descendants
        )), {
            "coordinate_executable": 613,
            "repeated_required_endpoint_not_coordinate_applicable": 66,
            "repeated_produced_endpoint_collision": 2,
        })

    def test_plan21_normal_form_leaf_and_zero_step_provenance_is_retained(
        self,
    ) -> None:
        differences, descendants = _plan21_service_families()
        adaptations = {
            (row.source_kind, row.source_id, row.orientation): row
            for row in self.atlas.adaptations
            if row.source_kind in {
                "plan21_same_boundary_difference",
                "plan21_closed_normal_form",
            }
        }
        checked = 0
        for kind, values in (
            ("plan21_same_boundary_difference", differences),
            ("plan21_closed_normal_form", descendants),
        ):
            for value in values:
                expected = tuple(sorted(set(
                    (value.normal_form_id,)
                    + tuple(row for row, _sign in value.leaf_orientations)
                    + tuple(value.zero_step_ids)
                )))
                for orientation in (-1, 1):
                    adaptation = adaptations[
                        (kind, value.normal_form_id, orientation)
                    ]
                    self.assertEqual(adaptation.provenance_ids, expected)
                    checked += 1
        self.assertEqual(checked, 2 * len(differences + descendants))

    def test_live_cut_and_service_order_is_invariant(self) -> None:
        reverse_cuts = SimpleNamespace(
            atlas_id=self.cuts.atlas_id,
            cuts=tuple(reversed(self.cuts.cuts)),
        )
        reverse_contracts = SimpleNamespace(
            atlas_id=self.contracts.atlas_id,
            contracts=tuple(reversed(self.contracts.contracts)),
        )
        with patch("u3_plan23_ingress._service_rows", return_value=(
            tuple(reversed(self.atlas.services)),
            self.atlas.adaptations,
            self.atlas.raw_source_counts,
        )):
            reordered = _compile(
                reverse_cuts, reverse_contracts, self.foundation,
            )
        self.assertEqual(reordered.atlas_id, self.atlas.atlas_id)
        self.assertEqual(
            tuple(row.incidence_id for row in reordered.incidences),
            tuple(row.incidence_id for row in self.atlas.incidences),
        )


if __name__ == "__main__":
    unittest.main()
