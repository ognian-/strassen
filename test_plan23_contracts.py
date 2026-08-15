"""Focused exact and hostile tests for Plan 23 hole contracts."""

from __future__ import annotations

from collections import Counter
import importlib.util
from itertools import product
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from exact_linalg import Z
from plan22_records import full_witness_class_id
from tensor_scheme import MatrixFormat, RankOneTerm
from u3_anchor import fixed_anchor
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_plan18_cover import negate_witness, witness_from_rank_one
from u3_plan20_ports import LiteralOperation
from u3_plan23_contracts import (
    HoleContract, HoleContractAtlas, Plan23ContractError,
    SymbolicOccurrence, _compile, _item_id, _normalize_symbolic,
    _operation_id, _symbolic_step, _zero_relation,
    compile_hole_contracts,
)


def _id(label: str) -> str:
    return stable_digest({"plan23-contract-test": label})


def _literal_witness(column: int):
    record = compile_columns()[column]
    factors = tuple(tuple(
        1 if mask & (1 << index) else 0 for index in range(9)
    ) for mask in record.factor_support_masks)
    return witness_from_rank_one(column, RankOneTerm(
        MatrixFormat(3, 3, 3).tensor_space(Z), factors,
    ))


def _nonanchor_witnesses(count: int):
    anchors = set(fixed_anchor().indices)
    columns = tuple(
        row.index for row in compile_columns() if row.index not in anchors
    )[:count]
    return tuple(_literal_witness(column) for column in columns)


def _gauge_variant(witness):
    first, second, third = witness.factors
    return witness_from_rank_one(witness.column, RankOneTerm(
        MatrixFormat(3, 3, 3).tensor_space(Z),
        (tuple(-value for value in first),
         tuple(-value for value in second), third),
    ))


def _identity_operation(witness, label: str) -> LiteralOperation:
    return LiteralOperation(
        _id(f"operation:{label}"), "tier1_producer_transport_composite",
        _id(f"family:{label}"), (witness,), (witness,),
        "synthetic_plan23_contract_test",
    )


