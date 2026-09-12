#!/usr/bin/env python3
"""Authoritative, gated Environment-A replay for Plan 27."""

from __future__ import annotations

from functools import lru_cache
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch


LIVE = os.environ.get("PLAN27_RUN_LIVE_APOLY") == "1"


class Plan27StreamingLifecycleTests(unittest.TestCase):
    def test_live_report_path_reuses_saved_authoritative_json(self) -> None:
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            path.write_text('{"marker":"authoritative"}', encoding="utf-8")
            _report.cache_clear()
            try:
                with patch.dict(
                    os.environ, {"PLAN27_LIVE_REPORT_PATH": str(path)},
                ):
                    self.assertEqual(
                        _report(), {"marker": "authoritative"},
                    )
            finally:
                _report.cache_clear()

    def test_stage_metadata_cannot_hide_unfinalized_internal_table(self) -> None:
        from tempfile import TemporaryDirectory

        from u3_plan27 import _finalized_spool
        from u3_plan27_spool import SQLiteSpool

        with TemporaryDirectory() as directory:
            path = str(Path(directory) / "schedule.sqlite")
            with SQLiteSpool(path) as spool:
                spool.reset("rows")
                spool.set_meta("schedule", complete=False)
                # Bypass the guarded publisher to simulate stale metadata.
                spool.connection.execute(
                    "UPDATE plan27_meta SET value='true' "
                    "WHERE scope='schedule' AND key='complete'"
                )
                spool.connection.commit()
            self.assertFalse(_finalized_spool(path, "schedule"))

    def test_streaming_rejects_unbounded_full_row_export(self) -> None:
        from u3_plan27 import Plan27CoordinatorError, run_campaign

        with self.assertRaisesRegex(
            Plan27CoordinatorError, "compact reports only",
        ):
            run_campaign(streaming=True, include_rows=True)

    def test_coordinator_owns_finalizes_and_removes_all_stage_spools(self) -> None:
        from u3_plan27 import (
            STREAMING_STAGE_FILENAMES, STREAMING_STAGE_SCOPES, run_campaign,
        )
        from u3_plan27_spool import SQLiteSpool

        observed: dict[str, object] = {}

        def scoped(**options: object) -> dict[str, object]:
            paths = dict(options["spool_paths"])
            observed["paths"] = paths
            observed["root"] = str(Path(next(iter(paths.values()))).parent)
            self.assertEqual(set(paths), set(STREAMING_STAGE_FILENAMES))
            for stage, path in paths.items():
                with SQLiteSpool(path) as spool:
                    spool.set_meta(
                        STREAMING_STAGE_SCOPES[stage], complete=True,
                    )
            return {
                "schedule": {"identity_protocol": "schedule:test:v1"},
                "presentations": {
                    "identity_protocol": "presentations:test:v1",
                },
                "replay": {"identity_protocol": "replay:test:v1"},
                "analysis": {"identity_protocol": "analysis:test:v1"},
                "independent_check": {
                    "identity_protocol": "checker:test:v1",
                },
            }

        with patch("u3_plan27._run_campaign_scoped", side_effect=scoped):
            report = run_campaign(streaming=True)
        self.assertFalse(Path(str(observed["root"])).exists())
        self.assertTrue(report["storage"]["cleanup_complete"])
        self.assertTrue(report["storage"]["all_stage_artifacts_finalized"])
        self.assertNotIn(str(observed["root"]), json.dumps(report))
        self.assertEqual(report["storage"]["identity_protocols"], {
            "schedule": "schedule:test:v1",
            "presentations": "presentations:test:v1",
            "replay": "replay:test:v1",
            "analysis": "analysis:test:v1",
            "checker": "checker:test:v1",
        })

    def test_coordinator_removes_spools_when_a_phase_fails(self) -> None:
        from u3_plan27 import run_campaign

        observed: dict[str, str] = {}

        def fail(**options: object) -> dict[str, object]:
            paths = dict(options["spool_paths"])
            observed["root"] = str(Path(next(iter(paths.values()))).parent)
            Path(next(iter(paths.values()))).touch()
            raise RuntimeError("injected streaming phase failure")

        with patch("u3_plan27._run_campaign_scoped", side_effect=fail):
            with self.assertRaisesRegex(RuntimeError, "injected"):
                run_campaign(streaming=True)
        self.assertFalse(Path(observed["root"]).exists())

    def test_caller_owned_root_survives_and_is_not_an_identity_input(self) -> None:
        from tempfile import TemporaryDirectory

        from u3_plan27 import (
            STREAMING_STAGE_SCOPES, run_campaign,
        )
        from u3_plan27_spool import SQLiteSpool

        observed: dict[str, object] = {}

        def scoped(**options: object) -> dict[str, object]:
            paths = dict(options["spool_paths"])
            observed.update(options)
            for stage, path in paths.items():
                with SQLiteSpool(path) as spool:
                    spool.set_meta(
                        STREAMING_STAGE_SCOPES[stage], complete=True,
                    )
            return {
                "schedule": {}, "presentations": {}, "replay": {},
                "analysis": {}, "independent_check": {},
            }

        with TemporaryDirectory() as directory:
            root = Path(directory) / "retained-plan27"
            with patch("u3_plan27._run_campaign_scoped", side_effect=scoped):
                report = run_campaign(streaming=True, spool_root=root)
            self.assertTrue(root.is_dir())
            self.assertTrue(all(path.is_file() for path in root.iterdir()))
            self.assertEqual(observed["resume_composition"], False)
            self.assertEqual(observed["recover_uncheckpointed"], False)
            self.assertEqual(
                report["storage"]["mode"], "caller_owned_sqlite_spools",
            )
            self.assertFalse(report["storage"]["coordinator_owned"])
            self.assertTrue(report["storage"]["artifacts_retained"])
            self.assertNotIn(str(root), json.dumps(report))

    def test_explicit_resume_forwards_legacy_recovery_without_cleanup(self) -> None:
        from tempfile import TemporaryDirectory

        from u3_plan27 import (
            STREAMING_STAGE_FILENAMES, STREAMING_STAGE_SCOPES, run_campaign,
        )
        from u3_plan27_spool import SQLiteSpool

        observed: dict[str, object] = {}

        def scoped(**options: object) -> dict[str, object]:
            paths = dict(options["spool_paths"])
            observed.update(options)
            for stage, path in paths.items():
                with SQLiteSpool(path) as spool:
                    spool.set_meta(
                        STREAMING_STAGE_SCOPES[stage], complete=True,
                    )
            return {
                "schedule": {}, "presentations": {}, "replay": {},
                "analysis": {}, "independent_check": {},
            }

        with TemporaryDirectory() as directory:
            root = Path(directory) / "resume-plan27"
            root.mkdir()
            presentation_path = root / STREAMING_STAGE_FILENAMES[
                "presentations"
            ]
            schedule_path = root / STREAMING_STAGE_FILENAMES["schedule"]
            with SQLiteSpool(schedule_path) as spool:
                spool.set_meta("schedule", complete=True)
            with SQLiteSpool(presentation_path) as spool:
                spool.set_meta("composition", complete=False)
            with patch("u3_plan27._run_campaign_scoped", side_effect=scoped):
                report = run_campaign(
                    streaming=True, spool_root=root, resume=True,
                    recover_uncheckpointed=True,
                )
            self.assertTrue(root.is_dir())
            self.assertEqual(observed["resume_composition"], True)
            self.assertEqual(observed["recover_uncheckpointed"], True)
            self.assertTrue(report["storage"]["artifacts_retained"])

    def test_resume_requires_explicit_root_and_fresh_downstream(self) -> None:
        from tempfile import TemporaryDirectory

        from u3_plan27 import (
            Plan27CoordinatorError, STREAMING_STAGE_FILENAMES, run_campaign,
        )

        with self.assertRaisesRegex(
            Plan27CoordinatorError, "explicit caller-owned",
        ):
            run_campaign(streaming=True, resume=True)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / STREAMING_STAGE_FILENAMES["presentations"]).write_bytes(
                b"legacy-composition",
            )
            (root / STREAMING_STAGE_FILENAMES["replay"]).write_bytes(
                b"partial-replay",
            )
            with self.assertRaisesRegex(
                Plan27CoordinatorError, "fresh downstream.*replay",
            ):
                run_campaign(streaming=True, spool_root=root, resume=True)

    def test_incomplete_stage_marker_is_rejected_then_removed(self) -> None:
        from u3_plan27 import STREAMING_STAGE_SCOPES, run_campaign
        from u3_plan27_spool import SQLiteSpool

        observed: dict[str, str] = {}

        def incomplete(**options: object) -> dict[str, object]:
            paths = dict(options["spool_paths"])
            observed["root"] = str(Path(next(iter(paths.values()))).parent)
            for stage, path in paths.items():
                with SQLiteSpool(path) as spool:
                    spool.set_meta(
                        STREAMING_STAGE_SCOPES[stage],
                        complete=stage != "analysis",
                    )
            return {
                "schedule": {}, "presentations": {}, "replay": {},
                "analysis": {}, "independent_check": {},
            }

        with patch("u3_plan27._run_campaign_scoped", side_effect=incomplete):
            with self.assertRaisesRegex(ValueError, "not finalized"):
                run_campaign(streaming=True)
        self.assertFalse(Path(observed["root"]).exists())


