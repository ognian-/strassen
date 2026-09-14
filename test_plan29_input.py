#!/usr/bin/env python3
"""Focused mutation and noninterference tests for Plan 29's input gate."""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from plan29_input import (
    CLEAN_SHELL_FRONTIER_ID, CLEAN_SHELL_UNRESOLVED_WITNESS_ID,
    EXTERIOR_FRONTIER_ID, EXTERIOR_UNRESOLVED_WITNESS_ID,
    PLAN28_ARTIFACT_SHA256, PLAN28_EXPECTED_COUNTS, Plan29InputError,
    hydrate_bridge_node, hydrate_bridge_presentation,
    hydrate_closest_frontier, hydrate_term_witness,
    inspect_plan27_metadata, is_plan27_campaign_argv, load_plan28_input,
    observe_plan27_campaign_processes,
)


class Plan29InputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.binding = load_plan28_input()
        cls.exterior_row = next(
            row for row in cls.binding.document["bridges"]["closest_frontiers"]
            if row["frontier_id"] == EXTERIOR_FRONTIER_ID
        )

    def test_frozen_artifact_counts_and_named_frontiers(self) -> None:
        row = self.binding
        self.assertEqual(row.artifact_sha256, PLAN28_ARTIFACT_SHA256)
        self.assertEqual(row.counts, PLAN28_EXPECTED_COUNTS)
        self.assertEqual(row.exterior_frontier.frontier_id,
                         EXTERIOR_FRONTIER_ID)
        self.assertEqual(row.clean_shell_frontier.frontier_id,
                         CLEAN_SHELL_FRONTIER_ID)
        self.assertEqual(len(row.clean_shell_selector_frontiers), 5)
        self.assertEqual(len(row.grammar_hole_witnesses), 12)
        self.assertEqual(
            row.exterior_frontier.unresolved_witness.term_sha256,
            EXTERIOR_UNRESOLVED_WITNESS_ID,
        )
        self.assertEqual(
            row.clean_shell_frontier.unresolved_witness.term_sha256,
            CLEAN_SHELL_UNRESOLVED_WITNESS_ID,
        )
        self.assertEqual(
            row.to_data()["plan27_database_access"],
            "immutable_metadata_only",
        )
        self.assertFalse(row.to_data()["plan27_population_tables_read"])

    def test_hydration_round_trips_exact_inner_records(self) -> None:
        frontier = hydrate_closest_frontier(self.exterior_row)
        presentation = hydrate_bridge_presentation(
            self.exterior_row["presentation"],
        )
        node = hydrate_bridge_node(
            self.exterior_row["presentation"]["execution_nodes"][0],
        )
        term = hydrate_term_witness(
            self.exterior_row["unresolved_witness"],
        )
        self.assertEqual(frontier.frontier_id, EXTERIOR_FRONTIER_ID)
        self.assertEqual(presentation.bridge_id, frontier.presentation.bridge_id)
        self.assertEqual(node.node_id, presentation.execution_nodes[0].node_id)
        self.assertEqual(term.term_sha256, EXTERIOR_UNRESOLVED_WITNESS_ID)

    def test_term_mutation_is_rejected_without_changing_outer_digest(self) -> None:
        row = deepcopy(self.exterior_row["unresolved_witness"])
        first = row["entries"][0]
        row["entries"] = ((first[0], -first[1]), *row["entries"][1:])
        with self.assertRaisesRegex(Plan29InputError, "term hydration"):
            hydrate_term_witness(row)

    def test_node_counter_mutation_is_rejected(self) -> None:
        row = deepcopy(
            self.exterior_row["presentation"]["execution_nodes"][0],
        )
        first = row["produced_counter"][0]
        row["produced_counter"] = (
            (first[0], first[1] + 1), *row["produced_counter"][1:],
        )
        with self.assertRaisesRegex(Plan29InputError, "counter disagrees"):
            hydrate_bridge_node(row)

    def test_presentation_derived_flag_mutation_is_rejected(self) -> None:
        row = deepcopy(self.exterior_row["presentation"])
        row["applicable"] = True
        with self.assertRaisesRegex(Plan29InputError, "flags"):
            hydrate_bridge_presentation(row)

    def test_artifact_hash_is_checked_before_json_is_consumed(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "plan28.json"
            path.write_text("{}", encoding="utf-8")
            with patch("plan29_input.PLAN28_ARTIFACT_BYTES", path.stat().st_size):
                with self.assertRaisesRegex(Plan29InputError, "SHA-256"):
                    load_plan28_input(path)

    def test_process_matcher_recognizes_execution_not_text_mentions(self) -> None:
        self.assertTrue(is_plan27_campaign_argv((
            "/usr/bin/python3", "-B", "/repo/u3_plan27.py", "--resume",
        )))
        self.assertTrue(is_plan27_campaign_argv((
            "python", "-m", "plan27_apoly_check", "artifact.sqlite3",
        )))
        self.assertTrue(is_plan27_campaign_argv((
            "pytest", "-q", "test_plan27_replay.py",
        )))
        self.assertFalse(is_plan27_campaign_argv((
            "rg", "u3_plan27.py", "plan-29.md",
        )))
        self.assertFalse(is_plan27_campaign_argv((
            "python", "-c", "print('u3_plan27.py')",
        )))
        self.assertFalse(is_plan27_campaign_argv((
            "bash", "-lc", "python u3_plan27.py --resume",
        )))

    def test_proc_observation_avoids_self_and_substring_matches(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            rows = {
                101: ("python", "-B", "/repo/u3_plan27.py"),
                102: ("rg", "u3_plan27.py", "plan29_input.py"),
                103: ("python", "-c", "print('u3_plan27.py')"),
                104: ("python", "-m", "plan27_apoly_check"),
            }
            for pid, argv in rows.items():
                process = root / str(pid)
                process.mkdir()
                (process / "cmdline").write_bytes(
                    b"\0".join(value.encode() for value in argv) + b"\0"
                )
            observed_at, hits = observe_plan27_campaign_processes(
                proc_root=root, excluded_pids=(104,),
                observed_at="2026-09-14T12:00:00+03:00",
            )
        self.assertEqual(observed_at, "2026-09-14T12:00:00+03:00")
        self.assertEqual(tuple(pid for pid, _argv in hits), (101,))

    def test_metadata_reader_uses_immutable_query_only_surface(self) -> None:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "metadata.sqlite3"
            connection = sqlite3.connect(path)
            connection.executescript("""
                CREATE TABLE plan27_spool_tables(
                    table_name TEXT, lifecycle TEXT,
                    generation INTEGER, row_count INTEGER
                );
                INSERT INTO plan27_spool_tables VALUES
                    ('population_payload', 'FINALIZED', 1, 123);
                CREATE TABLE plan27_meta(scope TEXT, key TEXT, value TEXT);
                CREATE TABLE population_payload(secret TEXT);
            """)
            rows = {
                "schema": "test_metadata_v1", "complete": True,
                "atlas_id": "a" * 64,
            }
            for key, value in rows.items():
                connection.execute(
                    "INSERT INTO plan27_meta VALUES (?,?,?)",
                    ("test", key, json.dumps(value)),
                )
            connection.commit()
            connection.close()
            before = path.stat()
            with patch(
                "u3_plan28_handoff.sqlite3.connect", wraps=sqlite3.connect,
            ) as connect:
                result = inspect_plan27_metadata("analysis", path)
            after = path.stat()
        self.assertEqual(result.schema, "test_metadata_v1")
        self.assertEqual(dict(result.scientific_ids)["atlas_id"], "a" * 64)
        self.assertEqual(
            (before.st_size, before.st_mtime_ns),
            (after.st_size, after.st_mtime_ns),
        )
        uri = connect.call_args.args[0]
        self.assertIn("mode=ro&immutable=1", uri)
        self.assertTrue(connect.call_args.kwargs["uri"])

    def test_unknown_database_name_fails_before_open(self) -> None:
        with patch("u3_plan28_handoff.inspect_frozen_database") as inspect:
            with self.assertRaisesRegex(Plan29InputError, "unknown"):
                inspect_plan27_metadata("population", "/tmp/not-opened.sqlite3")
        inspect.assert_not_called()


if __name__ == "__main__":
    unittest.main()
