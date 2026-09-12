#!/usr/bin/env python3
"""Focused checks for Plan 28's metadata-only paused handoff."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import pickle
import sqlite3
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from plan28_fixture_data import (
    PLAN27_CAMPAIGN_ROOT, PLAN27_COMMIT, PLAN27_SCIENTIFIC_IDS,
)
from plan28_handoff_records import Plan28HandoffRecordError
from u3_plan28_handoff import (
    Plan28HandoffError,
    compile_paused_handoff,
    inspect_frozen_database,
)


def _id(value: object) -> str:
    return sha256(repr(value).encode()).hexdigest()


def _catalog(
    connection: sqlite3.Connection,
    rows: tuple[tuple[str, str, int, int | None], ...],
) -> None:
    connection.execute(
        "CREATE TABLE plan27_spool_tables("
        "table_name TEXT PRIMARY KEY,lifecycle TEXT NOT NULL,"
        "generation INTEGER NOT NULL,row_count INTEGER)"
    )
    connection.executemany(
        "INSERT INTO plan27_spool_tables VALUES(?,?,?,?)", rows,
    )


def _json_meta(
    connection: sqlite3.Connection, scope: str,
    values: dict[str, object],
) -> None:
    connection.execute(
        "CREATE TABLE plan27_meta(scope TEXT,key TEXT,value TEXT,"
        "PRIMARY KEY(scope,key))"
    )
    connection.executemany(
        "INSERT INTO plan27_meta VALUES(?,?,?)",
        ((scope, key, json.dumps(value)) for key, value in values.items()),
    )


def _pickle_meta(
    connection: sqlite3.Connection, values: dict[str, object],
) -> None:
    connection.execute(
        "CREATE TABLE metadata(key TEXT PRIMARY KEY,value BLOB NOT NULL)"
    )
    connection.executemany(
        "INSERT INTO metadata VALUES(?,?)",
        ((key, sqlite3.Binary(pickle.dumps(value, protocol=5)))
         for key, value in values.items()),
    )


def _create_databases(root: Path, recovery: Path) -> None:
    schedule_id, universe_id = _id("schedule"), _id("universe")
    presentation_id, analysis_id, replay_id = (
        _id("presentations"), _id("analysis"), _id("replay")
    )
    for path in (root / "schedule.sqlite3", recovery):
        connection = sqlite3.connect(path)
        connection.execute(
            "CREATE TABLE schedule_candidates(ordinal INTEGER PRIMARY KEY,"
            "row_id TEXT,parent_id TEXT,payload BLOB)"
        )
        _catalog(connection, (("schedule_candidates", "FINALIZED", 1, 3),))
        _json_meta(connection, "schedule", {
            "schema": "plan27_spooled_schedule_v1", "complete": True,
            "scientific_complete": True, "row_count": 3,
            "schedule_id": schedule_id, "universe_id": universe_id,
        })
        connection.commit()
        connection.close()
    connection = sqlite3.connect(root / "presentations.sqlite3")
    connection.execute(
        "CREATE TABLE composition_presentations(ordinal INTEGER PRIMARY KEY,"
        "row_id TEXT,parent_id TEXT)"
    )
    connection.execute(
        "CREATE TABLE composition_residual_index(ordinal INTEGER PRIMARY KEY,"
        "row_id TEXT,parent_id TEXT)"
    )
    _catalog(connection, (
        ("composition_presentations", "FINALIZED", 1, 7),
        ("composition_residual_index", "FINALIZED", 1, 7),
    ))
    _json_meta(connection, "composition", {
        "schema": "plan27_spooled_composition_v2", "complete": True,
        "scientific_complete": True, "row_count": 7,
        "atlas_id": presentation_id, "universe_id": _id("presentation-u"),
        "schedule_id": schedule_id, "schedule_universe_id": universe_id,
    })
    connection.commit()
    connection.close()
    connection = sqlite3.connect(root / "replay.sqlite3")
    connection.execute(
        "CREATE TABLE prefix_replays(ordinal INTEGER PRIMARY KEY,parent_id TEXT)"
    )
    connection.execute(
        "CREATE TABLE continuations(ordinal INTEGER PRIMARY KEY,parent_id TEXT)"
    )
    _catalog(connection, (
        ("prefix_replays", "FINALIZED", 1, 7),
        ("continuations", "FINALIZED", 1, 0),
    ))
    _pickle_meta(connection, {
        "schema": "plan27_replay_spool_v2", "complete": True,
        "atlas_id": replay_id, "presentation_atlas_id": presentation_id,
        "prefix_count": 7, "continuation_count": 0,
        "summary": {
            "source_ready_count": 0, "materialized_count": 0,
            "k4_commit_count": 0, "success_count": 0,
            "authority_counts": {
                "sequential": {"replay_rows": 4},
                "atomic_pair_plus_service": {"replay_rows": 2},
                "fully_atomic": {"replay_rows": 1},
            },
            "failure_counts": {"external_source_prerequisite_absent": 7},
        },
    })
    connection.commit()
    connection.close()
    connection = sqlite3.connect(root / "analysis.sqlite3")
    for table in ("residual_keys", "residuals", "ambiguities", "frontier",
                  "frontier_layers"):
        connection.execute(
            f"CREATE TABLE {table}(ordinal INTEGER PRIMARY KEY,payload BLOB)"
        )
    _catalog(connection, (
        ("ambiguities", "FINALIZED", 1, 0),
        ("frontier", "FINALIZED", 1, 11),
        ("frontier_layers", "FINALIZED", 1, 11),
        ("residual_keys", "FINALIZED", 1, 5),
        ("residuals", "FINALIZED", 1, 12),
    ))
    # Deliberately omit the legacy loader's `state` record.  Phase 0 must
    # still succeed solely from lifecycle rows and this small summary.
    _pickle_meta(connection, {
        "schema": "plan27_analysis_spool_v2", "complete": True,
        "analysis_id": analysis_id,
        "summary": {
            "layer_counts": {
                "source_demand": 9, "occurrence_materialization": 2,
                "k4_readiness": 0, "continuation_repair": 0,
                "ambiguity": 0,
            },
            "layer_hashes": {}, "frontier_sha256": _id("frontier"),
            "ambiguity_sha256": _id("ambiguity"),
        },
    })
    connection.commit()
    connection.close()
    connection = sqlite3.connect(root / "checker.sqlite3")
    connection.execute(
        "CREATE TABLE checker_rows(ordinal INTEGER PRIMARY KEY,payload BLOB)"
    )
    _catalog(connection, (("checker_rows", "APPENDING", 1, None),))
    _json_meta(connection, "checker", {
        "schema": "plan27_spooled_independent_check_v1", "complete": False,
    })
    connection.commit()
    connection.close()


def _compact_objects() -> tuple[object, object]:
    services = tuple(sorted(_id(("service", index)) for index in range(4)))
    originals = []
    lifts = []
    demands = []
    for demand_index in range(15):
        relation_id = _id(("relation", demand_index))
        demand_id = _id(("demand", demand_index))
        interface_id = _id(("interface", demand_index))
        witness_id = _id(("missing", demand_index))
        demands.append({
            "relation_id": relation_id, "demand_id": demand_id,
            "interface_id": interface_id,
            "required_terms": [{"term_sha256": witness_id}],
            "produced_terms": [{"term_sha256": _id(("out", demand_index))}],
            "required_counter": [[witness_id, 1]],
            "produced_counter": [[_id(("out", demand_index)), 1]],
        })
        memberships = ((), (services[0],), (services[1],),
                       (services[2],), (services[3],))
        scopes = ("identity", "static_service_class",
                  "static_service_class", "dynamic_service_class",
                  "default_service_class")
        for selector_index, (scope, members) in enumerate(zip(
            scopes, memberships, strict=True,
        )):
            residual_id = _id(("residual", demand_index, selector_index))
            lift_id = _id(("lift", demand_index, selector_index))
            originals.append({
                "relation_id": relation_id, "scope": scope,
                "first_failure": f"failure-{selector_index}",
                "service_count": 1,
                "service_selector": [scope, selector_index],
                "demand_id": demand_id,
                "missing_companion_ids": [witness_id],
                "cooutput_ids": [_id(("cooutput", demand_index))],
                "cost": [0 if scope == "identity" else 1, 1, 1, 0, 1],
                "residual_id": residual_id,
            })
            lifts.append({
                "relation_id": relation_id, "demand_id": demand_id,
                "residual_id": residual_id, "lift_id": lift_id,
                "service_ids": members,
            })
    handoff = SimpleNamespace(
        handoff_id=_id("handoff"), service_ids=services,
        first_stage_variant_count=6, original_selectors=tuple(originals),
    )
    interfaces = SimpleNamespace(
        atlas_id=_id("interfaces"), interfaces=tuple(demands),
        selector_lifts=tuple(lifts),
        postings=SimpleNamespace(service_ids=services),
    )
    return handoff, interfaces


class Plan28HandoffTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = TemporaryDirectory(prefix="plan28-handoff-test-")
        self.root = Path(self.temporary.name, "campaign")
        self.root.mkdir()
        self.recovery = Path(self.temporary.name, "recovery.sqlite3")
        _create_databases(self.root, self.recovery)
        self.handoff, self.interfaces = _compact_objects()

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def compile(self, observed_at: str = "2026-09-12T10:00:00+03:00"):
        return compile_paused_handoff(
            self.handoff, self.interfaces, campaign_root=self.root,
            recovery_schedule_path=self.recovery,
            partial_commit=PLAN27_COMMIT, validate_live=False,
            process_observation=(observed_at, ()),
        )

    def test_freezes_exact_15_75_with_universe_once_bitmaps(self) -> None:
        row = self.compile()
        self.assertEqual((len(row.demands), len(row.selectors)), (15, 75))
        self.assertEqual(len(row.service_ids), 4)
        self.assertEqual(dict(row.populations), {
            "D": 15, "A": 6, "Q": 7, "S": 0,
            "M": 0, "K": 0, "Z": 0, "L": 0,
        })
        self.assertEqual(row.partial_commit, PLAN27_COMMIT)
        self.assertFalse(row._payload()["partial_commit_is_plan27_acceptance"])
        data = row.to_data()
        self.assertEqual(data["selector_count"], 75)
        self.assertNotIn("service_ids", data["selectors"][0])
        self.assertEqual(
            data["selectors"][0]["membership_encoding"],
            "little_endian_bitset_over_service_universe",
        )

    def test_operational_process_observation_is_not_hashed(self) -> None:
        first = self.compile("2026-09-12T10:00:00+03:00")
        second = self.compile("2026-09-12T10:01:00+03:00")
        self.assertEqual(first.handoff_id, second.handoff_id)
        self.assertNotEqual(first.observed_at, second.observed_at)

    def test_metadata_reader_uses_immutable_read_only_uri(self) -> None:
        before = {
            path: (path.stat().st_size, path.stat().st_mtime_ns)
            for path in self.root.iterdir()
        }
        original = sqlite3.connect
        calls = []

        def checked_connect(database, *args, **kwargs):
            calls.append((str(database), dict(kwargs)))
            return original(database, *args, **kwargs)

        with patch("u3_plan28_handoff.sqlite3.connect", checked_connect):
            self.compile()
        inspected = [row for row in calls if row[1].get("uri") is True]
        self.assertEqual(len(inspected), 6)
        self.assertTrue(all("mode=ro&immutable=1" in path
                            for path, _options in inspected))
        after = {
            path: (path.stat().st_size, path.stat().st_mtime_ns)
            for path in self.root.iterdir()
        }
        self.assertEqual(before, after)

    def test_missing_analysis_state_never_invokes_legacy_loader(self) -> None:
        with patch(
            "u3_plan27_analysis.load_plan27_analysis_spooled",
            side_effect=AssertionError("legacy scan invoked"),
        ):
            row = self.compile()
        self.assertEqual(dict(row.analysis_counts)["frontier"], 11)
        self.assertEqual(
            row.strict_depth_three_status,
            "inherited_provisional_not_independently_checked",
        )

    def test_selector_overlap_is_rejected(self) -> None:
        handoff, interfaces = _compact_objects()
        lifts = list(interfaces.selector_lifts)
        first_nonidentity = next(index for index, row in enumerate(lifts)
                                 if row["service_ids"])
        second_nonidentity = next(
            index for index, row in enumerate(lifts)
            if index > first_nonidentity
            and row["demand_id"] == lifts[first_nonidentity]["demand_id"]
            and row["service_ids"]
        )
        lifts[second_nonidentity] = {
            **lifts[second_nonidentity],
            "service_ids": lifts[first_nonidentity]["service_ids"],
        }
        broken = SimpleNamespace(**{
            **interfaces.__dict__, "selector_lifts": tuple(lifts),
        })
        with self.assertRaisesRegex(
            (Plan28HandoffError, Plan28HandoffRecordError), "overlap|omit",
        ):
            compile_paused_handoff(
                handoff, broken, campaign_root=self.root,
                recovery_schedule_path=self.recovery,
                validate_live=False,
                process_observation=("2026-09-12T10:00:00+03:00", ()),
            )

    def test_recovery_identity_drift_is_rejected(self) -> None:
        connection = sqlite3.connect(self.recovery)
        connection.execute(
            "UPDATE plan27_meta SET value=? WHERE key='schedule_id'",
            (json.dumps(_id("changed")),),
        )
        connection.commit()
        connection.close()
        with self.assertRaisesRegex(Plan28HandoffError, "recovery copy"):
            self.compile()

    @unittest.skipUnless(
        (PLAN27_CAMPAIGN_ROOT / "analysis.sqlite3").is_file(),
        "retained Plan-27 databases are absent",
    )
    def test_live_metadata_identity_without_population_reads(self) -> None:
        row = inspect_frozen_database(
            "analysis", PLAN27_CAMPAIGN_ROOT / "analysis.sqlite3",
        )
        self.assertEqual(
            dict(row.scientific_ids)["analysis_id"],
            dict(PLAN27_SCIENTIFIC_IDS)["analysis"],
        )
        self.assertEqual(
            next(table.row_count for table in row.tables
                 if table.name == "frontier"),
            61_473_092,
        )


if __name__ == "__main__":
    unittest.main()