def _take(value: dict[str, object], names: tuple[str, ...]) -> dict[str, object]:
    return {name: value[name] for name in names}


def _compact_report(report: dict[str, object]) -> dict[str, object]:
    handoff = report["handoff"]
    interfaces = report["interfaces"]
    schedule = report["schedule"]
    presentations = report["presentations"]
    replay = report["replay"]
    analysis = report["analysis"]
    checked = report["independent_check"]
    environment = report["environment"]
    postings = interfaces["postings"]
    before = environment["before"]
    after = environment["after"]
    environment_keys = (
        "setup_binding_source", "setup_sha256", "worktree_setup_sha256",
        "worktree_setup_matches_binding", "neighbor_head", "status_sha256",
        "tracked_diff_sha256", "staged_diff_sha256",
        "untracked_list_sha256", "apoly_explicit_sha256",
        "apoly_python_executable", "apoly_python_version",
        "apoly_python_implementation", "deterministic_environment",
        "apoly_runtime_sha256", "neighbor_writes_performed",
        "environment_install_or_upgrade_performed", "access_mode",
    )
    return {
        "schema": "plan27_live_compact_report_v1",
        "handoff": {
            **_take(handoff, (
            "handoff_id", "plan26_handoff_id", "shell_result_id",
            "connector_atlas_id", "replay_atlas_id", "analysis_id",
            "decision_id", "plan26_populations", "plan26_recommendation",
            "support_schedule_count", "signed_relation_count",
            "incident_support_count", "one_service_logical_rows",
            "first_stage_seam_pair_count", "first_stage_variant_count",
            "first_stage_viable_count", "peak_ceiling",
            )),
            "exact_relation_count": len(handoff["exact_relation_ids"]),
            "demand_count": len(handoff["demand_ids"]),
            "service_count": len(handoff["service_ids"]),
            "selector_residual_count": len(handoff["selector_residual_ids"]),
        },
        "plan26_calibration": report["plan26_calibration"],
        "interfaces": {
            **_take(interfaces, (
                "handoff_id", "interface_count", "selector_lift_count",
                "service_count", "complete", "postings_id", "atlas_id",
            )),
            "postings": _take(postings, ("postings_id", "port_count")),
        },
        "schedule": _take(schedule, (
            "root_presentation_count", "seam_pair_count", "candidate_count",
            "candidate_universe_count", "raw_square_count", "complete",
            "cursor", "universe_id", "schedule_id",
        )),
        "presentations": _take(presentations, (
            "presentation_count", "presentation_universe_count",
            "candidate_count", "kind_counts", "source_ready_kind_counts",
            "source_ready_count", "residual_count", "complete", "cursor",
            "universe_id", "atlas_id",
        )),
        "replay": _take(replay, (
            "presentation_atlas_id", "complete", "prefix_replay_count",
            "continuation_count", "source_ready_count", "materialized_count",
            "k4_commit_count", "success_count", "authority_counts",
            "failure_counts", "continuation_failure_counts",
            "prefix_rows_sha256", "continuation_rows_sha256", "atlas_id",
        )),
        "analysis": {
            **_take(analysis, (
                "populations", "authority_populations", "residual_count",
                "frontier_count", "frontier_sha256", "frontiers_by_layer",
                "stratum_counts", "ambiguity_count", "complete",
                "analysis_id",
            )),
            "decision": analysis["decision"],
        },
        "independent_check": _take(checked, (
            "passed", "complete", "populations", "decision",
            "interface_report", "schedule_report", "presentation_report",
            "replay_report", "analysis_report", "report_sha256",
        )),
        "environment": {
            "before": _take(before, environment_keys),
            "after": _take(after, environment_keys),
            "comparison": environment["comparison"],
        },
        "storage": report["storage"],
        "exactly_one_plan28_recommendation": report[
            "exactly_one_plan28_recommendation"
        ],
    }


