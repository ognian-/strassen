"""Focused authority and steering tests for the Plan-16 coordinator."""

from __future__ import annotations

import json
import subprocess
import sys
from types import SimpleNamespace
import unittest

from u3_plan16 import (
    EXPECTED_PLAN15_DIGESTS,
    _compose_entry_transport_component,
    _coordinate_entry_cone_ids,
    _decision,
    _entry_seed_profiles,
    _known_coordinate_entry_handling_completed,
    _learned_summary,
    _reconstruct_entry_seed_states,
    _typed_entry_closure_requests,
    _validate_entry_seed_derivations,
    manifest_report,
)


def fixtures() -> tuple[dict[str, object], ...]:
    resume = {"transition_ledger": {"status": "complete"}}
    cones = {
        "coordinate_hit_cone_count": 0,
        "coordinate_entry_witness_cone_count": 0,
        "frontier_count": 0,
        "widening": {"shells": [
            {"shell_id": "weight4_221", "support_covered_cut_count": 0,
             "estimated_sign_class_count": 100,
             "incident_record_count": 10},
            {"shell_id": "weight3_211", "support_covered_cut_count": 0,
             "estimated_sign_class_count": 20,
             "incident_record_count": 5},
            {"shell_id": "weight4_211", "support_covered_cut_count": 0,
             "estimated_sign_class_count": 200,
             "incident_record_count": 20},
        ]},
    }
    quotient = {"frontier": None, "upstream_frontier": None}
    width = {"parser_license_count": 0}
    return resume, cones, quotient, width


