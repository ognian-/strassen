"""Producer-free scope and decision tests for the Plan-23 coordinator."""

from __future__ import annotations

from types import SimpleNamespace
import unittest

import u3_plan23 as coordinator
from u3_branch import stable_digest


def _contracts(*, compatible: bool = True, count: int = 1):
    cut_id = stable_digest("plan23-decision-cut")
    return SimpleNamespace(contracts=tuple(SimpleNamespace(
        suffix_compatible=compatible, cut_id=cut_id,
        contract_id=stable_digest(f"plan23-decision-contract:{index}"),
    ) for index in range(count)))


def _synthesis(*, complete: bool = True, candidates=(), counts=()):
    return SimpleNamespace(
        complete=complete, candidates=tuple(candidates),
        disposition_counts=tuple(counts),
    )


def _routes(*, cursor=None, replays=(), bindings=()):
    return SimpleNamespace(
        cursor=cursor, replays=tuple(replays), bindings=tuple(bindings),
    )


def _ingress(*incidences):
    return SimpleNamespace(incidences=tuple(incidences))


class Plan23CoordinatorTests(unittest.TestCase):
    def test_manifest_freezes_only_the_bounded_shell(self) -> None:
        row = coordinator.manifest_report()
        self.assertEqual(row["status"], "frozen_bounded_scope")
        self.assertFalse(row["producer_started"])
        self.assertEqual(row["structural_domain"]["A_entrance_cuts"], 7)
        self.assertEqual(row["structural_domain"]["pairwise_A_star_relations"], 21)
        self.assertEqual(row["structural_domain"]["hole_contracts"], 112)
        self.assertEqual(row["structural_domain"]["relation_weight"], 3)
        self.assertIn("weight4_relation_generation", row["excluded"])
        supplied = row["manifest_sha256"]
        payload = {key: value for key, value in row.items()
                   if key != "manifest_sha256"}
        self.assertEqual(supplied, coordinator.stable_digest(payload))

    def test_status_is_producer_free_before_the_shared_build(self) -> None:
        coordinator.steering_report.cache_clear()
        row = coordinator.status_report()
        self.assertEqual(row["status"], "not_run")
        self.assertFalse(row["producer_started"])
        self.assertIsNone(row["report_sha256"])

    def test_decision_stops_at_suffix_and_cursor_before_scientific_claims(self) -> None:
        decision = coordinator._decision(
            _contracts(compatible=False), _synthesis(complete=True),
            _routes(), _ingress(),
        )
        self.assertEqual(decision[0], "H_no_viable_ideal_suffix")
        self.assertEqual(
            decision[1],
            "plan24_resolve_measured_hole_contract_obstruction_strata",
        )

        decision = coordinator._decision(
            _contracts(), _synthesis(complete=False), _routes(), _ingress(),
        )
        self.assertEqual(decision[0], "I_resume_inclusive_cursor")

    def test_positive_route_decisions_have_strict_precedence(self) -> None:
        closed = SimpleNamespace(
            closed_target=True, result_weight=23,
            strict_old_v_repair=True, prefix_state_key_id="present",
            failed_stage=None,
        )
        decision = coordinator._decision(
            _contracts(), _synthesis(), _routes(replays=(closed,)),
            _ingress(),
        )
        self.assertEqual(decision[0], "A_closed_M3_weight_at_most_23")

        strict = SimpleNamespace(
            closed_target=False, result_weight=25,
            strict_old_v_repair=True, prefix_state_key_id="present",
            failed_stage=None,
        )
        decision = coordinator._decision(
            _contracts(), _synthesis(), _routes(replays=(strict,)),
            _ingress(),
        )
        self.assertEqual(decision[0], "B_strict_old_V_repair")

        contracts = _contracts(count=2)
        cut_id = contracts.contracts[0].cut_id
        bindings = tuple(SimpleNamespace(
            binding_id=stable_digest(f"plan23-decision-binding:{index}"),
            supplier_kind="weight3_atom", supplier_id=stable_digest(
                "plan23-decision-supplier"
            ), cut_id=cut_id, contract_id=contract.contract_id,
        ) for index, contract in enumerate(contracts.contracts))
        grounded = tuple(SimpleNamespace(
            binding_id=binding.binding_id,
            cut_id=cut_id,
            closed_target=False, result_weight=None,
            strict_old_v_repair=False, prefix_state_key_id="present",
            failed_stage="A_expansion", outcome="suffix_blocked",
            stages=(
                SimpleNamespace(
                    stage="A_entrance",
                    operation_id=stable_digest(
                        "plan23-A-entrance-operation"
                    ),
                    reason="applied", missing_witness_ids=(),
                    result_state_key_id=stable_digest(
                        f"plan23-post-entrance:{binding.binding_id}"
                    ),
                ),
                SimpleNamespace(
                stage="A_expansion",
                operation_id=stable_digest("plan23-A-expansion-operation"),
                reason="required_exact_source_absent",
                missing_witness_ids=(stable_digest("plan23-missing-A"),),
                result_state_key_id=None,
            )),
        ) for binding in bindings)
        decision = coordinator._decision(
            contracts, _synthesis(), _routes(
                replays=grounded, bindings=bindings,
            ),
            _ingress(),
        )
        self.assertEqual(
            decision[0], "C_grounded_hole_with_downstream_outcome",
        )

        entrance_blocked = tuple(SimpleNamespace(
            binding_id=binding.binding_id,
            cut_id=cut_id,
            closed_target=False, result_weight=None,
            strict_old_v_repair=False, prefix_state_key_id="present",
            failed_stage="A_entrance", outcome="suffix_blocked",
            stages=(SimpleNamespace(
                stage="A_entrance",
                operation_id=stable_digest("plan23-A-entrance-operation"),
                reason="required_exact_source_absent",
                missing_witness_ids=(stable_digest("plan23-missing-A"),),
                result_state_key_id=None,
            ),),
        ) for binding in bindings)
        decision = coordinator._decision(
            contracts, _synthesis(), _routes(
                replays=entrance_blocked, bindings=bindings,
            ), _ingress(),
        )
        self.assertEqual(
            decision[0], "D_exact_supplier_context_obstruction",
        )

    def test_negative_ladder_separates_context_signing_and_support(self) -> None:
        context = SimpleNamespace(
            cut_id=_contracts().contracts[0].cut_id,
            source_status="protected_context_conflict",
            missing_source_witness_ids=(),
            circular_downstream_witness_ids=(),
        )
        decision = coordinator._decision(
            _contracts(), _synthesis(), _routes(), _ingress(context),
        )
        self.assertEqual(decision[0], "D_exact_supplier_context_obstruction")
        incomplete_context = SimpleNamespace(
            cut_id=_contracts().contracts[0].cut_id,
            source_status="protected_context_conflict",
            missing_source_witness_ids=("missing",),
            circular_downstream_witness_ids=(),
        )
        decision = coordinator._decision(
            _contracts(), _synthesis(counts=(("no_incidence", 1),)),
            _routes(), _ingress(incomplete_context),
        )
        self.assertNotEqual(
            decision[0], "D_exact_supplier_context_obstruction",
        )

        companion = SimpleNamespace(
            match_disposition="exact_full_witness",
            orientation="toward_target", missing_from_source=("residual",),
        )
        decision = coordinator._decision(
            _contracts(), _synthesis(candidates=(companion,)),
            _routes(), _ingress(), {
                "minimum_missing_companion_count": 1,
                "co_minimal_family_count": 1,
            },
        )
        self.assertEqual(
            decision[0], "E_target_relations_leave_companion_cut",
        )

        decision = coordinator._decision(
            _contracts(), _synthesis(counts=(("support_only", 1),)),
            _routes(), _ingress(),
        )
        self.assertEqual(
            decision[0], "F_support_incidence_without_unit_signing",
        )

        decision = coordinator._decision(
            _contracts(), _synthesis(counts=(("no_incidence", 7),)),
            _routes(), _ingress(),
        )
        self.assertEqual(
            decision[0], "G_no_usable_weight3_support_incidence",
        )

    def test_decision_c_requires_one_complete_uniform_family(self) -> None:
        contracts = _contracts(count=2)
        cut_id = contracts.contracts[0].cut_id
        supplier_id = stable_digest("plan23-decision-uniform-supplier")
        bindings = tuple(SimpleNamespace(
            binding_id=stable_digest(f"plan23-uniform-binding:{index}"),
            supplier_kind="weight3_atom", supplier_id=supplier_id,
            cut_id=cut_id, contract_id=contract.contract_id,
        ) for index, contract in enumerate(contracts.contracts))

        def replay(index: int, stage: str):
            return SimpleNamespace(
                binding_id=bindings[index].binding_id,
                closed_target=False, result_weight=None,
                strict_old_v_repair=False, prefix_state_key_id="present",
                failed_stage=stage, outcome="suffix_blocked",
                stages=(SimpleNamespace(
                    stage=stage,
                    operation_id=stable_digest(
                        f"plan23-uniform-stage-operation:{stage}"
                    ),
                    reason="required_exact_source_absent",
                    missing_witness_ids=(
                        stable_digest("plan23-uniform-missing"),
                    ),
                ),),
            )

        incomplete = coordinator._decision(
            contracts, _synthesis(), _routes(
                bindings=bindings, replays=(replay(0, "A_entrance"),),
            ), _ingress(),
        )
        self.assertNotEqual(
            incomplete[0], "C_grounded_hole_with_downstream_outcome",
        )
        mixed = coordinator._decision(
            contracts, _synthesis(), _routes(
                bindings=bindings,
                replays=(replay(0, "A_entrance"),
                         replay(1, "R1_consumer")),
            ), _ingress(),
        )
        self.assertNotEqual(
            mixed[0], "C_grounded_hole_with_downstream_outcome",
        )
        same_stage_different_cut = tuple(
            SimpleNamespace(
                binding_id=bindings[index].binding_id,
                closed_target=False, result_weight=None,
                strict_old_v_repair=False, prefix_state_key_id="present",
                failed_stage="R1_consumer", outcome="suffix_blocked",
                stages=(SimpleNamespace(
                    stage="R1_consumer",
                    operation_id=stable_digest(
                        f"plan23-variable-r1-operation:{index}"
                    ),
                    reason="required_exact_source_absent",
                    missing_witness_ids=(stable_digest(
                        f"plan23-distinct-missing:{index}"
                    ),),
                ),),
            ) for index in range(2)
        )
        distinct = coordinator._decision(
            contracts, _synthesis(), _routes(
                bindings=bindings, replays=same_stage_different_cut,
            ), _ingress(),
        )
        self.assertNotEqual(
            distinct[0], "C_grounded_hole_with_downstream_outcome",
        )

    def test_decision_d_requires_a_measured_context_failure(self) -> None:
        source_ready = SimpleNamespace(
            match_disposition="exact_full_witness",
            orientation="toward_target", missing_from_source=(),
        )
        unattempted = coordinator._decision(
            _contracts(), _synthesis(candidates=(source_ready,)),
            _routes(), _ingress(),
        )
        self.assertNotEqual(
            unattempted[0], "D_exact_supplier_context_obstruction",
        )
        blocked = SimpleNamespace(
            binding_id=stable_digest("plan23-prefix-blocked-binding"),
            cut_id=_contracts().contracts[0].cut_id,
            closed_target=False, result_weight=None,
            strict_old_v_repair=False, prefix_state_key_id=None,
            failed_stage="supplier", outcome="prefix_blocked",
        )
        measured = coordinator._decision(
            _contracts(), _synthesis(candidates=(source_ready,)),
            _routes(replays=(blocked,)), _ingress(),
        )
        self.assertEqual(
            measured[0], "D_exact_supplier_context_obstruction",
        )

        circular = SimpleNamespace(
            cut_id=_contracts().contracts[0].cut_id,
            source_status="circular_downstream_dependency",
            missing_source_witness_ids=(),
            circular_downstream_witness_ids=("downstream",),
        )
        decision = coordinator._decision(
            _contracts(), _synthesis(counts=(("no_incidence", 1),)),
            _routes(), _ingress(circular),
        )
        self.assertEqual(
            decision[0], "G_no_usable_weight3_support_incidence",
        )

    def test_decision_d_requires_exhaustive_unapplied_arm_coverage(self) -> None:
        cut_ids = tuple(stable_digest(f"plan23-D-cut:{index}")
                        for index in range(2))
        contracts = SimpleNamespace(contracts=tuple(SimpleNamespace(
            suffix_compatible=True, cut_id=cut_id,
            contract_id=stable_digest(f"plan23-D-contract:{index}"),
        ) for index, cut_id in enumerate(cut_ids)))

        def obstruction(cut_id: str):
            return SimpleNamespace(
                cut_id=cut_id, source_status="protected_context_conflict",
                missing_source_witness_ids=(),
                circular_downstream_witness_ids=(),
            )

        partial = coordinator._decision(
            contracts, _synthesis(), _routes(),
            _ingress(obstruction(cut_ids[0])),
        )
        self.assertNotEqual(
            partial[0], "D_exact_supplier_context_obstruction",
        )
        exhaustive = coordinator._decision(
            contracts, _synthesis(), _routes(),
            _ingress(*(obstruction(cut_id) for cut_id in cut_ids)),
        )
        self.assertEqual(
            exhaustive,
            (
                "D_exact_supplier_context_obstruction",
                "plan24_resolve_cominimal_literal_context_cancellation_frontier_strata",
            ),
        )

        applied = SimpleNamespace(
            binding_id=stable_digest("plan23-D-applied-binding"),
            cut_id=cut_ids[0], closed_target=False, result_weight=None,
            strict_old_v_repair=False, prefix_state_key_id="present",
            failed_stage="R1_consumer", outcome="suffix_blocked",
            stages=(SimpleNamespace(
                stage="A_entrance", result_state_key_id=stable_digest(
                    "plan23-D-post-entrance"
                ), operation_id=stable_digest("plan23-D-entrance"),
                reason="applied", missing_witness_ids=(),
            ),),
        )
        not_d = coordinator._decision(
            contracts, _synthesis(), _routes(replays=(applied,)),
            _ingress(*(obstruction(cut_id) for cut_id in cut_ids)),
        )
        self.assertNotEqual(not_d[0], "D_exact_supplier_context_obstruction")


if __name__ == "__main__":
    unittest.main()
