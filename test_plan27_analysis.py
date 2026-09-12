#!/usr/bin/env python3
"""Typed populations and total Plan-28 steering tests for Plan 27."""

from __future__ import annotations

from contextlib import closing
import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from u3_branch import stable_digest
from u3_plan27_analysis import (
    PLAN28_RECOMMENDATIONS, Plan27AnalysisError, classify_steering_stratum,
    co_minimal_residuals, compile_ambiguities, compile_plan27_analysis,
    compile_plan27_analysis_spooled, decide_plan28,
)


NAMES = ("D", "A", "Q", "S", "M", "K", "Z", "L")


def _pop(**values):
    result = {name: 0 for name in NAMES}
    result.update(values)
    return result


class Plan27AnalysisTests(unittest.TestCase):
    def test_total_plan28_ladder(self) -> None:
        cases = (
            (_pop(D=15), False, {}, False, "P"),
            (_pop(D=15, Q=1, S=1, M=1, K=1, Z=12), True, {}, False, "A"),
            (_pop(D=15, Q=1, S=1, M=1, K=1), True, {}, False, "B"),
            (_pop(D=15, Q=1, S=1, M=1), True, {}, False, "C"),
            (_pop(D=15, Q=1, S=1), True, {}, False, "D"),
            (_pop(D=15, Q=4), True, {"depth_three": 2}, True, "E"),
            (_pop(D=15, Q=4), True, {"peak_only": 3}, True, "F"),
            (_pop(D=15, Q=4), True, {"alphabet_hole": 1}, False, "G"),
            (_pop(D=15, Q=4), True, {"interface_conflict": 2}, False, "H"),
            (_pop(D=15), True, {"no_target_rooted_two_hop_path": 15},
             False, "I"),
        )
        for populations, complete, strata, improvement, expected in cases:
            with self.subTest(expected=expected):
                decision = decide_plan28(
                    populations, complete=complete, stratum_counts=strata,
                    any_strict_improvement=improvement,
                )
                self.assertEqual(decision.code, expected)
                self.assertEqual(
                    decision.recommendation, PLAN28_RECOMMENDATIONS[expected],
                )

    def test_compact_decision_preserves_legacy_streamed_identity(self) -> None:
        identifiers = tuple(sorted((stable_digest("left"), stable_digest("right"))))
        frontier = tuple(SimpleNamespace(residual_id=value)
                         for value in reversed(identifiers))
        populations = _pop(D=1)
        decision = decide_plan28(
            populations, complete=True,
            stratum_counts={"no_target_rooted_two_hop_path": 2},
            frontier=frontier,
        )
        legacy = {
            "schema": "plan27_plan28_decision_v1",
            "code": "I",
            "populations": [[name, populations[name]] for name in NAMES],
            "recommendation": PLAN28_RECOMMENDATIONS["I"],
            "complete": True,
            "stratum_counts": [[name, 2 if name ==
                                  "no_target_rooted_two_hop_path" else 0]
                                 for name in (
                                     "depth_three", "alphabet_hole", "peak_only",
                                     "interface_conflict",
                                     "no_target_rooted_two_hop_path",
                                 )],
            "frontier_ids": list(identifiers),
        }
        self.assertEqual(decision.decision_id, stable_digest(legacy))
        self.assertEqual(decision.frontier_count, 2)
        self.assertEqual(
            decision.frontier_id_sha256, stable_digest(list(identifiers)),
        )
        self.assertNotIn("frontier_ids", decision.to_data())

    def test_improved_unclassified_frontier_fails_instead_of_guessing(self) -> None:
        with self.assertRaisesRegex(
            Plan27AnalysisError, "improved two-hop residual",
        ):
            decide_plan28(
                _pop(D=15, Q=2), complete=True,
                stratum_counts={"no_target_rooted_two_hop_path": 1},
                any_strict_improvement=True,
            )

    def test_strata_separate_depth_alphabet_peak_and_interface(self) -> None:
        producers = frozenset({"a", "b"})
        self.assertEqual(classify_steering_stratum(
            SimpleNamespace(missing_witness_ids=("a", "b"),
                            first_failure="missing"),
            producer_witness_ids=producers,
        ), "depth_three")
        self.assertEqual(classify_steering_stratum(
            SimpleNamespace(missing_witness_ids=("a", "c"),
                            first_failure="missing"),
            producer_witness_ids=producers,
        ), "alphabet_hole")
        self.assertEqual(classify_steering_stratum(
            SimpleNamespace(missing_witness_ids=(), peak_excess=2,
                            collision_columns=(), first_failure="peak"),
            producer_witness_ids=producers,
        ), "peak_only")
        self.assertEqual(classify_steering_stratum(
            SimpleNamespace(missing_witness_ids=(), peak_excess=0,
                            collision_columns=(61348,),
                            first_failure="target_collision"),
            producer_witness_ids=producers,
        ), "interface_conflict")

    def test_co_minimal_frontier_preserves_exact_ties(self) -> None:
        rows = tuple(SimpleNamespace(
            residual_id=name, relation_id="r", demand_id="d",
            authority="sequential", first_failure="missing",
            missing_witness_ids=("x",), collision_columns=(),
            cost=cost,
        ) for name, cost in (
            ("a", (2, 1, 0)), ("b", (2, 1, 0)), ("c", (3, 2, 0)),
        ))
        result = co_minimal_residuals(rows)
        self.assertEqual({row.residual_id for row in result}, {"a", "b"})

    def test_compile_keeps_authority_populations_separate(self) -> None:
        demands = tuple(SimpleNamespace(
            demand_id=f"d:{index}", relation_id=f"r:{index}",
            missing_companions=(),
        ) for index in range(2))
        interfaces = SimpleNamespace(
            interfaces=demands, services=(), postings=(), complete=True,
        )
        presentations = tuple(SimpleNamespace(
            presentation_id=f"p:{authority}", relation_id="r:0",
            demand_id="d:0", authority=authority,
        ) for authority in (
            "sequential", "atomic_pair_plus_service", "fully_atomic",
        ))
        presentation_atlas = SimpleNamespace(
            presentations=presentations, residuals=(), complete=True,
            cursor=None, root_presentation_count=1156,
        )
        prefix = tuple(SimpleNamespace(
            presentation_id=row.presentation_id,
            replay_id=stable_digest(("replay", row.presentation_id)),
            relation_id=row.relation_id, demand_id=row.demand_id,
            authority=row.authority, source_ready=True, materialized=True,
            first_failure=None, missing_witness_ids=(),
            collision_columns=(), checkpoint=None, cost=(2, 0, 0),
        ) for row in presentations)
        continuations = tuple(SimpleNamespace(
            presentation_id=row.presentation_id,
            continuation_id=stable_digest(("tail", row.presentation_id)),
            authority=row.authority, k4_committed=True,
            coordinate_success=(row.authority == "sequential"),
            first_failure=(None if row.authority == "sequential"
                           else "chart:blocked"),
            relation_id=row.relation_id, demand_id=row.demand_id,
            missing_witness_ids=(), collision_columns=(), cost=(2, 0, 0),
        ) for row in presentations)
        replay = SimpleNamespace(
            prefix_replays=prefix, continuations=continuations, complete=True,
        )
        atlas = compile_plan27_analysis(
            SimpleNamespace(), interfaces, presentation_atlas, replay,
        )
        self.assertEqual(dict(atlas.populations), {
            "D": 2, "A": 1156, "Q": 3, "S": 3, "M": 3,
            "K": 3, "Z": 1, "L": 0,
        })
        by_authority = {
            name: dict(values) for name, values in atlas.authority_populations
        }
        self.assertEqual(by_authority["sequential"]["Z"], 1)
        self.assertEqual(by_authority["fully_atomic"]["Z"], 0)
        self.assertEqual(atlas.decision.code, "A")

    def test_missing_multiset_improvement_preserves_multiplicity(self) -> None:
        witness = SimpleNamespace(term_sha256="x")
        interfaces = SimpleNamespace(
            interfaces=(SimpleNamespace(
                demand_id="d", relation_id="r",
                missing_companions=(witness, witness),
            ),), services=(SimpleNamespace(operation=SimpleNamespace(
                produced_terms=(witness,),
            )),), complete=True,
        )
        residual = SimpleNamespace(
            residual_id="source", presentation_id="p", relation_id="r",
            demand_id="d", authority="sequential", first_failure="missing",
            missing_witness_ids=("x",), collision_columns=(), cost=(2, 1),
        )
        presentations = SimpleNamespace(
            presentations=(SimpleNamespace(
                presentation_id="p", relation_id="r", demand_id="d",
                authority="sequential",
            ),), residuals=(residual,), complete=True, cursor=None,
        )
        replay = SimpleNamespace(prefix_replays=(), continuations=(), complete=True)
        atlas = compile_plan27_analysis(
            SimpleNamespace(), interfaces, presentations, replay,
        )
        self.assertTrue(atlas.frontier[0].strict_improvement)
        self.assertEqual(atlas.frontier[0].steering_stratum, "depth_three")
        self.assertEqual(atlas.decision.code, "E")

    def test_materialized_without_r2_reaches_k4_frontier_and_decision_c(self) -> None:
        interface = SimpleNamespace(
            demand_id="d", relation_id="r", missing_companions=(),
        )
        interfaces = SimpleNamespace(
            interfaces=(interface,), services=(), complete=True,
        )
        presentation = SimpleNamespace(
            presentation_id="p", relation_id="r", demand_id="d",
            authority="sequential",
        )
        presentations = SimpleNamespace(
            presentations=(presentation,), residuals=(), complete=True,
            cursor=None, root_presentation_count=1156,
        )
        prefix = SimpleNamespace(
            presentation_id="p", replay_id=stable_digest("r2-prefix"),
            relation_id="r", demand_id="d", authority="sequential",
            source_ready=True, materialized=True,
            collapsed_boundary_ready=False,
            collapsed_boundary_failure="exact_r2_absent", first_failure=None,
            missing_witness_ids=(), collision_columns=(), checkpoint=None,
            cost=(2, 0, 0, 0, 1),
        )
        replay = SimpleNamespace(
            prefix_replays=(prefix,), continuations=(), complete=True,
        )
        atlas = compile_plan27_analysis(
            SimpleNamespace(), interfaces, presentations, replay,
        )
        self.assertEqual(dict(atlas.populations)["S"], 1)
        self.assertEqual(dict(atlas.populations)["M"], 1)
        self.assertEqual(dict(atlas.populations)["K"], 0)
        self.assertEqual(atlas.decision.code, "C")
        self.assertEqual(
            len(dict(atlas.frontiers_by_layer)["k4_readiness"]), 1,
        )

    def test_order_and_authority_ambiguities_do_not_inflate_L(self) -> None:
        occurrence = SimpleNamespace(
            witness=SimpleNamespace(term_sha256="w"), owners=("owner",),
        )
        state = SimpleNamespace(
            occurrences=(occurrence,), remaining_resources=(),
            used_resources=(), boundary_entries=(), goal_pairs=(),
            formal_discharged=True,
        )
        rows = (
            SimpleNamespace(
                presentation_id="p1", replay_id="r1", materialized=True,
                authority="sequential", checkpoint=state,
                stages=(SimpleNamespace(operation_id="a"),
                        SimpleNamespace(operation_id="b")),
            ),
            SimpleNamespace(
                presentation_id="p2", replay_id="r2", materialized=True,
                authority="sequential", checkpoint=state,
                stages=(SimpleNamespace(operation_id="b"),
                        SimpleNamespace(operation_id="a")),
            ),
            SimpleNamespace(
                presentation_id="p3", replay_id="r3", materialized=True,
                authority="fully_atomic", checkpoint=state,
                stages=(SimpleNamespace(operation_id="fused"),),
            ),
        )
        ambiguities = compile_ambiguities(SimpleNamespace(prefix_replays=rows))
        self.assertEqual(len(ambiguities), 1)
        self.assertEqual(
            ambiguities[0].classification,
            "atomic_versus_sequential_comparison",
        )
        self.assertTrue(ambiguities[0].preimage_pairs)
        self.assertEqual(
            ambiguities[0].to_data()["signed_difference_counter"], [],
        )

    def test_ambiguity_requires_identical_target_provenance(self) -> None:
        occurrence = SimpleNamespace(
            occurrence_id="target", producer_id="g:one",
            witness=SimpleNamespace(term_sha256="w"), owners=("owner",),
        )
        state = SimpleNamespace(
            occurrences=(occurrence,), remaining_resources=(),
            used_resources=(), boundary_entries=(), goal_pairs=(),
            formal_discharged=True,
        )
        rows = tuple(SimpleNamespace(
            presentation_id=f"p:{index}", replay_id=f"replay:{index}",
            relation_id=relation, target_occurrence_id="target",
            materialized=True, authority="sequential", checkpoint=state,
            stages=(SimpleNamespace(operation_id=f"op:{index}"),),
        ) for index, relation in enumerate(("g:one", "g:two")))
        self.assertEqual(
            compile_ambiguities(SimpleNamespace(prefix_replays=rows)), (),
        )

    def test_spooled_analysis_keeps_full_residual_and_exact_identity(self) -> None:
        interface = SimpleNamespace(
            demand_id="d", relation_id="r",
            missing_companions=(SimpleNamespace(term_sha256="x"),),
        )
        interfaces = SimpleNamespace(
            interfaces=(interface,), services=(), complete=True,
        )
        presentation = SimpleNamespace(
            presentation_id="p", relation_id="r", demand_id="d",
            authority="sequential", peak_weight=0,
        )
        presentations = SimpleNamespace(
            presentations=(presentation,), residuals=(), complete=True,
            cursor=None, root_presentation_count=1156,
        )
        prefix = SimpleNamespace(
            presentation_id="p", replay_id="rp", relation_id="r",
            demand_id="d", authority="sequential", source_ready=False,
            materialized=False, collapsed_boundary_ready=False,
            first_failure="external_source_prerequisite_absent",
            missing_witness_ids=("x",), collision_columns=(),
            cost=(2, 1, 0, 0, 1), checkpoint=None,
        )
        replay = SimpleNamespace(
            prefix_replays=(prefix,), continuations=(), complete=True,
        )
        memory = compile_plan27_analysis(
            SimpleNamespace(), interfaces, presentations, replay,
        )
        with TemporaryDirectory() as directory:
            path = Path(directory) / "analysis.sqlite3"
            spooled = compile_plan27_analysis_spooled(
                SimpleNamespace(), interfaces, presentations, replay,
                spool_path=str(path),
            )
            self.assertEqual(spooled.analysis_id, memory.analysis_id)
            self.assertEqual(dict(spooled.populations), dict(memory.populations))
            self.assertEqual(
                [row.residual_id for row in spooled.residuals],
                [row.residual_id for row in memory.residuals],
            )
            self.assertEqual(
                [row.residual_id for row in spooled.frontier],
                [row.residual_id for row in memory.frontier],
            )
            self.assertEqual(spooled.decision, memory.decision)
            self.assertEqual(
                tuple(spooled.residuals.iter_parent("rp")),
                tuple(spooled.residuals),
            )
            with closing(sqlite3.connect(path)) as connection:
                residual_columns = {
                    str(row[1]) for row in connection.execute(
                        "PRAGMA table_info(residuals)"
                    )
                }
                frontier_columns = {
                    str(row[1]) for row in connection.execute(
                        "PRAGMA table_info(frontier)"
                    )
                }
                self.assertNotIn("payload", residual_columns)
                self.assertNotIn("payload", frontier_columns)
                self.assertEqual(
                    connection.execute(
                        "SELECT typeof(residual_id),length(residual_id) "
                        "FROM residuals"
                    ).fetchone(),
                    ("blob", 32),
                )
                connection.execute("UPDATE residuals SET c0=c0+1")
                connection.commit()
            with self.assertRaisesRegex(
                Plan27AnalysisError, "residual identity",
            ):
                tuple(spooled.residuals)
            spooled.close()
            self.assertTrue(path.exists())

    def test_spooled_population_aggregation_remains_per_presentation(self) -> None:
        interfaces = SimpleNamespace(
            interfaces=(SimpleNamespace(
                demand_id="d", relation_id="r", missing_companions=(),
            ),), services=(), complete=True,
        )
        presentation = SimpleNamespace(
            presentation_id="p", relation_id="r", demand_id="d",
            authority="sequential", peak_weight=0,
        )
        presentations = SimpleNamespace(
            presentations=(presentation,), residuals=(), complete=True,
            cursor=None, root_presentation_count=1156,
        )
        prefixes = tuple(SimpleNamespace(
            presentation_id="p", replay_id=f"rp:{ordinal}", relation_id="r",
            demand_id="d", authority="sequential",
            source_ready=bool(ordinal), materialized=True,
            collapsed_boundary_ready=True, first_failure=None,
            missing_witness_ids=(), collision_columns=(), cost=(2, 0),
            checkpoint=None,
        ) for ordinal in range(2))
        continuations = tuple(SimpleNamespace(
            presentation_id="p", continuation_id=f"tail:{ordinal}",
            presentation_replay_id=f"rp:{ordinal % 2}",
            authority="sequential", k4_committed=(ordinal == 2),
            coordinate_success=(ordinal != 0), first_failure=None,
            missing_witness_ids=(), collision_columns=(),
        ) for ordinal in range(3))
        replay = SimpleNamespace(
            prefix_replays=prefixes, continuations=continuations,
            complete=True,
        )
        memory = compile_plan27_analysis(
            SimpleNamespace(), interfaces, presentations, replay,
        )
        with TemporaryDirectory() as directory:
            spooled = compile_plan27_analysis_spooled(
                SimpleNamespace(), interfaces, presentations, replay,
                spool_path=str(Path(directory) / "aggregate.sqlite3"),
            )
            self.assertEqual(spooled.analysis_id, memory.analysis_id)
            self.assertEqual(dict(spooled.populations), {
                "D": 1, "A": 1156, "Q": 1, "S": 1, "M": 1,
                "K": 1, "Z": 2, "L": 0,
            })
            by_authority = {
                name: dict(rows)
                for name, rows in spooled.authority_populations
            }
            self.assertEqual(by_authority["sequential"], {
                "Q": 1, "S": 1, "M": 1, "K": 1, "Z": 2,
            })


if __name__ == "__main__":
    unittest.main()