class Plan23ContractSyntheticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.first, cls.second = _nonanchor_witnesses(2)

    def test_symbolic_step_records_harmless_factor_gauge_resolution(self) -> None:
        gauge = _gauge_variant(self.first)
        self.assertEqual(gauge.term_key, self.first.term_key)
        self.assertEqual(
            full_witness_class_id(gauge),
            full_witness_class_id(self.first),
        )
        self.assertNotEqual(gauge, self.first)
        live = (SymbolicOccurrence(gauge, ("owner",), "synthetic"),)
        after, step = _symbolic_step(
            live, _identity_operation(self.first, "full-witness"),
            kind="A_entrance",
        )
        self.assertEqual(step.status, "applied")
        self.assertEqual(after[0].witness, self.first)
        self.assertEqual(after[0].owners, ("owner",))
        self.assertEqual(step.missing_witness_ids, ())
        self.assertEqual(
            step.gauge_resolutions,
            ((self.first.term_sha256, gauge.term_sha256),),
        )

    def test_entrance_step_retains_every_visible_cooutput(self) -> None:
        operation = LiteralOperation(
            _id("operation:multioutput-entrance"),
            "tier1_producer_transport_composite",
            _id("family:multioutput-entrance"),
            (self.first, self.second),
            (self.first, self.second),
            "synthetic_plan23_multioutput_entrance",
        )
        live = (
            SymbolicOccurrence(self.first, ("first-owner",), "synthetic"),
            SymbolicOccurrence(self.second, ("second-owner",), "synthetic"),
        )
        with patch(
            "u3_plan23_contracts.literal_context_operation",
            return_value=operation,
        ):
            after, step = _symbolic_step(
                live, operation, kind="A_entrance",
            )
        self.assertEqual(step.status, "applied")
        self.assertEqual(
            set(step.produced_witness_ids),
            {self.first.term_sha256, self.second.term_sha256},
        )
        self.assertEqual(
            {row.witness.term_sha256 for row in after},
            {self.first.term_sha256, self.second.term_sha256},
        )
        self.assertTrue(all(
            row.owners == ("first-owner", "second-owner") for row in after
        ))

    def test_frontier_weight_precedes_exact_opposite_cancellation(self) -> None:
        operation = SimpleNamespace(
            operation_id=_id("operation:frontier-cancellation"),
            required_terms=(self.first,),
            produced_terms=(
                self.first, self.second, negate_witness(self.second),
            ),
        )
        live = (SymbolicOccurrence(
            self.first, ("owner",), "synthetic",
        ),)
        with patch(
            "u3_plan23_contracts.literal_context_operation",
            return_value=operation,
        ):
            after, step = _symbolic_step(
                live, operation, kind="A_entrance",
            )
        self.assertEqual(step.status, "applied")
        self.assertEqual(step.frontier_weight, 3)
        self.assertEqual(step.live_weight, 1)
        self.assertEqual(after[0].witness, self.first)

    def test_frontier_above_32_is_an_explicit_incompatibility(self) -> None:
        witnesses = _nonanchor_witnesses(17)
        produced = [self.first]
        for witness in witnesses[1:17]:
            produced.extend((witness, negate_witness(witness)))
        operation = SimpleNamespace(
            operation_id=_id("operation:frontier-overflow"),
            required_terms=(self.first,), produced_terms=tuple(produced),
        )
        live = (SymbolicOccurrence(
            self.first, ("owner",), "synthetic",
        ),)
        with patch(
            "u3_plan23_contracts.literal_context_operation",
            return_value=operation,
        ):
            after, step = _symbolic_step(
                live, operation, kind="A_entrance",
            )
        self.assertEqual(step.frontier_weight, 33)
        self.assertEqual(step.status, "positive_expansion_frontier")
        self.assertEqual(after, live)

    def test_nonzero_relation_cannot_be_a_zero_suffix_step(self) -> None:
        open_operation = SimpleNamespace(
            required_terms=(self.first,), produced_terms=(self.second,),
        )
        with patch(
            "u3_plan23_contracts.literal_context_operation",
            side_effect=lambda value: value,
        ):
            self.assertFalse(_zero_relation(open_operation))

    def test_same_column_nonopposites_are_a_collision(self) -> None:
        duplicated = (
            SymbolicOccurrence(self.first, ("left",), "synthetic"),
            SymbolicOccurrence(self.first, ("right",), "synthetic"),
        )
        normalized, canceled = _normalize_symbolic(duplicated)
        self.assertIsNone(normalized)
        self.assertEqual(canceled, 0)

    def test_compatible_contract_requires_all_five_applied_steps(self) -> None:
        cut_id = _id("cut")
        entrance_id = _id("entrance")
        r1_id = _id("r1")
        chart_id = _id("chart")
        repair_id = _id("repair")
        witness_class = full_witness_class_id(self.first)
        payload = {
            "schema": "plan23_hole_contract_v1",
            "cut_id": cut_id,
            "entrance_operation_id": entrance_id,
            "missing_witness_id": self.first.term_sha256,
            "missing_witness_class_id": witness_class,
            "r1_consumer_operation_id": r1_id,
            "chart_item_id": chart_id,
            "chart_resource_ids": [],
            "repair_operation_id": repair_id,
            "entrance_cooutput_witness_ids": [],
            "entrance_surviving_cooutput_witness_ids": [],
            "entrance_cooutput_fate": "no_visible_cooutputs",
            "status": "suffix_compatible",
            "reason": "all_symbolic_suffix_steps_apply",
            "protected_source_witness_ids": [],
            "protected_source_columns": [],
            "forbidden_supplier_columns": [],
            "formal_hole_owner": f"formal-hole:{cut_id}",
            "steps": [],
            "peak_weight": 1,
            "final_live_witness_ids": [self.first.term_sha256],
            "final_live_columns": [self.first.column],
            "protected_m_preserved": True,
            "sealed_anchor_preserved": True,
            "repair_collision_clear": True,
            "exact_zero_step_count": 0,
        }
        with self.assertRaisesRegex(Plan23ContractError, "symbolic suffix"):
            HoleContract(
                stable_digest(payload), cut_id, entrance_id, self.first,
                witness_class, r1_id, chart_id, (), repair_id,
                (), (), "no_visible_cooutputs",
                "suffix_compatible", "all_symbolic_suffix_steps_apply",
                (), (), (), f"formal-hole:{cut_id}", (), 1,
                (self.first.term_sha256,), (self.first.column,),
                True, True, True, 0,
            )

    def test_atlas_rejects_sixteen_duplicate_continuation_keys(self) -> None:
        rows = []
        for cut_index in range(7):
            cut_id = _id(f"cut:{cut_index}")
            for row_index in range(16):
                rows.append(SimpleNamespace(
                    contract_id=_id(f"contract:{cut_index}:{row_index}"),
                    cut_id=cut_id,
                    continuation_key=(
                        _id(f"entrance:{cut_index}"), _id("same-r1"),
                        _id("same-chart"),
                    ),
                ))
        contracts = tuple(sorted(rows, key=lambda row: row.contract_id))
        payload = {
            "schema": "plan23_hole_contract_atlas_v1",
            "cut_atlas_id": _id("cut-atlas"),
            "context_foundation_id": _id("foundation"),
            "contract_ids": [row.contract_id for row in contracts],
        }
        with self.assertRaisesRegex(Plan23ContractError, "incomplete"):
            HoleContractAtlas(
                payload["cut_atlas_id"], payload["context_foundation_id"],
                contracts, stable_digest(payload),  # type: ignore[arg-type]
            )