@lru_cache(maxsize=1)
def _report() -> dict[str, object]:
    saved_report = os.environ.get("PLAN27_LIVE_REPORT_PATH")
    if saved_report:
        value = json.loads(Path(saved_report).read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise ValueError("PLAN27_LIVE_REPORT_PATH is not a JSON object")
        return value
    from u3_plan27 import run_campaign

    return run_campaign(include_rows=False, streaming=True)


@unittest.skipUnless(LIVE, "set PLAN27_RUN_LIVE_APOLY=1 for full live replay")
class Plan27LiveApolyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = _report()

    @classmethod
    def tearDownClass(cls) -> None:
        print("PLAN27_LIVE_REPORT=" + json.dumps(
            _compact_report(cls.report), sort_keys=True, separators=(",", ":"),
        ))

    def test_every_phase_and_independent_check_complete(self) -> None:
        self.assertTrue(self.report["interfaces"]["complete"])
        self.assertTrue(self.report["schedule"]["complete"])
        self.assertIsNone(self.report["schedule"]["cursor"])
        self.assertTrue(self.report["presentations"]["complete"])
        self.assertIsNone(self.report["presentations"]["cursor"])
        self.assertTrue(self.report["replay"]["complete"])
        self.assertTrue(self.report["analysis"]["complete"])
        self.assertTrue(self.report["independent_check"]["passed"])
        self.assertTrue(self.report["independent_check"]["complete"])

    def test_exactly_one_bounded_plan28_recommendation(self) -> None:
        self.assertTrue(self.report["exactly_one_plan28_recommendation"])
        decision = self.report["analysis"]["decision"]
        self.assertTrue(decision["exactly_one_recommendation"])
        self.assertIn(decision["decision"], tuple("PABCDEFGHI"))
        self.assertEqual(
            decision["decision"], self.report["independent_check"]["decision"],
        )

    def test_neighbor_and_apoly_inventory_unchanged(self) -> None:
        comparison = self.report["environment"]["comparison"]
        self.assertTrue(comparison["setup_binding_unchanged"])
        self.assertTrue(comparison["apoly_environment_unchanged"])
        self.assertEqual(comparison["plan27_access_mode"], "read_only")

    def test_streaming_spools_were_finalized_and_removed(self) -> None:
        storage = self.report["storage"]
        self.assertTrue(storage["streaming"])
        self.assertTrue(storage["all_stage_artifacts_finalized"])
        self.assertFalse(storage["temporary_paths_exposed"])
        self.assertFalse(storage["temporary_paths_in_scientific_identities"])
        if os.environ.get("PLAN27_LIVE_REPORT_PATH"):
            self.assertEqual(storage["mode"], "caller_owned_sqlite_spools")
            self.assertTrue(storage["caller_owned"])
            self.assertTrue(storage["artifacts_retained"])
            self.assertFalse(storage["cleanup_complete"])
        else:
            self.assertEqual(
                storage["mode"], "coordinator_owned_sqlite_spools",
            )
            self.assertTrue(storage["coordinator_owned"])
            self.assertTrue(storage["cleanup_complete"])


if __name__ == "__main__":
    unittest.main()
