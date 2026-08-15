#!/usr/bin/env python3
"""Independent and hostile checks for the Plan-23 apoly acceptance layer."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
import unittest

import plan23_apoly_check as checker
from u3_branch import stable_digest


def _identifier(label: str) -> str:
    return stable_digest({"plan23-apoly-test": label})


def _literal_witness(column: int):
    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_compiler import compile_columns
    from u3_plan18_cover import witness_from_rank_one

    record = compile_columns()[column]
    factors = tuple(tuple(
        1 if mask & (1 << index) else 0 for index in range(9)
    ) for mask in record.factor_support_masks)
    return witness_from_rank_one(column, RankOneTerm(
        MatrixFormat(3, 3, 3).tensor_space(Z), factors,
    ))


def _wrapped_directed_relation(witness, provenance_ids):
    from plan18_records import DirectedExactRelation
    from u3_plan20_ports import LiteralOperation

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
        directed_id, _identifier("wrapped-directed-relation"),
        (witness,), (witness,), (_identifier("wrapped-move"),),
        ("synthetic",), tuple(sorted(set(provenance_ids))),
    )
    return LiteralOperation(
        relation.directed_id, "directed_relation", relation.relation_id,
        relation.required_terms, relation.produced_terms,
        "synthetic_wrapped_directed_relation", None, relation,
    )


def _manifest_payload() -> dict[str, object]:
    return {
        "kind": "plan23_manifest_report", "schema_version": 1,
        "status": "frozen_bounded_scope",
        "active_source_future_id": (
            "00073c6b5abf48f49c978f01c16454c8e873d2a84ece326856a335e271f4d29a"
        ),
        "structural_domain": {
            "A_entrance_cuts": 7, "pairwise_A_star_relations": 21,
            "hole_contracts": 112, "relation_weight": 3,
            "new_relations_per_route": 1,
            "existing_connectors_per_route": 1,
        },
        "resource_ceilings": {
            "support_rows": 24_000,
            "retained_incident_supports": 2_000,
            "signing_candidates": 250_000,
            "source_ready_supplier_arm_pairs": 10_000,
            "supplier_route_attempts": 160_000,
            "peak_live_weight": 32,
            "serialized_output_bytes": 1 << 30,
        },
        "excluded": [
            "weight4_relation_generation",
            "second_new_atom_composition",
            "same_shell_BFS",
            "unrestricted_221_211_111_shells",
            "native_U3_kernel_completeness",
            "post_hit_H_root_saturation",
            "rank23_absence",
            "generation_connectivity_confluence_or_optimality",
        ],
        "apoly": {
            "command": (
                "/home/ogi/miniforge3/bin/conda run --no-capture-output "
                "-n apoly python -B -m unittest -v test_plan23_apoly.py"
            ),
            "mode": "read_only_independent_checker",
            "neighbor_repository_writes_allowed": False,
        },
        "producer_started": False,
    }


def _signed_manifest(payload: dict[str, object]) -> dict[str, object]:
    return {**payload, "manifest_sha256": stable_digest(payload)}


def _empty_route_report() -> dict[str, object]:
    payload = {
        "schema": "plan23_supplier_route_campaign_v1",
        "cut_atlas_id": _identifier("cut-atlas"),
        "contract_atlas_id": _identifier("contract-atlas"),
        "existing_ingress_atlas_id": _identifier("ingress-atlas"),
        "synthesis_result_id": _identifier("synthesis"),
        "binding_ids": [], "replay_ids": [], "cursor": None,
        "upstream_synthesis_complete": True,
    }
    return {
        **payload, "campaign_id": stable_digest(payload), "complete": True,
        "binding_count": 0, "processed_binding_count": 0,
        "outcome_histogram": {}, "failed_stage_histogram": {},
        "binding_route_kind_histogram": {},
        "replay_route_kind_histogram": {},
        "one_connector_binding_count": 0,
        "one_connector_replay_count": 0,
        "connector_endpoint_histogram": {},
        "declared_connector_gauge_adapter_count": 0,
        "applied_route_gauge_resolution_count": 0,
        "strict_repair_count": 0, "closed_target_count": 0,
        "binding_summary_rows": [], "replay_summary_rows": [],
        "bindings": [], "replays": [],
    }


class Plan23ApolyCheapTests(unittest.TestCase):
    def test_checker_has_no_plan23_scientific_producer_imports(self) -> None:
        source = Path(checker.__file__).read_text(encoding="utf-8")
        for module in (
            "u3_plan23_cuts", "u3_plan23_ingress",
            "u3_plan23_synthesis", "u3_plan23_search",
        ):
            self.assertNotIn(f"import {module}", source)
            self.assertNotIn(f"from {module} import", source)

    def test_ingress_adaptation_replays_raw_multisets_and_exact_quotient(
        self,
    ) -> None:
        from u3_plan18_cover import negate_witness

        canceling = _literal_witness(0)
        survivor = _literal_witness(1)
        source = SimpleNamespace(
            normal_form_id=_identifier("opposite-pair-source"),
            required_terms=(canceling, negate_witness(canceling), survivor),
            produced_terms=(survivor,), boundary_entries=(),
            identity=False, provenance_ids=(),
        )
        row = checker._adapt_independent_service(
            source, "plan21_closed_normal_form", 1,
        )
        self.assertEqual(
            row.raw_shape_disposition,
            "repeated_required_endpoint_not_coordinate_applicable",
        )
        self.assertEqual(
            row.raw_required_collision_columns, ((canceling.column, 2),),
        )
        self.assertEqual(len(row.canceled_opposite_witness_pairs), 1)
        self.assertEqual(row.reduced_required_terms, (survivor,))
        self.assertEqual(row.reduced_produced_terms, (survivor,))
        self.assertEqual(
            row.reduced_shape_disposition, "coordinate_executable",
        )
        self.assertIsNotNone(row.service_id)

        repeated = SimpleNamespace(
            normal_form_id=_identifier("same-sign-repetition"),
            required_terms=(survivor, survivor),
            produced_terms=(survivor, survivor), boundary_entries=(),
            identity=False, provenance_ids=(),
        )
        blocked = checker._adapt_independent_service(
            repeated, "plan21_closed_normal_form", 1,
        )
        self.assertFalse(blocked.canceled_opposite_witness_pairs)
        self.assertEqual(
            blocked.reduced_shape_disposition,
            "repeated_required_endpoint_not_coordinate_applicable",
        )
        self.assertIsNone(blocked.service_id)

    def test_ingress_service_quotient_keeps_source_adaptation_membership(
        self,
    ) -> None:
        from u3_plan20_ports import LiteralOperation

        witness = _literal_witness(2)
        operations = tuple(LiteralOperation(
            _identifier(f"source-operation-{index}"),
            "tier1_producer_transport_composite",
            _identifier("source-family"), (witness,), (witness,),
            "synthetic_independent_ingress_test",
        ) for index in range(2))
        adaptations = tuple(
            checker._adapt_independent_service(
                operation, "z1_z2", orientation,
            )
            for operation in operations for orientation in (-1, 1)
        )
        services = checker._independent_service_classes(adaptations)
        self.assertEqual(len(adaptations), 4)
        self.assertEqual(len(services), 1)
        self.assertEqual(
            services[0].source_adaptation_ids,
            tuple(sorted(row.adaptation_id for row in adaptations)),
        )

    def test_legacy_provenance_binding_is_literal_global_and_hostile(
        self,
    ) -> None:
        witness = _literal_witness(3)
        native_id = _identifier("native-provenance")
        oriented_handle = f"{native_id}:1"
        label_handle = "P-L0-e000-s03-c19419"
        expected = tuple(sorted((
            (oriented_handle, stable_digest({
                "schema": "plan23_legacy_provenance_handle_v1",
                "raw_handle": oriented_handle,
            })),
            (label_handle, stable_digest({
                "schema": "plan23_legacy_provenance_handle_v1",
                "raw_handle": label_handle,
            })),
        )))

        def source(label: str, legacy_label: str = label_handle):
            return SimpleNamespace(
                normal_form_id=_identifier(label),
                required_terms=(witness,), produced_terms=(witness,),
                boundary_entries=(), identity=False,
                provenance_ids=(
                    oriented_handle, legacy_label, legacy_label, native_id,
                ),
            )

        rows = tuple(
            checker._adapt_independent_service(
                source(label), "z1_z2", orientation,
            )
            for label, orientation in (("legacy-a", -1), ("legacy-b", 1))
        )
        for row in rows:
            self.assertEqual(row.legacy_provenance_bindings, expected)
            self.assertIn(native_id, row.provenance_ids)
            self.assertNotIn(native_id, dict(expected))
            self.assertFalse(
                {oriented_handle, label_handle} & set(row.provenance_ids)
            )
            self.assertTrue(
                {stable_id for _raw, stable_id in expected}
                <= set(row.provenance_ids)
            )
        self.assertNotEqual(rows[0].source_id, rows[1].source_id)
        self.assertEqual(
            dict(rows[0].legacy_provenance_bindings)[label_handle],
            dict(rows[1].legacy_provenance_bindings)[label_handle],
        )
        self.assertNotEqual(
            checker._independent_legacy_provenance_id(label_handle),
            checker._independent_legacy_provenance_id(label_handle + " "),
        )
        mutated = checker._adapt_independent_service(
            source("legacy-b", label_handle + " "), "z1_z2", 1,
        )
        self.assertEqual(mutated.source_id, rows[1].source_id)
        self.assertEqual(mutated.service_id, rows[1].service_id)
        self.assertNotEqual(mutated.adaptation_id, rows[1].adaptation_id)
        for bad in ("", 17, None):
            with self.assertRaisesRegex(
                checker.Plan23ApolyCheckError, "empty or non-string",
            ):
                checker._normalize_independent_provenance((bad,))

        for bad in (17, None):
            hostile_leaf = SimpleNamespace(
                normal_form_id=_identifier(f"hostile-leaf-{bad}"),
                required_terms=(witness,), produced_terms=(witness,),
                boundary_entries=(), identity=False, provenance_ids=(),
                leaf_orientations=((bad, 1),), zero_step_ids=(),
            )
            with self.assertRaisesRegex(
                checker.Plan23ApolyCheckError, "empty or non-string",
            ):
                checker._adapt_independent_service(
                    hostile_leaf, "plan21_closed_normal_form", 1,
                )

    def test_wrapped_directed_relation_provenance_is_independent(self) -> None:
        witness = _literal_witness(4)
        native_id = _identifier("wrapped-native-provenance")
        legacy_handle = "open:transport:synthetic-wrapped-provenance"
        operation = _wrapped_directed_relation(
            witness, (native_id, legacy_handle),
        )
        row = checker._adapt_independent_service(
            operation, "plan20_relation", 1,
        )
        expected_stable_id = stable_digest({
            "schema": "plan23_legacy_provenance_handle_v1",
            "raw_handle": legacy_handle,
        })
        self.assertEqual(
            row.legacy_provenance_bindings,
            ((legacy_handle, expected_stable_id),),
        )
        self.assertTrue({
            operation.operation_id, native_id, expected_stable_id,
        } <= set(row.provenance_ids))
        self.assertNotIn(legacy_handle, row.provenance_ids)

        hostile = _wrapped_directed_relation(witness, (17,))
        with self.assertRaisesRegex(
            checker.Plan23ApolyCheckError, "empty or non-string",
        ):
            checker._adapt_independent_service(
                hostile, "plan20_relation", 1,
            )

    def test_sparse_arithmetic_and_affine_solver_are_literal(self) -> None:
        self.assertEqual(
            checker._add_sparse(((1, 2), (4, -1)), ((1, -2), (2, 3))),
            ((2, 3), (4, -1)),
        )
        solutions, rank = checker._gf2_solutions(((0b11, 1),), 2)
        self.assertEqual(rank, 1)
        self.assertEqual(set(solutions), {0b01, 0b10})
        with self.assertRaisesRegex(
            checker.Plan23ApolyCheckError, "inconsistent",
        ):
            checker._gf2_solutions(((0, 1),), 1)

    def test_cut_target_is_alternate_A_plus_not_named_base_A(self) -> None:
        from plan21_fixture_data import (
            A_COLUMN, A_TERM_SHA256, M_COLUMN, M_TERM_SHA256, T_COLUMN,
            T_TERM_SHA256,
        )
        from plan22_fixture_data import EXPECTED_ROLE_TERM_SHA256
        from u3_plan21_grammar import _make_named_witness

        first = (0, 0, 0, 1, 1, 0, 0, 0, 0)
        third = (1, 0, 0, 0, 0, 1, 0, 0, 0)
        named_base_A = _make_named_witness(A_COLUMN, (
            first, (1, 0, -1, 0, 0, 0, 0, 0, 0), third,
        ), A_TERM_SHA256)
        alternate_A_plus = _make_named_witness(A_COLUMN, (
            first, (1, 0, 1, 0, 0, 0, 0, 0, 0), third,
        ), EXPECTED_ROLE_TERM_SHA256["A_plus"])
        m_plus = _make_named_witness(M_COLUMN, (
            first, (0, 0, 1, 0, 0, 1, 0, 0, 0), third,
        ), M_TERM_SHA256)
        named_T = _make_named_witness(T_COLUMN, (
            first, (1, 0, 0, 0, 0, 1, 0, 0, 0), third,
        ), T_TERM_SHA256)
        alternate_T_minus = _make_named_witness(T_COLUMN, (
            first, (1, 0, 0, 0, 0, -1, 0, 0, 0), third,
        ), EXPECTED_ROLE_TERM_SHA256["T_minus"])
        self.assertNotEqual(
            checker._full_class_id(named_base_A),
            checker._full_class_id(alternate_A_plus),
        )

        alternate_sector = SimpleNamespace(
            pinned_label="alternate", edge_signs=(("A", 1),),
        )
        a_edge = SimpleNamespace(
            role="A", signed_witnesses=(
                (-1, named_base_A), (1, alternate_A_plus),
            ),
        )
        signed_k4 = SimpleNamespace(
            flat_sectors=(alternate_sector,), edges=(a_edge,),
        )
        interface = SimpleNamespace(
            signed_k4_context=signed_k4,
            witness_for=lambda name: (
                alternate_A_plus if name == "A_plus" else None
            ),
        )
        target = checker._independent_alternate_a_plus_witness(interface)
        self.assertEqual(target, alternate_A_plus)

        source_rows = tuple(SimpleNamespace(witness=witness) for witness in (
            m_plus, named_T,
        ))
        source_by_class = {
            checker._full_class_id(row.witness): row for row in source_rows
        }
        alternate_operation = SimpleNamespace(
            operation_id=_identifier("alternate-A-plus-producer"),
            required_terms=tuple(sorted(
                (alternate_T_minus, m_plus), key=checker._witness_sort_key,
            )),
            produced_terms=(alternate_A_plus,),
        )
        base_operation = SimpleNamespace(
            operation_id=_identifier("named-base-A-producer"),
            required_terms=(named_T,),
            produced_terms=tuple(sorted(
                (named_base_A, m_plus), key=checker._witness_sort_key,
            )),
        )
        operations = (alternate_operation, base_operation)
        self.assertTrue(all(checker._zero_sides(
            operation.required_terms, operation.produced_terms,
        ) for operation in operations))

        producer_count, raw, histogram = checker._independent_raw_a_entrances(
            operations=operations, source_by_class=source_by_class,
            target_class=checker._full_class_id(target),
        )
        self.assertEqual((producer_count, len(raw)), (1, 1))
        self.assertEqual(raw[0][0].operation_id,
                         alternate_operation.operation_id)
        self.assertEqual(histogram, (((1, 1), 1),))

        wrong_count, wrong_raw, wrong_histogram = (
            checker._independent_raw_a_entrances(
                operations=operations, source_by_class=source_by_class,
                target_class=checker._full_class_id(named_base_A),
            )
        )
        self.assertEqual((wrong_count, len(wrong_raw)), (1, 0))
        self.assertEqual(wrong_histogram, (((0, 2), 1),))

        hostile = SimpleNamespace(
            signed_k4_context=signed_k4,
            witness_for=lambda name: named_base_A,
        )
        with self.assertRaisesRegex(
            checker.Plan23ApolyCheckError, "raw alternate signed-K4 edge",
        ):
            checker._independent_alternate_a_plus_witness(hostile)

    def test_bound_digest_rejects_payload_mutation(self) -> None:
        row = {"kind": "synthetic", "count": 7}
        row["sha256"] = stable_digest(row)
        checker._bound_digest(row, "sha256", "synthetic")
        row["count"] = 8
        with self.assertRaisesRegex(
            checker.Plan23ApolyCheckError, "does not bind",
        ):
            checker._bound_digest(row, "sha256", "synthetic")

    def test_compact_route_checker_binds_empty_schedule(self) -> None:
        row = _empty_route_report()
        checked = checker.independent_compact_route_report(
            producer=row, cuts=(), contracts=(), incidences=(),
            candidates=(), synthesis_complete=True,
        )
        self.assertEqual(checked["status"], "passed")
        self.assertEqual(checked["binding_count"], 0)
        self.assertFalse(checked["full_connector_literal_replay_performed"])

        forged = dict(row)
        forged["binding_count"] = 1
        with self.assertRaisesRegex(
            checker.Plan23ApolyCheckError, "malformed or incomplete",
        ):
            checker.independent_compact_route_report(
                producer=forged, cuts=(), contracts=(), incidences=(),
                candidates=(), synthesis_complete=True,
            )

    def test_manifest_digest_and_scope_are_both_checked(self) -> None:
        payload = _manifest_payload()
        self.assertEqual(payload, checker._expected_manifest_payload())
        checker._validate_manifest(_signed_manifest(payload))

        mutations = {
            "kind": {**payload, "kind": "plan23_manifest"},
            "schema": {**payload, "schema_version": 2},
            "status": {**payload, "status": "expanded_scope"},
            "source": {
                **payload,
                "active_source_future_id": _identifier("wrong-source"),
            },
            "producer_started": {**payload, "producer_started": True},
            "command": {
                **payload,
                "apoly": {
                    **payload["apoly"],  # type: ignore[dict-item]
                    "command": "python -B -m unittest test_plan23_apoly.py",
                },
            },
            "mode": {
                **payload,
                "apoly": {
                    **payload["apoly"],  # type: ignore[dict-item]
                    "mode": "producer_checker",
                },
            },
            "write_permission": {
                **payload,
                "apoly": {
                    **payload["apoly"],  # type: ignore[dict-item]
                    "neighbor_repository_writes_allowed": True,
                },
            },
            "exclusion_removed": {
                **payload, "excluded": payload["excluded"][:-1],  # type: ignore[index]
            },
            "exclusion_added": {
                **payload,
                "excluded": [*payload["excluded"], "new_scope"],  # type: ignore[misc]
            },
            "exclusion_reordered": {
                **payload,
                "excluded": list(reversed(payload["excluded"])),  # type: ignore[arg-type]
            },
        }
        structural = payload["structural_domain"]
        assert isinstance(structural, dict)
        for key, value in structural.items():
            mutations[f"structural:{key}"] = {
                **payload, "structural_domain": {
                    **structural, key: int(value) + 1,
                },
            }
        ceilings = payload["resource_ceilings"]
        assert isinstance(ceilings, dict)
        for key, value in ceilings.items():
            mutations[f"ceiling:{key}"] = {
                **payload, "resource_ceilings": {
                    **ceilings, key: int(value) + 1,
                },
            }
        for label, mutated in mutations.items():
            with self.subTest(label=label), self.assertRaisesRegex(
                checker.Plan23ApolyCheckError, "widened or changed",
            ):
                checker._validate_manifest(_signed_manifest(mutated))

    def test_manifest_rejects_every_missing_or_extra_contract_field(
        self,
    ) -> None:
        payload = _manifest_payload()
        with self.assertRaisesRegex(
            checker.Plan23ApolyCheckError, "digest is malformed",
        ):
            checker._validate_manifest(payload)
        for key in tuple(payload):
            missing = {name: value for name, value in payload.items()
                       if name != key}
            with self.subTest(missing_top=key), self.assertRaises(
                checker.Plan23ApolyCheckError,
            ):
                checker._validate_manifest(_signed_manifest(missing))

        for section in ("structural_domain", "resource_ceilings", "apoly"):
            values = payload[section]
            assert isinstance(values, dict)
            for key in tuple(values):
                missing_values = {
                    name: value for name, value in values.items()
                    if name != key
                }
                missing = {**payload, section: missing_values}
                with self.subTest(
                    missing_nested=f"{section}:{key}",
                ), self.assertRaisesRegex(
                    checker.Plan23ApolyCheckError, "widened or changed",
                ):
                    checker._validate_manifest(_signed_manifest(missing))

        for label, extra in (
            ("top", {**payload, "unscoped": True}),
            ("structural", {
                **payload, "structural_domain": {
                    **payload["structural_domain"],  # type: ignore[dict-item]
                    "new_axis": 1,
                },
            }),
            ("ceiling", {
                **payload, "resource_ceilings": {
                    **payload["resource_ceilings"],  # type: ignore[dict-item]
                    "new_cap": 1,
                },
            }),
            ("apoly", {
                **payload, "apoly": {
                    **payload["apoly"],  # type: ignore[dict-item]
                    "alternate_command": "true",
                },
            }),
        ):
            with self.subTest(extra=label), self.assertRaisesRegex(
                checker.Plan23ApolyCheckError, "widened or changed",
            ):
                checker._validate_manifest(_signed_manifest(extra))

    def test_supplier_arm_schedule_enforces_both_finite_caps(self) -> None:
        sixteen = tuple(SimpleNamespace(
            supplier_kind="existing_service", supplier_id="supplier",
            cut_id="cut", contract_id=f"contract-{ordinal}",
        ) for ordinal in range(16))
        self.assertEqual(len(checker._supplier_arm_schedule(sixteen)), 1)
        with self.assertRaisesRegex(
            checker.Plan23ApolyCheckError, "finite cap",
        ):
            checker._supplier_arm_schedule(sixteen + (SimpleNamespace(
                supplier_kind="existing_service", supplier_id="supplier",
                cut_id="cut", contract_id="contract-16",
            ),))

        too_many = tuple(SimpleNamespace(
            supplier_kind=("existing_service" if ordinal < 10_000
                           else "weight3_atom"),
            supplier_id=f"supplier-{ordinal}", cut_id="cut",
            contract_id="contract",
        ) for ordinal in range(10_001))
        with self.assertRaisesRegex(
            checker.Plan23ApolyCheckError, "finite cap",
        ):
            checker._supplier_arm_schedule(too_many)


class Plan23ApolyLiveAcceptanceTests(unittest.TestCase):
    def test_live_report_is_reconstructed_from_raw_objects(self) -> None:
        """The apoly command runs this once; it is intentionally the live test."""

        from u3_plan23 import steering_report

        report = checker.apoly_report(steering_report())
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["cuts"]["cut_count"], 7)
        self.assertEqual(report["cuts"]["pairwise_relation_count"], 21)
        self.assertEqual(report["contracts"]["contract_count"], 112)
        self.assertEqual(report["sizing"]["weight3_atom_count"], 3_000)
        self.assertEqual(report["sizing"]["weight4_atom_count"], 31_500)
        self.assertTrue(
            report["routes"]["full_connector_literal_replay_performed"]
        )
        self.assertIn("residual_companions_sha256", report)
        self.assertIn("parse_ambiguities_sha256", report)
        self.assertIn("route_pareto_sha256", report)
        self.assertFalse(report["neighbor_repository_writes"])
        self.assertFalse(report["environment_install_or_upgrade_performed"])


if __name__ == "__main__":
    unittest.main()