@unittest.skipUnless(
    importlib.util.find_spec("u3_plan23_cuts") is not None,
    "live Plan-23 cut compiler is not available yet",
)
class Plan23ContractLiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        from u3_plan22_actions import compile_action_census
        from u3_plan22_context import compile_context_foundation
        from u3_plan22_interfaces import compile_interface_atlas
        from u3_plan23_cuts import compile_cut_atlas

        cls.interface = compile_interface_atlas()
        cls.foundation = compile_context_foundation(
            cls.interface, compile_action_census(),
        )
        cls.cuts = compile_cut_atlas(
            interface_atlas=cls.interface,
            source_state=cls.foundation.source_state,
        )
        cls.atlas = compile_hole_contracts(cls.cuts, cls.foundation)

    def test_complete_cartesian_contract_population(self) -> None:
        contracts = self.atlas.contracts
        self.assertEqual(len(contracts), 112)
        self.assertEqual(
            Counter(row.cut_id for row in contracts),
            Counter({row.cut_id: 16 for row in self.cuts.cuts}),
        )
        expected = set(product(
            (row.operation_id for row in self.cuts.cuts),
            (_operation_id(row.registry_object)
             for row in self.interface.r1_consumers),
            (_item_id(row) for row in self.foundation.one_hole_x_items),
        ))
        self.assertEqual(
            {row.continuation_key for row in contracts}, expected,
        )

    def test_every_declared_suffix_operation_is_an_exact_zero_relation(self) -> None:
        operations = [
            *(row.registry_object for row in self.cuts.cuts),
            *(row.registry_object for row in self.interface.r1_consumers),
            *(row.normal_form for row in self.foundation.one_hole_x_items),
            self.foundation.operation_by_id[
                self.foundation.direct_a_expansion_operation_id
            ],
            self.foundation.operation_by_id[
                self.foundation.repair_operation_id
            ],
        ]
        self.assertTrue(all(_zero_relation(row) for row in operations))
        self.assertTrue(all(
            step.status != "open_tensor_relation"
            for contract in self.atlas.contracts for step in contract.steps
        ))

    def test_holes_remain_formal_not_executable_states(self) -> None:
        report = self.atlas.to_data(include_rows=True)
        self.assertTrue(report["all_holes_remain_formal"])
        self.assertTrue(all(
            row.formal_hole_owner == f"formal-hole:{row.cut_id}"
            for row in self.atlas.contracts
        ))

        forbidden_keys = {
            "state", "poststate", "coordinate_state", "executable_state",
        }

        def walk(value: object) -> None:
            if isinstance(value, dict):
                self.assertTrue(forbidden_keys.isdisjoint(value))
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)

        walk(report)

    def test_cut_consumer_chart_order_does_not_change_contracts(self) -> None:
        reverse_interface = SimpleNamespace(
            r1_consumers=tuple(reversed(self.interface.r1_consumers)),
        )
        reverse_foundation = SimpleNamespace(
            source_state=self.foundation.source_state,
            interface_atlas=reverse_interface,
            one_hole_x_items=tuple(reversed(
                self.foundation.one_hole_x_items
            )),
            operation_by_id=self.foundation.operation_by_id,
            direct_a_expansion_operation_id=(
                self.foundation.direct_a_expansion_operation_id
            ),
            repair_operation_id=self.foundation.repair_operation_id,
            foundation_id=self.foundation.foundation_id,
        )
        reverse_cuts = SimpleNamespace(
            cuts=tuple(reversed(self.cuts.cuts)),
            atlas_id=self.cuts.atlas_id,
        )
        reordered = _compile(reverse_cuts, reverse_foundation)
        self.assertEqual(reordered.atlas_id, self.atlas.atlas_id)
        self.assertEqual(
            tuple(row.contract_id for row in reordered.contracts),
            tuple(row.contract_id for row in self.atlas.contracts),
        )


if __name__ == "__main__":
    unittest.main()
