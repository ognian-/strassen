#!/usr/bin/env python3
"""Focused coordinator tests for the bounded Plan-28 phase order."""

from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from u3_plan28 import (
    CampaignDependencies, Plan28CoordinatorError, run_campaign,
    static_manifest,
)
from u3_plan28_bridge import BridgeSearchLimits


class _Record(SimpleNamespace):
    def to_data(self, **_options: object) -> dict[str, object]:
        return {
            key: value for key, value in vars(self).items()
            if not key.startswith("_")
        }


def _environment(tag: str = "same") -> dict[str, object]:
    return {
        "setup_sha256": tag, "worktree_setup_sha256": tag,
        "neighbor_head": tag, "status_sha256": tag,
        "tracked_diff_sha256": tag, "staged_diff_sha256": tag,
        "untracked_list_sha256": tag, "apoly_explicit_sha256": tag,
        "apoly_runtime_sha256": tag, "plan28_access_mode": "read_only",
        "apoly_python_executable": "/envs/apoly/bin/python",
        "campaign_python_executable": "/envs/apoly/bin/python",
        "campaign_interpreter_matches_apoly": True,
    }


class Plan28CoordinatorTests(unittest.TestCase):
    def _dependencies(
        self, *, drift: bool = False, wrong_interpreter: bool = False,
        bridge: object | None = None, replay: object | None = None,
    ):
        calls = []
        relations = tuple(_Record(relation=_Record(operation_id=f"r{i}"))
                          for i in range(15))
        live = _Record(services=(_Record(service_id="service"),))
        interfaces = _Record(interfaces=relations)
        paused = _Record(
            handoff_id="handoff", demands=tuple(range(15)),
            selectors=tuple(range(75)), active_plan27_processes=(),
        )
        catalog = _Record(
            catalog_id="catalog", families=(_Record(family_id="family"),),
            decoders=(_Record(decoder_sha256="decoder"),), decoded_nodes=(),
            bridge_nodes=(),
        )
        relative = _Record(catalog_id="relative", bridge_nodes=())
        outcomes = tuple(_Record(
            outcome_id=f"o{i}", selector_id=f"s{i}",
            disposition="budget_exhausted",
        ) for i in range(75))
        bridge_atlas = _Record(
            atlas_id="bridges", outcomes=outcomes,
            bridges=() if bridge is None else (bridge,), complete=True,
        )
        chart = _Record(atlas_id="chart", ambiguities=())
        measured = _Record(measurement_id="measure")
        decision = _Record(
            decision_id="decision", complete=True,
            recommendation="plan29_optimize_or_retarget_bounded_causal_port_search",
        )
        first_environment = _environment()
        if wrong_interpreter:
            first_environment = {
                **first_environment,
                "campaign_python_executable": "/usr/bin/python",
                "campaign_interpreter_matches_apoly": False,
            }
        snapshots = iter((first_environment, _environment("changed")
                          if drift else _environment()))

        def mark(name, result):
            def call(*_args, **_kwargs):
                calls.append(name)
                return result
            return call

        return CampaignDependencies(
            compile_live_handoff=mark("live", live),
            compile_interfaces=mark("interfaces", interfaces),
            compile_paused_handoff=mark("paused", paused),
            compile_catalog=mark("catalog", catalog),
            compile_relative=mark("relative", relative),
            compile_relative_incidence=mark("relative_incidence", ()),
            run_controls=mark("controls", {"complete": True}),
            synthesize_bridges=mark("bridges", bridge_atlas),
            replay_bridge=mark("replay", replay),
            compile_chart=mark("chart", chart),
            run_parser_controls=mark("parser_controls", {"complete": True}),
            measure=mark("measure", measured),
            decide=mark("decide", decision),
            independent_check=mark("check", {
                "passed": True, "complete": True,
                "decision_id": "decision",
            }),
            snapshot_environment=lambda: next(snapshots),
            compare_environment=lambda before, after: {
                "identical": before == after,
                "setup_binding_unchanged": before["setup_sha256"]
                == after["setup_sha256"],
                "apoly_environment_unchanged": before["apoly_explicit_sha256"]
                == after["apoly_explicit_sha256"],
                "campaign_interpreter_matches_apoly": (
                    before["campaign_interpreter_matches_apoly"] is True
                    and after["campaign_interpreter_matches_apoly"] is True
                ),
                "plan28_access_mode": "read_only",
            },
        ), calls

    def test_manifest_forbids_the_massive_plan27_checker(self) -> None:
        manifest = static_manifest()
        self.assertIn("resume_plan27_checker", manifest["excluded"])
        self.assertFalse(manifest["scope"]["large_plan27_scan_allowed"])
        self.assertEqual(manifest["live_default"]["workers"], 1)

    def test_campaign_runs_all_bounded_phases_and_writes_atomically(self) -> None:
        dependencies, calls = self._dependencies()
        with TemporaryDirectory() as temporary:
            artifact = Path(temporary) / "result.json"
            checkpoint = Path(temporary) / "checkpoint.json"
            report = run_campaign(
                dependencies=dependencies,
                limits=BridgeSearchLimits(
                    max_live_states=10, seconds_per_selector=0.1,
                ),
                artifact_path=artifact, checkpoint_path=checkpoint,
            )
            self.assertTrue(artifact.is_file())
            self.assertTrue(checkpoint.is_file())
            self.assertGreater(report["artifact"]["byte_count"], 0)
        self.assertEqual(calls, [
            "live", "interfaces", "paused", "catalog", "relative",
            "relative_incidence", "controls", "bridges", "chart",
            "parser_controls", "measure", "decide", "check",
        ])
        self.assertFalse(report["plan27_checker_was_resumed"])

    def test_environment_drift_fails_closed(self) -> None:
        dependencies, _calls = self._dependencies(drift=True)
        with self.assertRaisesRegex(Plan28CoordinatorError, "Environment A"):
            run_campaign(
                dependencies=dependencies, artifact_path=None,
                checkpoint_path=None,
                limits=BridgeSearchLimits(
                    max_live_states=10, seconds_per_selector=0.1,
                ),
            )

    def test_wrong_campaign_interpreter_fails_before_compilation(self) -> None:
        dependencies, calls = self._dependencies(wrong_interpreter=True)
        with self.assertRaisesRegex(
            Plan28CoordinatorError, "declared Environment-A/apoly interpreter",
        ):
            run_campaign(
                dependencies=dependencies, artifact_path=None,
                checkpoint_path=None,
                limits=BridgeSearchLimits(
                    max_live_states=10, seconds_per_selector=0.1,
                ),
            )
        self.assertEqual(calls, [])

    def test_source_ready_but_inapplicable_bridge_is_not_replayed(self) -> None:
        bridge = _Record(
            bridge_id="not-applicable", source_ready=True, applicable=False,
        )
        dependencies, calls = self._dependencies(bridge=bridge)
        run_campaign(
            dependencies=dependencies, artifact_path=None,
            checkpoint_path=None,
            limits=BridgeSearchLimits(
                max_live_states=10, seconds_per_selector=0.1,
            ),
        )
        self.assertNotIn("replay", calls)

    def test_replay_exhaustion_is_propagated_to_report(self) -> None:
        bridge = _Record(
            bridge_id="applicable", source_ready=True, applicable=True,
        )
        replay = _Record(bridge_id="applicable", branch_exhausted=True)
        dependencies, _calls = self._dependencies(
            bridge=bridge, replay=replay,
        )
        report = run_campaign(
            dependencies=dependencies, artifact_path=None,
            checkpoint_path=None,
            limits=BridgeSearchLimits(
                max_live_states=10, seconds_per_selector=0.1,
            ),
        )
        self.assertTrue(report["runtime"]["replay_branch_exhausted"])
        self.assertEqual(
            report["runtime"]["replay_branch_exhausted_bridge_ids"],
            ["applicable"],
        )


if __name__ == "__main__":
    unittest.main()
