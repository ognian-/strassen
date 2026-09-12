"""Identity and bounded-storage tests for Plan 27's live row backend."""

from __future__ import annotations

from contextlib import closing
import json
import os
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import plan27_apoly_check as checker
from test_plan27_checker import _mini_campaign
from test_plan27_schedule import chain_domain
from u3_branch import stable_digest
from u3_plan27_compose import (
    _composition_residual, compile_joint_presentations,
)
from u3_plan27_analysis import (
    compile_plan27_analysis, load_plan27_analysis_spooled,
)
from u3_plan27_replay import (
    compile_plan27_replay, load_plan27_replay_spooled,
)
from u3_plan27_schedule import compile_two_hop_schedule
from u3_plan27_spool import (
    Plan27SpoolError, SQLiteRowView, SQLiteSpool, decode_row, encode_row,
    finalize_append_tables, register_append_tables, streamed_stable_digest,
)


class Plan27StreamingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.domain = chain_domain()
        cls.memory_schedule = compile_two_hop_schedule(*cls.domain[:2])
        cls.memory_presentations = compile_joint_presentations(
            *cls.domain[:2], cls.memory_schedule,
        )

    def test_streamed_digest_is_byte_identical_to_canonical_json(self):
        values = {
            "schema": "stream-test", "nested": {"z": 2, "a": True},
            "tail": None,
        }
        rows = ("b", "a", {"x": [1, 2]})
        expected = stable_digest({**values, "rows": rows})
        actual = streamed_stable_digest(
            values, sequences={"rows": lambda: iter(rows)},
        )
        self.assertEqual(actual, expected)

    def test_append_table_fails_closed_until_atomic_finalize(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "lifecycle.sqlite"
            with SQLiteSpool(path) as spool:
                spool.reset("rows")
                spool.set_meta("test", complete=False)
                spool.insert("rows", row_id="b", parent_id="p",
                             payload=encode_row("second"))
                spool.commit()
                spool.insert("rows", row_id="a", parent_id="p",
                             payload=encode_row("first"))
                with self.assertRaisesRegex(
                    Plan27SpoolError, "not finalized",
                ):
                    SQLiteRowView(path, "rows", decode_row)
                self.assertEqual(spool.finalize("rows"), 2)
                with self.assertRaisesRegex(
                    Plan27SpoolError, "not open for append",
                ):
                    spool.insert("rows", row_id="c", payload=encode_row(3))
                spool.set_meta("test", complete=True)
            view = SQLiteRowView(path, "rows", decode_row)
            self.assertEqual(tuple(view.ids()), ("a", "b"))
            self.assertEqual(tuple(view), ("first", "second"))
            prefix = SQLiteRowView(path, "rows", decode_row, limit=1)
            with self.assertRaises(KeyError):
                prefix.get_by_id("b")
            filtered = SQLiteRowView(
                path, "rows", decode_row,
                where_sql="parent_id=?", where_parameters=("absent",),
            )
            with self.assertRaises(KeyError):
                filtered.get_by_id("a")

    def test_duplicate_finalize_rolls_back_and_blocks_completion(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.sqlite"
            with SQLiteSpool(path) as spool:
                spool.reset("first_rows")
                spool.reset("second_rows")
                spool.set_meta("test", complete=False)
                spool.insert("first_rows", row_id="ok", payload=encode_row(1))
                spool.insert("second_rows", row_id="duplicate",
                             payload=encode_row(1))
                spool.commit()
                spool.insert("second_rows", row_id="duplicate",
                             payload=encode_row(2))
                with self.assertRaisesRegex(
                    Plan27SpoolError, "repeats a row identity",
                ):
                    spool.finalize_many(("first_rows", "second_rows"))
                with self.assertRaisesRegex(
                    Plan27SpoolError, "unfinalized table",
                ):
                    spool.set_meta("test", complete=True)
            with self.assertRaisesRegex(
                Plan27SpoolError, "not finalized",
            ):
                SQLiteRowView(path, "second_rows", decode_row)
            with self.assertRaisesRegex(
                Plan27SpoolError, "not finalized",
            ):
                SQLiteRowView(path, "first_rows", decode_row)

    def test_custom_multitable_finalize_is_atomic_and_index_deferred(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "custom.sqlite"
            with closing(sqlite3.connect(path)) as connection:
                connection.executescript(
                    "CREATE TABLE left_rows(ordinal INTEGER PRIMARY KEY,"
                    "row_id TEXT NOT NULL,parent_id TEXT,payload BLOB);"
                    "CREATE TABLE right_rows(ordinal INTEGER PRIMARY KEY,"
                    "row_id TEXT NOT NULL,parent_id TEXT,payload BLOB);"
                )
                register_append_tables(
                    connection, ("left_rows", "right_rows"),
                )
                connection.execute(
                    "INSERT INTO left_rows VALUES(0,'left','p',X'00')"
                )
                connection.execute(
                    "INSERT INTO right_rows VALUES(0,'dup','p',X'00')"
                )
                connection.commit()
                connection.execute(
                    "INSERT INTO right_rows VALUES(1,'dup','q',X'00')"
                )
                self.assertEqual(tuple(connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='index' "
                    "AND (tbl_name='left_rows' OR tbl_name='right_rows')"
                )), ())
                with self.assertRaisesRegex(
                    Plan27SpoolError, "repeats a finalized identity",
                ):
                    finalize_append_tables(connection, {
                        "left_rows": (
                            (("row_id",),), (("parent_id", "row_id"),),
                        ),
                        "right_rows": (
                            (("row_id",),), (("parent_id", "row_id"),),
                        ),
                    })
                states = tuple(connection.execute(
                    "SELECT table_name,lifecycle FROM plan27_spool_tables "
                    "ORDER BY table_name"
                ))
                indices = tuple(connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='index' "
                    "AND (tbl_name='left_rows' OR tbl_name='right_rows')"
                ))
            self.assertEqual(states, (
                ("left_rows", "APPENDING"),
                ("right_rows", "APPENDING"),
            ))
            self.assertEqual(indices, ())

    def test_reset_invalidates_complete_metadata_and_stale_views(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "reset.sqlite"
            with SQLiteSpool(path) as spool:
                spool.reset("rows")
                spool.insert("rows", row_id="a", payload=encode_row(1))
                spool.finalize("rows")
                spool.set_meta("test", complete=True)
            stale = SQLiteRowView(path, "rows", decode_row)
            with SQLiteSpool(path) as spool:
                spool.reset("rows")
                metadata = spool.connection.execute(
                    "SELECT value FROM plan27_meta "
                    "WHERE scope='test' AND key='complete'"
                ).fetchone()
                self.assertEqual(metadata, ("false",))
            with self.assertRaisesRegex(
                Plan27SpoolError, "not finalized|reset after view creation",
            ):
                tuple(stale)

    def test_spooled_schedule_is_lazy_repeatable_and_identity_exact(self):
        with TemporaryDirectory() as directory:
            first = compile_two_hop_schedule(
                *self.domain[:2],
                spool_path=Path(directory) / "schedule-a.sqlite",
            )
            second = compile_two_hop_schedule(
                *self.domain[:2],
                spool_path=Path(directory) / "schedule-b.sqlite",
            )
            self.assertIsInstance(first.candidates, SQLiteRowView)
            self.assertIsNone(first.candidates.limit)
            self.assertEqual(first.universe_id,
                             self.memory_schedule.universe_id)
            self.assertEqual(first.schedule_id,
                             self.memory_schedule.schedule_id)
            self.assertEqual(second.schedule_id, first.schedule_id)
            expected = tuple(row.candidate_id
                             for row in self.memory_schedule.candidates)
            self.assertEqual(tuple(first.candidates.ids()), expected)
            self.assertEqual(tuple(row.candidate_id
                                   for row in first.candidates), expected)
            self.assertEqual(tuple(row.candidate_id
                                   for row in first.candidates), expected)
            identifier = first.candidates.id_at(0)
            self.assertEqual(
                first.candidates.get_by_id(identifier).candidate_id,
                identifier,
            )
            self.assertEqual(
                first.to_data()["identity_protocol"],
                "plan27_two_hop_schedule_identity_v1",
            )
            self.assertTrue(first.to_data()["candidate_ids_elided"])

    def test_spooled_composition_preserves_every_row_and_atlas_id(self):
        with TemporaryDirectory() as directory:
            schedule = compile_two_hop_schedule(
                *self.domain[:2],
                spool_path=Path(directory) / "schedule.sqlite",
            )
            atlas = compile_joint_presentations(
                *self.domain[:2], schedule,
                spool_path=Path(directory) / "compose.sqlite",
            )
            self.assertTrue(atlas.presentations.is_spooled)
            self.assertTrue(atlas.residuals.is_spooled)
            self.assertIsNone(atlas.presentations.limit)
            self.assertEqual(atlas.universe_id,
                             self.memory_presentations.universe_id)
            self.assertEqual(atlas.atlas_id,
                             self.memory_presentations.atlas_id)
            self.assertEqual(atlas.kind_counts,
                             self.memory_presentations.kind_counts)
            self.assertEqual(
                atlas.source_ready_kind_counts,
                self.memory_presentations.source_ready_kind_counts,
            )
            self.assertEqual(
                tuple(atlas.presentations.ids()),
                tuple(row.presentation_id
                      for row in self.memory_presentations.presentations),
            )
            self.assertEqual(
                tuple(atlas.residuals.ids()),
                tuple(row.residual_id
                      for row in self.memory_presentations.residuals),
            )
            self.assertEqual(
                atlas.to_data()["identity_protocol"],
                "plan27_joint_presentation_atlas_identity_v1",
            )
            self.assertTrue(atlas.to_data()["row_ids_elided"])
            with patch.object(
                schedule.candidates, "get_by_id",
                side_effect=AssertionError("grouped path must stream"),
            ):
                self.assertEqual(
                    tuple(row.presentation_id
                          for row in atlas.presentations.iter_compose_order()),
                    tuple(row.presentation_id for row in sorted(
                        self.memory_presentations.presentations,
                        key=lambda row: (
                            row.candidate_id, row.presentation_id,
                        ),
                    )),
                )
            with closing(sqlite3.connect(
                Path(directory) / "compose.sqlite"
            )) as connection:
                self.assertEqual(connection.execute(
                    "SELECT COUNT(*) FROM composition_presentations "
                    "WHERE payload IS NOT NULL AND length(payload)>0"
                ).fetchone()[0], 0)
                self.assertNotIn("composition_residuals", {
                    row[0] for row in connection.execute(
                        "SELECT name FROM sqlite_master WHERE type='table'"
                    )
                })

    def test_compose_interrupt_checkpoint_and_explicit_resume_are_exact(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "resume.sqlite"
            original = SQLiteSpool.insert_regenerable
            calls = 0

            def interrupted(spool, *args, **kwargs):
                nonlocal calls
                calls += 1
                if calls == 11:
                    raise RuntimeError("hostile mid-candidate interrupt")
                return original(spool, *args, **kwargs)

            with patch(
                "u3_plan27_compose.COMPOSITION_CHECKPOINT_CANDIDATES", 1,
            ), patch.object(
                SQLiteSpool, "insert_regenerable", new=interrupted,
            ):
                with self.assertRaisesRegex(RuntimeError, "mid-candidate"):
                    compile_joint_presentations(
                        *self.domain[:2], self.memory_schedule,
                        spool_path=path,
                    )
            with closing(sqlite3.connect(path)) as connection:
                metadata = {
                    key: json.loads(value) for key, value in
                    connection.execute(
                        "SELECT key,value FROM plan27_meta "
                        "WHERE scope='composition'"
                    )
                }
                self.assertEqual(metadata["checkpoint_candidate_offset"], 1)
                self.assertEqual(connection.execute(
                    "SELECT COUNT(*) FROM composition_presentations"
                ).fetchone()[0], 8)
                self.assertEqual(connection.execute(
                    "PRAGMA integrity_check"
                ).fetchone(), ("ok",))

            with patch(
                "u3_plan27_compose.COMPOSITION_CHECKPOINT_CANDIDATES", 1,
            ):
                resumed = compile_joint_presentations(
                    *self.domain[:2], self.memory_schedule,
                    spool_path=path, resume=True,
                )
            self.assertEqual(resumed.atlas_id,
                             self.memory_presentations.atlas_id)
            self.assertEqual(tuple(resumed.presentations.ids()), tuple(
                row.presentation_id
                for row in self.memory_presentations.presentations
            ))
            self.assertEqual(tuple(resumed.residuals.ids()), tuple(
                row.residual_id for row in self.memory_presentations.residuals
            ))
            reused = compile_joint_presentations(
                *self.domain[:2], self.memory_schedule,
                spool_path=path, resume=True,
            )
            self.assertEqual(reused.atlas_id, resumed.atlas_id)

    def test_compose_resume_rejects_forged_candidate_checkpoint(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "forged.sqlite"
            original = SQLiteSpool.insert_regenerable
            calls = 0

            def interrupted(spool, *args, **kwargs):
                nonlocal calls
                calls += 1
                if calls == 11:
                    raise RuntimeError("stop")
                return original(spool, *args, **kwargs)

            with patch(
                "u3_plan27_compose.COMPOSITION_CHECKPOINT_CANDIDATES", 1,
            ), patch.object(
                SQLiteSpool, "insert_regenerable", new=interrupted,
            ):
                with self.assertRaises(RuntimeError):
                    compile_joint_presentations(
                        *self.domain[:2], self.memory_schedule,
                        spool_path=path,
                    )
            with closing(sqlite3.connect(path)) as connection:
                connection.execute(
                    "UPDATE plan27_meta SET value='2' "
                    "WHERE scope='composition' "
                    "AND key='checkpoint_candidate_offset'"
                )
                connection.commit()
            with self.assertRaisesRegex(Exception, "checkpoint"):
                compile_joint_presentations(
                    *self.domain[:2], self.memory_schedule,
                    spool_path=path, resume=True,
                )

    def test_compose_sigkill_reopens_at_durable_checkpoint(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "killed.sqlite"
            program = r'''
import os, signal, sys
from unittest.mock import patch
from test_plan27_schedule import chain_domain
from u3_plan27_compose import compile_joint_presentations
from u3_plan27_schedule import compile_two_hop_schedule
from u3_plan27_spool import SQLiteSpool
domain = chain_domain()
schedule = compile_two_hop_schedule(*domain[:2])
original = SQLiteSpool.insert_regenerable
calls = 0
def killed(spool, *args, **kwargs):
    global calls
    calls += 1
    if calls == 11:
        os.kill(os.getpid(), signal.SIGKILL)
    return original(spool, *args, **kwargs)
with patch("u3_plan27_compose.COMPOSITION_CHECKPOINT_CANDIDATES", 1), \
     patch.object(SQLiteSpool, "insert_regenerable", new=killed):
    compile_joint_presentations(*domain[:2], schedule, spool_path=sys.argv[1])
'''
            result = subprocess.run(
                [sys.executable, "-c", program, str(path)],
                cwd=Path(__file__).parent, check=False,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            self.assertEqual(result.returncode, -signal.SIGKILL)
            with closing(sqlite3.connect(path)) as connection:
                self.assertEqual(connection.execute(
                    "PRAGMA integrity_check"
                ).fetchone(), ("ok",))
            with patch(
                "u3_plan27_compose.COMPOSITION_CHECKPOINT_CANDIDATES", 1,
            ):
                resumed = compile_joint_presentations(
                    *self.domain[:2], self.memory_schedule,
                    spool_path=path, resume=True,
                )
            self.assertEqual(resumed.atlas_id,
                             self.memory_presentations.atlas_id)

    def test_explicit_v1_recovery_validates_then_compacts_prefix(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "legacy.sqlite"
            populated = {
                row.candidate_id for row in
                self.memory_presentations.presentations
            }
            candidate_ids = tuple(
                row.candidate_id for row in self.memory_schedule.candidates
                if row.candidate_id in populated
            )[:2]
            self.assertEqual(len(candidate_ids), 2)
            rows = tuple(
                row for row in self.memory_presentations.presentations
                if row.candidate_id in candidate_ids
            )
            # Old composition inserted groups in schedule order, with each
            # group's scientific rows internally sorted by presentation ID.
            order = {identifier: ordinal
                     for ordinal, identifier in enumerate(candidate_ids)}
            rows = tuple(sorted(
                rows, key=lambda row: (
                    order[row.candidate_id], row.presentation_id,
                ),
            ))
            with SQLiteSpool(path, durable=True) as spool:
                spool.reset("composition_presentations")
                spool.reset("composition_residuals")
                spool.set_meta(
                    "composition", complete=False,
                    schema="plan27_spooled_composition_v1",
                    schedule_id=self.memory_schedule.schedule_id,
                )
                for row in rows:
                    spool.insert(
                        "composition_presentations",
                        row_id=row.presentation_id,
                        parent_id=row.candidate_id,
                        category=row.authority, flag=row.source_ready,
                        payload=encode_row(row),
                    )
                    residual = _composition_residual(row)
                    if residual is not None:
                        spool.insert(
                            "composition_residuals",
                            row_id=residual.residual_id,
                            parent_id=row.presentation_id,
                            category=row.authority,
                            payload=encode_row(residual),
                        )
                spool.commit()
            recovered = compile_joint_presentations(
                *self.domain[:2], self.memory_schedule, spool_path=path,
                resume=True, recover_uncheckpointed=True,
            )
            self.assertEqual(recovered.atlas_id,
                             self.memory_presentations.atlas_id)
            with closing(sqlite3.connect(path)) as connection:
                tables = {row[0] for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                )}
                metadata = {key: json.loads(value) for key, value in
                            connection.execute(
                                "SELECT key,value FROM plan27_meta "
                                "WHERE scope='composition'"
                            )}
                self.assertNotIn("composition_residuals", tables)
                self.assertEqual(connection.execute(
                    "SELECT COUNT(*) FROM composition_presentations "
                    "WHERE payload IS NOT NULL AND length(payload)>0"
                ).fetchone()[0], 0)
            self.assertTrue(metadata["recovered_v1"])
            self.assertTrue(metadata["recovery_vacuum_complete"])
            self.assertFalse(metadata["recovery_vacuum_pending"])
            expected_validated = next(
                ordinal for ordinal, row in enumerate(
                    self.memory_schedule.candidates
                ) if row.candidate_id == candidate_ids[-1]
            )
            self.assertEqual(
                metadata["recovered_v1_validated_candidate_count"],
                expected_validated,
            )
            self.assertEqual(
                metadata["discarded_uncheckpointed_candidate_id"],
                candidate_ids[-1],
            )

    def test_finalized_prepublication_state_resumes_without_reenumeration(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "finalized-gap.sqlite"
            first = compile_joint_presentations(
                *self.domain[:2], self.memory_schedule, spool_path=path,
            )
            with closing(sqlite3.connect(path)) as connection:
                connection.execute(
                    "UPDATE plan27_meta SET value='false' "
                    "WHERE scope='composition' AND key='complete'"
                )
                connection.execute(
                    "DELETE FROM plan27_meta WHERE scope='composition' "
                    "AND key IN ('atlas_id','universe_id')"
                )
                connection.commit()
            resumed = compile_joint_presentations(
                *self.domain[:2], self.memory_schedule,
                spool_path=path, resume=True,
            )
            self.assertEqual(resumed.atlas_id, first.atlas_id)
            self.assertEqual(resumed.universe_id, first.universe_id)

    def test_completed_finalized_state_is_a_read_only_resume_target(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "finalized-complete.sqlite"
            first = compile_joint_presentations(
                *self.domain[:2], self.memory_schedule, spool_path=path,
            )
            with closing(sqlite3.connect(path)) as connection:
                before = connection.execute(
                    "SELECT table_name,lifecycle,generation,row_count "
                    "FROM plan27_spool_tables ORDER BY table_name"
                ).fetchall()
            resumed = compile_joint_presentations(
                *self.domain[:2], self.memory_schedule,
                spool_path=path, resume=True,
            )
            with closing(sqlite3.connect(path)) as connection:
                after = connection.execute(
                    "SELECT table_name,lifecycle,generation,row_count "
                    "FROM plan27_spool_tables ORDER BY table_name"
                ).fetchall()
            self.assertEqual(resumed.atlas_id, first.atlas_id)
            self.assertEqual(resumed.universe_id, first.universe_id)
            self.assertEqual(after, before)

    def test_resume_rejects_mixed_lifecycle(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "mixed.sqlite"
            compile_joint_presentations(
                *self.domain[:2], self.memory_schedule, spool_path=path,
            )
            with closing(sqlite3.connect(path)) as connection:
                connection.execute(
                    "UPDATE plan27_meta SET value='false' "
                    "WHERE scope='composition' AND key='complete'"
                )
                connection.execute(
                    "UPDATE plan27_spool_tables SET lifecycle='APPENDING',"
                    "row_count=NULL WHERE "
                    "table_name='composition_residual_index'"
                )
                connection.commit()
            with self.assertRaisesRegex(Exception, "matching"):
                compile_joint_presentations(
                    *self.domain[:2], self.memory_schedule,
                    spool_path=path, resume=True,
                )

    def test_compact_views_reject_forged_flags_and_residual_coordinates(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "mutated.sqlite"
            atlas = compile_joint_presentations(
                *self.domain[:2], self.memory_schedule, spool_path=path,
            )
            presentation_id = atlas.presentations.id_at(0)
            residual_id = atlas.residuals.id_at(0)
            original_parent = next(
                row.presentation_id for row in
                self.memory_presentations.residuals
                if row.residual_id == residual_id
            )
            forged_parent = next(
                row.presentation_id for row in
                self.memory_presentations.presentations
                if row.presentation_id != original_parent
            )
            with closing(sqlite3.connect(path)) as connection:
                connection.execute(
                    "UPDATE composition_presentations SET category='forged' "
                    "WHERE row_id=?", (presentation_id,),
                )
                connection.execute(
                    "UPDATE composition_residual_index SET parent_id=? "
                    "WHERE row_id=?", (forged_parent, residual_id),
                )
                connection.commit()
            with self.assertRaisesRegex(Exception, "authority"):
                atlas.presentations.get_by_id(presentation_id)
            # Restore the category so the residual mutation reaches its own
            # regeneration check (the chosen forged parent may differ from
            # the residual's original presentation).
            expected = self.memory_presentations.presentations[
                tuple(row.presentation_id for row in
                      self.memory_presentations.presentations).index(
                          presentation_id
                      )
            ]
            with closing(sqlite3.connect(path)) as connection:
                connection.execute(
                    "UPDATE composition_presentations SET category=? "
                    "WHERE row_id=?", (expected.authority, presentation_id),
                )
                connection.commit()
            with self.assertRaisesRegex(Exception, "residual projection"):
                atlas.residuals.get_by_id(residual_id)
            with self.assertRaisesRegex(
                Exception, "physical residual projection",
            ):
                tuple(atlas.residuals.iter_compose_order())

    def test_spooled_cursors_and_parent_indices_are_complete(self):
        with TemporaryDirectory() as directory:
            first_schedule = compile_two_hop_schedule(
                *self.domain[:2], max_rows=1,
                spool_path=Path(directory) / "schedule-first.sqlite",
            )
            resumed_schedule = compile_two_hop_schedule(
                *self.domain[:2], cursor=first_schedule.cursor,
                max_rows=100_000,
                spool_path=Path(directory) / "schedule-resumed.sqlite",
            )
            self.assertFalse(first_schedule.complete)
            self.assertEqual(first_schedule.candidates.limit, 1)
            self.assertTrue(resumed_schedule.complete)
            self.assertIsNone(resumed_schedule.candidates.limit)
            self.assertEqual(resumed_schedule.schedule_id,
                             self.memory_schedule.schedule_id)

            first = compile_joint_presentations(
                *self.domain[:2], resumed_schedule, max_rows=1,
                spool_path=Path(directory) / "compose-first.sqlite",
            )
            resumed_path = Path(directory) / "compose-resumed.sqlite"
            resumed = compile_joint_presentations(
                *self.domain[:2], resumed_schedule, cursor=first.cursor,
                max_rows=100_000, spool_path=resumed_path,
            )
            self.assertFalse(first.complete)
            self.assertEqual(first.presentations.limit, 1)
            self.assertTrue(resumed.complete)
            self.assertIsNone(resumed.presentations.limit)
            self.assertEqual(resumed.atlas_id,
                             self.memory_presentations.atlas_id)
            with closing(sqlite3.connect(resumed_path)) as connection:
                presentation_parents = connection.execute(
                    "SELECT COUNT(*) FROM composition_presentations "
                    "WHERE parent_id IS NOT NULL"
                ).fetchone()[0]
                residual_parents = connection.execute(
                    "SELECT COUNT(*) FROM composition_residual_index "
                    "WHERE parent_id IS NOT NULL"
                ).fetchone()[0]
                metadata = dict(connection.execute(
                    "SELECT key,value FROM plan27_meta "
                    "WHERE scope='composition'"
                ))
            self.assertEqual(presentation_parents, len(resumed.presentations))
            self.assertEqual(residual_parents, len(resumed.residuals))
            self.assertTrue(json.loads(metadata["complete"]))
            self.assertEqual(json.loads(metadata["atlas_id"]), resumed.atlas_id)

    def test_five_stage_mini_campaign_is_identity_exact_and_checkable(self):
        handoff, interfaces, memory_schedule, memory_presentations, \
            memory_replay, memory_analysis = _mini_campaign()
        with TemporaryDirectory() as directory:
            root = Path(directory)
            schedule = compile_two_hop_schedule(
                handoff, interfaces, spool_path=root / "schedule.sqlite",
            )
            presentations = compile_joint_presentations(
                handoff, interfaces, schedule,
                spool_path=root / "presentations.sqlite",
            )
            replay = compile_plan27_replay(
                handoff, presentations,
                spool_path=str(root / "replay.sqlite"),
            )
            analysis = compile_plan27_analysis(
                handoff, interfaces, presentations, replay,
                spool_path=str(root / "analysis.sqlite"),
            )
            loaded_replay = load_plan27_replay_spooled(
                handoff, presentations,
                spool_path=str(root / "replay.sqlite"),
            )
            loaded_analysis = load_plan27_analysis_spooled(
                handoff, interfaces, presentations, loaded_replay,
                spool_path=str(root / "analysis.sqlite"),
            )
            self.assertEqual(schedule.schedule_id, memory_schedule.schedule_id)
            self.assertEqual(presentations.atlas_id,
                             memory_presentations.atlas_id)
            self.assertEqual(replay.atlas_id, memory_replay.atlas_id)
            self.assertEqual(analysis.analysis_id, memory_analysis.analysis_id)
            self.assertEqual(analysis.decision.decision_id,
                             memory_analysis.decision.decision_id)
            self.assertEqual(loaded_replay.atlas_id, replay.atlas_id)
            self.assertEqual(loaded_replay.to_data(), replay.to_data())
            self.assertEqual(loaded_analysis.analysis_id, analysis.analysis_id)
            self.assertEqual(
                loaded_analysis.decision.decision_id,
                analysis.decision.decision_id,
            )
            self.assertEqual(loaded_analysis.to_data(), analysis.to_data())
            with closing(sqlite3.connect(
                root / "analysis.sqlite"
            )) as connection:
                connection.execute("DELETE FROM metadata WHERE key='state'")
                connection.commit()
            legacy_loaded_analysis = load_plan27_analysis_spooled(
                handoff, interfaces, presentations, loaded_replay,
                spool_path=str(root / "analysis.sqlite"),
            )
            self.assertEqual(
                legacy_loaded_analysis.to_data(), analysis.to_data(),
            )
            with closing(sqlite3.connect(root / "checker.sqlite")) as connection, \
                    patch.multiple(
                        checker,
                        EXPECTED_EXACT_DEMAND_COUNT=1,
                        EXPECTED_FIRST_STAGE_SEAM_PAIR_COUNT=(
                            schedule.seam_pair_count
                        ),
                        EXPECTED_FIRST_STAGE_VARIANT_COUNT=len(
                            schedule.root_presentations
                        ),
                        RAW_TWO_SERVICE_LOGICAL_ROWS=schedule.raw_square_count,
                    ):
                summaries = checker._service_summaries(interfaces.services)
                checker._check_schedule(
                    handoff, interfaces, schedule, summaries,
                )
                checker._check_presentations(
                    handoff, schedule, presentations,
                    connection=connection,
                )
                with patch.object(
                    type(presentations.presentations), "get_by_id",
                    side_effect=AssertionError(
                        "checker hot path used per-presentation lookup"
                    ),
                ), patch.object(
                    type(replay.prefix_replays), "iter_parent",
                    side_effect=AssertionError(
                        "checker hot path opened one replay fibre"
                    ),
                ):
                    checker._check_replay(
                        handoff, presentations, replay, connection=connection,
                    )
                    report = checker._check_analysis(
                        interfaces, schedule, presentations, replay, analysis,
                        connection=connection,
                    )
            self.assertEqual(report["decision"], "I")
            self.assertEqual(report["residual_count"], 64)
            self.assertEqual(report["frontier_count"], 32)
            for filename in (
                "schedule.sqlite", "presentations.sqlite", "replay.sqlite",
                "analysis.sqlite", "checker.sqlite",
            ):
                with closing(sqlite3.connect(root / filename)) as connection:
                    has_lifecycle = connection.execute(
                        "SELECT 1 FROM sqlite_master WHERE type='table' "
                        "AND name='plan27_spool_tables'"
                    ).fetchone() is not None
                    unfinished = (connection.execute(
                        "SELECT table_name FROM plan27_spool_tables "
                        "WHERE lifecycle != 'FINALIZED' OR row_count IS NULL"
                    ).fetchall() if has_lifecycle else [])
                self.assertEqual(unfinished, [])
            with closing(sqlite3.connect(root / "replay.sqlite")) as connection:
                connection.execute(
                    "UPDATE plan27_spool_tables SET lifecycle='APPENDING' "
                    "WHERE table_name='prefix_replays'"
                )
                connection.commit()
            with self.assertRaisesRegex(Plan27SpoolError, "not finalized"):
                len(replay.prefix_replays)
            with self.assertRaisesRegex(Plan27SpoolError, "not finalized"):
                next(iter(replay.prefix_replays))
            with closing(sqlite3.connect(root / "analysis.sqlite")) as connection:
                connection.execute(
                    "UPDATE plan27_spool_tables SET lifecycle='APPENDING' "
                    "WHERE table_name='residuals'"
                )
                connection.commit()
            with self.assertRaisesRegex(Plan27SpoolError, "not finalized"):
                len(analysis.residuals)
            with self.assertRaisesRegex(Plan27SpoolError, "not finalized"):
                next(iter(analysis.residuals))


if __name__ == "__main__":
    unittest.main()
