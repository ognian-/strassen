#!/usr/bin/env python3
"""Mutation-focused tests for Plan 29's literal checker."""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from plan29_check import (
    Plan29CheckError, _check_b478, _check_clean, _check_environment,
    _check_equation, _check_exterior, _check_frozen_input,
    _check_plan27_pause, _term,
)
from plan29_fixture_data import PLAN28_COMMIT
from plan29_input import load_plan28_input
from u3_branch import stable_digest
from u3_plan29_focus import compile_b478_joint_trials
from u3_plan29_shell import compile_plan29_shell


class Plan29CheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.shell = compile_plan29_shell()
        producer = cls.shell.b478_source_producers[0]
        relation = SimpleNamespace(
            relation_id=cls.shell.b478_joint.target_relation_id,
            required_terms=cls.shell.b478_joint.target_relation_required_terms,
            produced_terms=cls.shell.b478_joint.target_relation_produced_terms,
        )
        interface = SimpleNamespace(
            demand_id=cls.shell.b478_joint.demand_id,
            relation_id=relation.relation_id, relation=relation,
            target_witness=cls.shell.target_witness,
            r2_witness=producer.required_terms[0],
            missing_companions=cls.shell.b478_joint.target_relation_required_terms,
            protected_m_witness_id=stable_digest("checker-protected-b478"),
            sealed_anchor_witness_ids=(), peak_ceiling=100,
        )
        service_ids = tuple(sorted({identifier for row in
                                    cls.shell.b478_source_producers
                                    for identifier in row.represented_service_ids}))
        lifts = tuple(SimpleNamespace(
            demand_id=cls.shell.b478_joint.demand_id,
            lift_id=stable_digest(("checker-b478-lift", ordinal)),
            service_ids=service_ids,
        ) for ordinal in range(5))
        cls.live = SimpleNamespace(source_terms=producer.required_terms)
        cls.interfaces = SimpleNamespace(
            interfaces=(interface,), selector_lifts=lifts,
        )
        cls.b478 = compile_b478_joint_trials(
            shell=cls.shell, live_handoff=cls.live,
            interfaces=cls.interfaces,
        )

    def test_literal_factor_mutation_reaches_inner_gate(self) -> None:
        data = self.shell.hole_terms[0].to_data()
        _term(data)
        mutated = deepcopy(data)
        mutated["factors"][0][0] += 1
        with self.assertRaisesRegex(Plan29CheckError, "expand"):
            _term(mutated)

    def test_shell_equation_is_checked_coefficientwise(self) -> None:
        row = self.shell.primitives[0]
        _check_equation(
            [term.to_data() for term in row.required_terms],
            [term.to_data() for term in row.produced_terms], "primitive",
        )
        with self.assertRaisesRegex(Plan29CheckError, "729-coordinate"):
            _check_equation(
                [term.to_data() for term in row.required_terms],
                [term.to_data() for term in row.produced_terms[:-1]],
                "primitive",
            )

    def test_b478_guards_are_rederived_beneath_trial_digests(self) -> None:
        _check_b478(
            self.b478, shell=self.shell, live_handoff=self.live,
            interfaces=self.interfaces,
        )
        mutated = deepcopy(self.b478)
        mutated["trials"][0]["guard_vector"][2][1] = False
        trial = mutated["trials"][0]
        trial["trial_id"] = stable_digest({
            key: value for key, value in trial.items() if key != "trial_id"
        })
        mutated["result_id"] = stable_digest({
            key: value for key, value in mutated.items() if key != "result_id"
        })
        with self.assertRaisesRegex(Plan29CheckError, "independently derived"):
            _check_b478(
                mutated, shell=self.shell, live_handoff=self.live,
                interfaces=self.interfaces,
            )

    def test_exterior_guards_are_rebuilt_after_inner_rehash(self) -> None:
        document = json.loads(Path(
            "artifacts/plan29/plan29.json"
        ).read_text(encoding="ascii"))
        original = document["focus"]["exterior"]
        mutated = deepcopy(original)
        mutated["guard_vector"][0][1] = not mutated["guard_vector"][0][1]
        mutated["trial_id"] = stable_digest({
            key: value for key, value in mutated.items() if key != "trial_id"
        })
        with patch(
            "u3_plan29_focus.compile_exterior_fourth_node",
            return_value=original,
        ):
            _check_exterior(
                original, binding=object(), live_handoff=object(),
                interfaces=object(),
            )
            with self.assertRaisesRegex(
                Plan29CheckError, "fresh exact reconstruction",
            ):
                _check_exterior(
                    mutated, binding=object(), live_handoff=object(),
                    interfaces=object(),
                )

    def test_clean_outcome_is_rebuilt_after_inner_rehash(self) -> None:
        document = json.loads(Path(
            "artifacts/plan29/plan29.json"
        ).read_text(encoding="ascii"))
        original = document["focus"]["clean"]
        mutated = deepcopy(original)
        outcome = mutated["outcomes"][0]
        outcome["reason"] = "forged_scientific_exit"
        outcome["outcome_id"] = stable_digest({
            key: value for key, value in outcome.items()
            if key not in {"outcome_id", "represented_or_improved_count"}
        })
        mutated["result_id"] = stable_digest({
            key: value for key, value in mutated.items() if key != "result_id"
        })
        with patch(
            "u3_plan29_focus.run_clean_shell_search", return_value=original,
        ):
            _check_clean(
                original, live_handoff=object(), interfaces=object(),
                paused_handoff=object(), shell=object(),
            )
            with self.assertRaisesRegex(
                Plan29CheckError, "fresh exact reconstruction",
            ):
                _check_clean(
                    mutated, live_handoff=object(), interfaces=object(),
                    paused_handoff=object(), shell=object(),
                )

    def test_frozen_input_is_compared_to_fresh_binding(self) -> None:
        binding = load_plan28_input()
        report = {
            "manifest": {"repository_base_commit": PLAN28_COMMIT},
            "input": binding.to_data(),
        }
        with patch("plan29_check._repository_contains_bound_commit",
                   return_value=True):
            _check_frozen_input(report)
            report["input"]["counts"]["selectors"] -= 1
            with self.assertRaisesRegex(Plan29CheckError, "fresh compact"):
                _check_frozen_input(report)

    def test_recorded_environment_is_checked_from_inner_fields(self) -> None:
        document = json.loads(Path(
            "artifacts/plan29/plan29.json"
        ).read_text(encoding="ascii"))
        _check_environment(document)
        mutated = deepcopy(document)
        mutated["environment"]["after"]["neighbor_head"] = "f" * 40
        with self.assertRaisesRegex(Plan29CheckError, "comparison|changed"):
            _check_environment(mutated)

    def test_plan27_metadata_rows_not_just_boolean_claims(self) -> None:
        binding = load_plan28_input()

        class Row:
            def __init__(self, ordinal: int) -> None:
                self.ordinal = ordinal

            def to_data(self) -> dict[str, object]:
                return {
                    "logical_name": f"db-{self.ordinal}",
                    "physical_database_bytes_hashed": False,
                    "path_is_scientific_identity_input": False,
                }

        rows = tuple(Row(ordinal) for ordinal in range(6))
        report = {"plan27": {
            "process_observation_before": "2026-09-14T10:00:00+03:00",
            "process_observation_after": "2026-09-14T10:01:00+03:00",
            "active_processes_before": [], "active_processes_after": [],
            "metadata_rows_checked": 6,
            "metadata_records": [row.to_data() for row in rows],
            "population_tables_read": False, "checker_resumed": False,
            "databases_modified": False,
        }}
        with patch("plan29_input.verify_bound_plan27_metadata",
                   return_value=rows):
            _check_plan27_pause(report, binding)
            report["plan27"]["metadata_records"][0]["logical_name"] = "forged"
            with self.assertRaisesRegex(Plan29CheckError, "metadata identities"):
                _check_plan27_pause(report, binding)


if __name__ == "__main__":
    unittest.main()