class Plan16CoordinatorTests(unittest.TestCase):
    def test_entry_seed_profiles_are_exact_and_binding_scoped(self) -> None:
        term_a = (3, ((4, 1), (9, -1)))
        term_b = (7, ((2, 1),))
        first = SimpleNamespace(
            state_id="a-state", direction="forward",
            terms=(term_a, term_b), deficit=24, depth=1,
            goal_pairs=((0, 1),), junction_component_count=1,
            resource_columns=(3, 7), boundary_entries=((4, 1),),
            derivation_contexts=(("p",), ("q",)),
            application_key=("first",),
        )
        second = SimpleNamespace(
            state_id="b-state", direction="forward", terms=(term_b,),
            deficit=25, depth=2, goal_pairs=(),
            junction_component_count=0, resource_columns=(7,),
            boundary_entries=((2, 1),),
            derivation_contexts=(("r", "s"),),
            application_key=("second",),
        )
        demand_a = [11, [[5, 1]]]
        demand_b = [12, [[6, -1]]]
        bindings = (
            {
                "kind": "exact_application_witness", "cone_id": "c1",
                "demand_term": demand_a, "source_state_id": "source-a",
                "application_production_id": "prod-a",
                "obligation_id": "obligation-a",
                "result_state_id": "a-state",
            },
            {
                "kind": "legacy_suffix_demand_hit", "cone_id": "c1",
                "cone_ids": ["c1", "c2"],
                "demand_terms": [demand_a, demand_b],
                "source_state_id": "source-b",
                "application_production_id": "legacy-p",
                "legacy_ordinal": 17,
                "result_state_id": "a-state",
            },
            {
                "kind": "retained_literal_hit", "cone_id": "c3",
                "demand_term": demand_b, "source_state_id": "b-state",
                "application_production_id": None,
                "result_state_id": "b-state",
            },
        )
        profiles = _entry_seed_profiles((second, first), bindings)
        self.assertEqual([row["state_id"] for row in profiles],
                         ["a-state", "b-state"])
        row = profiles[0]
        self.assertEqual(row["exact_term_count"], 2)
        self.assertEqual(row["deficit"], 24)
        self.assertEqual(row["exact_goal_pairs"], [[0, 1]])
        self.assertEqual(row["goal_pair_count"], 1)
        self.assertEqual(row["junction_component_count"], 1)
        self.assertEqual(row["resource_columns"], [3, 7])
        self.assertEqual(row["resource_column_count"], 2)
        self.assertEqual(row["derivation_contexts"], [["p"], ["q"]])
        self.assertEqual(row["associated_entry_binding_count"], 2)
        self.assertEqual(row["demand_cone_ids"], ["c1", "c2"])
        self.assertEqual(row["source_state_ids"],
                         ["source-a", "source-b"])
        self.assertEqual(row["application_production_count"], 2)
        self.assertEqual(row["obligation_ids"], ["obligation-a"])
        self.assertEqual(row["legacy_ordinals"], [17])
        self.assertNotEqual(row["seed_profile_sha256"],
                            profiles[1]["seed_profile_sha256"])

    def test_manifest_freezes_environment_and_caps(self) -> None:
        report = manifest_report()
        self.assertEqual(report["status"], "frozen_finite_contract")
        self.assertFalse(report["apoly"]["neighbor_writes_allowed"])
        self.assertEqual(report["expected"]["learned_demand_arrows"], 641)
        self.assertEqual(report["expected"]["raw_entry_obligations"], 1_440)
        self.assertEqual(set(EXPECTED_PLAN15_DIGESTS), {
            "manifest_sha256", "report_sha256", "overlay_sha256",
            "census_sha256", "grammar_sha256", "chart_atlas_sha256",
            "ambiguity_sha256",
        })

    def test_status_command_is_producer_free_in_fresh_process(self) -> None:
        result = subprocess.run(
            [sys.executable, "-B", "u3_plan16.py", "status"],
            check=True, capture_output=True, text=True,
        )
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "producer_not_started")
        self.assertFalse(payload["producer_started_by_status"])

    def test_frontier_precedes_widening_or_parser(self) -> None:
        resume, cones, quotient, width = fixtures()
        cones["frontier_count"] = 1
        width["parser_license_count"] = 1
        self.assertEqual(
            _decision(resume, cones, quotient, width),
            "plan17_resume_smallest_exact_demand_cone_frontier",
        )

    def test_hit_precedes_every_other_lane(self) -> None:
        resume, cones, quotient, width = fixtures()
        resume["transition_ledger"]["status"] = "unknown_frontier"
        cones["coordinate_hit_cone_count"] = 1
        cones["frontier_count"] = 2
        self.assertEqual(
            _decision(resume, cones, quotient, width),
            "plan17_validate_coordinate_entry_transport_and_absorption",
        )

    def test_unretained_exact_application_witness_is_also_a_hit(self) -> None:
        resume, cones, quotient, width = fixtures()
        cones["coordinate_entry_witness_cone_count"] = 1
        self.assertEqual(
            _decision(resume, cones, quotient, width),
            "plan17_validate_coordinate_entry_transport_and_absorption",
        )

    def test_canonical_entry_count_takes_the_union_not_a_sum(self) -> None:
        resume, cones, quotient, width = fixtures()
        cones.update({
            "coordinate_entry_cone_count": 1,
            "coordinate_hit_cone_count": 1,
            "coordinate_entry_witness_cone_count": 1,
        })
        self.assertEqual(
            _decision(resume, cones, quotient, width),
            "plan17_validate_coordinate_entry_transport_and_absorption",
        )

    def test_entry_cone_union_deduplicates_retained_and_witness_hits(self) -> None:
        atlas = SimpleNamespace(
            cones=(
                SimpleNamespace(cone_id="a", hit_state_ids=("s",)),
                SimpleNamespace(cone_id="b", hit_state_ids=()),
            ),
            unique_obligations=(
                SimpleNamespace(cone_id="a", applicable_witnesses=(("s", "r"),)),
                SimpleNamespace(cone_id="b", applicable_witnesses=(("x", "y"),)),
            ),
        )
        self.assertEqual(_coordinate_entry_cone_ids(atlas), ("a", "b"))

    def test_resume_hit_enters_entry_cone_union_and_decision(self) -> None:
        demand = (7, ((2, 1),))
        hit = SimpleNamespace(demand_terms=(demand,))
        atlas = SimpleNamespace(cones=(), unique_obligations=())
        cone_ids = _coordinate_entry_cone_ids(atlas, (hit,))
        self.assertEqual(len(cone_ids), 1)
        resume, cones, quotient, width = fixtures()
        resume["transition_ledger"]["demand_hit_witness_count"] = 1
        self.assertEqual(
            _decision(resume, cones, quotient, width),
            "plan17_validate_coordinate_entry_transport_and_absorption",
        )

    def test_exact_application_witness_is_replayed_before_becoming_seed(self) -> None:
        demand = (7, ((2, 1),))
        source = SimpleNamespace(
            state_id="source", application_key=("source",), terms=(), depth=0,
            derivation_contexts=((),),
        )
        result = SimpleNamespace(
            state_id="result", application_key=("result",),
            terms=(demand,), depth=1, derivation_contexts=(("p",),),
        )
        obligation = SimpleNamespace(
            obligation_id="o", cone_id="c", demand_term=demand,
            application_production_id="p", required_terms=("need",),
            produced_terms=(demand,),
            applicable_witnesses=(("source", "result"),),
        )
        production = SimpleNamespace(
            production_id="p", required_terms=("need",),
            produced_terms=(demand,),
        )
        atlas = SimpleNamespace(
            state_by_id={"source": source},
            cones=(SimpleNamespace(
                cone_id="c", demand_term=demand, hit_state_ids=(),
            ),),
            unique_obligations=(obligation,),
        )
        registry = SimpleNamespace(by_id={"p": production})
        calls = []

        def apply(state, prod, grammar, *, interface_registry):
            calls.append((state.state_id, prod.production_id, grammar,
                          interface_registry))
            return result, "applied"

        def merge(left, right, *, interfaces):
            self.fail("an unretained witness should not need merging")

        seeds, bindings, counts = _reconstruct_entry_seed_states(
            atlas, registry, "grammar", "interfaces",
            apply_forward=apply, merge_states=merge,
            demand_terms=(demand,),
        )
        self.assertEqual(calls, [
            ("source", "p", "grammar", "interfaces"),
        ])
        self.assertEqual(tuple(row.state_id for row in seeds), ("result",))
        self.assertEqual(bindings[0]["result_state_id"], "result")
        self.assertEqual(counts["unretained_application_witness_count"], 1)

    def test_transport_closure_cap_is_inclusive_and_base_only(self) -> None:
        term_a = (1, ((1, 1),))
        term_b = (2, ((2, 1),))
        seed = SimpleNamespace(
            state_id="s0", application_key=("a",), terms=(term_a,), depth=0,
            derivation_contexts=((),),
        )
        result = SimpleNamespace(
            state_id="s1", application_key=("b",), terms=(term_b,), depth=1,
            derivation_contexts=(("p",),),
        )
        production = SimpleNamespace(
            production_id="p", kind="base", required_terms=(term_a,),
            grammar_production=SimpleNamespace(kind="junction_transport"),
        )

        def apply(state, prod, grammar, *, interface_registry):
            return result, "applied"

        def merge(left, right, *, interfaces):
            return left

        states, metadata = _compose_entry_transport_component(
            (seed,), (production,), "grammar", "interfaces",
            apply_forward=apply, merge_states=merge,
            maximum_transition_replays=0,
        )
        self.assertEqual(tuple(row.state_id for row in states), ("s0",))
        self.assertEqual(metadata["status"], "unknown_frontier")
        self.assertEqual(metadata["transition_replay_count"], 0)
        self.assertEqual(metadata["frontier"]["source_state_id"], "s0")
        self.assertEqual(metadata["frontier"]["production_id"], "p")
        self.assertEqual(
            metadata["frontier"]["pending_source_contexts"], [[]],
        )
        self.assertEqual(
            metadata["frontier"]["processed_prefix_sha256"],
            metadata["transition_set_sha256"],
        )

    def test_entry_derivation_replays_in_order_from_literal_root(self) -> None:
        term0 = (0, ((0, 1),))
        term1 = (1, ((1, 1),))
        root = SimpleNamespace(
            state_id="root", direction="forward", terms=(term0,),
            boundary_entries=(), goal_pairs=(), depth=0,
            derivation=(), derivation_contexts=((),),
            resource_columns=(), junction_component_count=0,
            application_key=("root",),
        )
        p = SimpleNamespace(production_id="p")
        q = SimpleNamespace(production_id="q")
        mid = SimpleNamespace(
            state_id="mid", direction="forward", terms=(term1,),
            boundary_entries=((1, 1),), goal_pairs=(), depth=1,
            derivation=("p",), derivation_contexts=(("p",),),
            resource_columns=(0, 1), junction_component_count=0,
            application_key=("mid",),
        )
        seed = SimpleNamespace(
            state_id="seed", direction="forward", terms=(term0,),
            boundary_entries=(), goal_pairs=(), depth=2,
            derivation=("p", "q"),
            derivation_contexts=(("p", "q"),),
            resource_columns=(0, 1), junction_component_count=0,
            application_key=("seed",),
        )

        def apply(state, production, grammar, *, interface_registry):
            if state is root and production is p:
                return mid, "applied"
            if state is mid and production is q:
                return seed, "applied"
            return None, "required_exact_source_absent"

        report = _validate_entry_seed_derivations(
            (seed,), {"p": p, "q": q},
            SimpleNamespace(root_terms=(term0,)), {},
            apply_forward=apply, root_state=root,
        )
        self.assertEqual(report["derivation_context_count"], 1)
        forged = SimpleNamespace(**{
            **vars(seed), "derivation": ("q", "p"),
            "derivation_contexts": (("q", "p"),),
        })
        with self.assertRaisesRegex(Exception, "ordered replay"):
            _validate_entry_seed_derivations(
                (forged,), {"p": p, "q": q},
                SimpleNamespace(root_terms=(term0,)), {},
                apply_forward=apply, root_state=root,
            )
        forged_identity = SimpleNamespace(**{
            **vars(seed), "state_id": "forged",
        })
        with self.assertRaisesRegex(Exception, "exact state"):
            _validate_entry_seed_derivations(
                (forged_identity,), {"p": p, "q": q},
                SimpleNamespace(root_terms=(term0,)), {},
                apply_forward=apply, root_state=root,
            )

    def test_transport_replays_same_depth_new_context_for_same_pair(self) -> None:
        term = (1, ((1, 1),))
        seed = SimpleNamespace(
            state_id="s0", application_key=("same",), terms=(term,), depth=1,
            derivation=("a",), derivation_contexts=(("a",),),
        )
        production = SimpleNamespace(
            production_id="p", kind="base", required_terms=(term,),
            grammar_production=SimpleNamespace(kind="junction_transport"),
        )
        seen_contexts = []

        def merged_state(contexts):
            return SimpleNamespace(
                state_id="s0", application_key=("same",), terms=(term,),
                depth=1, derivation=contexts[0],
                derivation_contexts=contexts,
            )

        def apply(state, prod, grammar, *, interface_registry):
            seen_contexts.append(state.derivation_contexts)
            if len(seen_contexts) == 1:
                return merged_state((("a",), ("b",))), "applied"
            return None, "depth_cap"

        def merge(left, right, *, interfaces):
            contexts = tuple(sorted(set(
                left.derivation_contexts + right.derivation_contexts
            )))
            return merged_state(contexts)

        _, metadata = _compose_entry_transport_component(
            (seed,), (production,), "grammar", "interfaces",
            apply_forward=apply, merge_states=merge,
            maximum_transition_replays=2,
        )
        self.assertEqual(seen_contexts, [(("a",),), (("b",),)])
        self.assertEqual(metadata["transition_replay_count"], 2)
        self.assertEqual(metadata["status"], "complete")

    def test_known_entry_completion_requires_an_exhausted_real_entry_lane(self) -> None:
        entry = {
            "coordinate_entry_cone_count": 1,
            "eligible_typed_core_count": 0,
            "status": "complete_entries_no_typed_cores",
            "transport": {"status": "complete"},
            "derivation_validation": {
                "status": "passed_literal_root_replay",
            },
        }
        absorption = {
            "first_unvisited_candidate_id": None,
            "supplied_typed_core_count": 0,
            "queries_visited": 0,
        }
        self.assertTrue(_known_coordinate_entry_handling_completed(
            entry, absorption,
        ))
        entry["coordinate_entry_cone_count"] = 0
        self.assertFalse(_known_coordinate_entry_handling_completed(
            entry, absorption,
        ))
        entry["coordinate_entry_cone_count"] = 1
        entry["transport"]["status"] = "unknown_frontier"
        self.assertFalse(_known_coordinate_entry_handling_completed(
            entry, absorption,
        ))

    def test_completed_entry_lane_selects_micro_atlas_classification(self) -> None:
        resume, cones, quotient, width = fixtures()
        entry = {
            "coordinate_entry_cone_count": 2,
            "exact_entry_seed_count": 3,
            "eligible_typed_core_count": 0,
            "status": "complete_entries_no_typed_cores",
            "transport": {"status": "complete"},
            "derivation_validation": {
                "status": "passed_literal_root_replay",
            },
        }
        absorption = {
            "first_unvisited_candidate_id": None,
            "supplied_typed_core_count": 0,
            "queries_visited": 0,
            "rank23_presentation_count": 0,
        }
        self.assertEqual(
            _decision(
                resume, cones, quotient, width,
                entry_handling=entry, absorption=absorption,
            ),
            "plan17_classify_coordinate_entry_micro_atlas_and_"
            "smallest_core_fringe_obstruction",
        )
        incomplete = {**entry, "transport": {"status": "unknown_frontier"}}
        self.assertEqual(
            _decision(
                resume, cones, quotient, width,
                entry_handling=incomplete, absorption=absorption,
            ),
            "plan17_validate_coordinate_entry_transport_and_absorption",
        )

    def test_learned_summary_names_entry_cones_and_keeps_rank23_false(self) -> None:
        entry = {
            "coordinate_entry_cone_count": 2,
            "exact_entry_seed_count": 3,
            "eligible_typed_core_count": 0,
            "status": "complete_entries_no_typed_cores",
            "transport": {"status": "complete"},
            "derivation_validation": {
                "status": "passed_literal_root_replay",
            },
        }
        absorption = {
            "first_unvisited_candidate_id": None,
            "supplied_typed_core_count": 0,
            "queries_visited": 0,
            "rank23_presentation_count": 0,
        }
        learned = _learned_summary(
            entry, absorption, {"frontier_count": 1},
            {"quotient_authorizes_composition": False},
            {"parser_license_count": 0},
        )
        self.assertEqual(learned["coordinate_entry_cone_count"], 2)
        self.assertNotIn("coordinate_demand_hit_count", learned)
        self.assertFalse(learned["rank23_candidate_found"])

    def test_typed_entry_request_requires_all_nonflexible_factors(self) -> None:
        terms = tuple((index, ((index, 1),)) for index in range(23))
        state = SimpleNamespace(
            state_id="candidate", direction="forward", terms=terms,
            deficit=3, goal_pairs=((0, 1), (2, 3), (4, 5)),
        )
        records = tuple(
            SimpleNamespace(profile="111" if index else "222")
            for index in range(23)
        )

        class Request:
            def __init__(self, candidate_id, *args):
                self.candidate_id = candidate_id
                self.args = args

        requests, rejected = _typed_entry_closure_requests(
            (state,), records, {}, frozenset({"111"}),
            request_type=Request,
        )
        self.assertEqual(requests, ())
        self.assertEqual(rejected, {"untyped_nonflexible_factor": 1})
        requests, rejected = _typed_entry_closure_requests(
            (state,), records, {terms[0]: "factor"},
            frozenset({"111"}), request_type=Request,
        )
        self.assertEqual(len(requests), 1)
        self.assertEqual(rejected, {})

    def test_smallest_covering_shell_is_selected_by_measured_work(self) -> None:
        resume, cones, quotient, width = fixtures()
        for row in cones["widening"]["shells"]:
            row["support_covered_cut_count"] = 1
        self.assertEqual(
            _decision(resume, cones, quotient, width),
            "plan17_sign_smallest_cut_covering_weight3_211",
        )


if __name__ == "__main__":
    unittest.main()
