#!/usr/bin/env python3
"""Focused tests for fail-closed Plan-28 JSON normalization."""

from __future__ import annotations

import copy
from fractions import Fraction
from types import SimpleNamespace
import unittest

from plan28_wire import (
    Plan28WireError, _restore_relative_presentations,
    normalize_plan28_wire,
)


def _term(identifier: str) -> dict[str, object]:
    return {"schema": "plan17_literal_term_witness_v1",
            "term_sha256": identifier}


def _minimal_document() -> dict[str, object]:
    identifier = "a" * 64
    parser_ids = [character * 64 for character in "012345"]
    polynomial = {
        "variable_count": 1,
        "terms": [[[1], [3, 2]]],
    }
    node = {
        "schema": "plan28_bridge_node_v2", "node_id": identifier,
        "produced_terms": [_term(identifier)],
        "physical_cooutput_counter": [[identifier, 1]],
        "source_parameters": [[0, 1]],
    }
    family = {
        "gauge_slice": {
            "normalized_factor_entries": [["slot", 0, 0, [1, 1]]],
        },
        "probe": polynomial,
    }
    decoder = {"blocks": [{
        "matrix": [[[1, 1]]],
        "visible_rows": [[[{"slot_id": "slot", "cell": 0}, [1, 1]]]],
    }]}
    return {
        "schema": "plan28_causal_port_bridge_campaign_v1",
        "handoff": {
            "schema": "plan28_plan27_paused_handoff_v1",
            "compact_source_ids": {},
            "populations": {
                "A": 2, "D": 1, "K": 6, "L": 8,
                "M": 5, "Q": 3, "S": 4, "Z": 7,
            },
            "authority_counts": {}, "replay_failure_counts": {},
            "analysis_counts": {},
            "databases": [{
                "schema": "plan28_frozen_database_v1",
                "database_schema": "db_v1", "scientific_ids": {},
                "observed_stat": {
                    "device": 1, "inode": 2, "byte_count": 3, "mtime_ns": 4,
                },
            }],
            "recovery_schedule": {
                "schema": "plan28_frozen_database_v1",
                "database_schema": "db_v1", "scientific_ids": {},
                "observed_stat": {
                    "device": 1, "inode": 2, "byte_count": 3, "mtime_ns": 4,
                },
            },
            "demands": [{"payload": {"a": 1}}],
            "selectors": [{
                "schema": "plan28_frozen_selector_v1",
                "original_payload": {"b": 2}, "membership_hex": "00",
            }],
            "operational_observation": {"active_plan27_processes": []},
        },
        "port_catalog": {
            "families": [family], "decoders": [decoder],
            "decoded_nodes": [node], "decoded_node_ids": [identifier],
            "bridge_node_ids": [identifier], "decoded_node_count": 1,
            "bridge_node_count": 1,
        },
        "parser_controls": {
            "schema": "plan28_parser_control_reconstruction_v1",
            "decoded_sector_terminal_count": 6,
            "decoded_terminal_node_ids": list(parser_ids),
            "decoded_decoder_count": 6,
            "decoded_decoder_ids": list(parser_ids),
            "composed_presentation_count": 6,
            "composed_presentation_ids": list(parser_ids),
        },
        "measurements": {
            "schema": "plan28_measurements_v2",
            "vector": [
                ["F", 34], ["U", 11], ["R", 3], ["C", 0],
                ["W", 1], ["B", 8], ["S", 7], ["M", 6],
                ["Z", 5], ["L", 4], ["X", 3],
            ],
            "minimum_width": 1,
        },
    }


class Plan28WireTests(unittest.TestCase):
    def test_restores_only_redundant_wire_fields(self) -> None:
        row = normalize_plan28_wire(_minimal_document())
        catalog = row["port_catalog"]
        family = catalog["families"][0]
        decoder = catalog["decoders"][0]
        node = catalog["decoded_nodes"][0]
        self.assertEqual(family["probe"]["terms"][0][1], Fraction(3, 2))
        self.assertEqual(
            family["gauge_slice"]["normalized_factor_entries"][0][3],
            Fraction(1),
        )
        self.assertEqual(decoder["blocks"][0]["matrix"][0][0], Fraction(1))
        self.assertEqual(node["physical_cooutput_terms"],
                         node["produced_terms"])
        self.assertEqual(catalog["bridge_nodes"], catalog["decoded_nodes"])
        self.assertEqual(node["source_parameters"], ((0, 1),))
        handoff = row["handoff"]
        self.assertEqual(handoff["databases"][0]["schema"], "db_v1")
        self.assertEqual(handoff["databases"][0]["observed_stat"],
                         (1, 2, 3, 4))
        self.assertEqual(handoff["demands"][0]["payload_json"], '{"a":1}')
        self.assertEqual(handoff["selectors"][0]["membership_bitmap"], b"\0")
        self.assertEqual(
            handoff["populations"],
            (("D", 1), ("A", 2), ("Q", 3), ("S", 4),
             ("M", 5), ("K", 6), ("Z", 7), ("L", 8)),
        )
        parser = row["parser_controls"]
        self.assertIsInstance(parser["decoded_terminal_node_ids"], list)
        self.assertIsInstance(parser["decoded_decoder_ids"], list)
        self.assertIsInstance(parser["composed_presentation_ids"], list)
        measurements = row["measurements"]
        self.assertEqual(
            tuple(measurements[name] for name in (
                "families", "unit_decoded", "localized", "deficient",
                "bridges", "source_ready", "materialized",
                "complete_routes", "ambiguities", "exhausted_selectors",
            )),
            (34, 11, 3, 0, 8, 7, 6, 5, 4, 3),
        )

    def test_measurement_vector_restoration_is_fail_closed(self) -> None:
        mutations = ("order", "duplicate", "width")
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                row = _minimal_document()
                vector = row["measurements"]["vector"]
                if mutation == "order":
                    vector[0], vector[1] = vector[1], vector[0]
                elif mutation == "duplicate":
                    vector[1][0] = "F"
                else:
                    vector[4][1] = 2
                with self.assertRaisesRegex(
                    Plan28WireError,
                    "coordinate order" if mutation != "width"
                    else "minimum width",
                ):
                    normalize_plan28_wire(row)

    def test_parser_list_restoration_is_narrow_and_fail_closed(self) -> None:
        row = _minimal_document()
        row["parser_controls"]["composed_presentation_ids"][-1] = "f" * 64
        with self.assertRaisesRegex(
            Plan28WireError, "composed IDs differ",
        ):
            normalize_plan28_wire(row)

        row = _minimal_document()
        row["parser_controls"]["decoded_decoder_ids"].append("f" * 64)
        with self.assertRaisesRegex(
            Plan28WireError, "canonical six-ID array",
        ):
            normalize_plan28_wire(row)

    def test_population_order_restoration_is_fail_closed(self) -> None:
        for mutation in ("missing", "additional"):
            with self.subTest(mutation=mutation):
                row = _minimal_document()
                populations = row["handoff"]["populations"]
                if mutation == "missing":
                    del populations["L"]
                else:
                    populations["X"] = 9
                with self.assertRaisesRegex(
                    Plan28WireError, "semantic coordinates",
                ):
                    normalize_plan28_wire(row)

    def test_rejects_noncanonical_rational(self) -> None:
        row = _minimal_document()
        row["port_catalog"]["families"][0]["probe"]["terms"][0][1] = [2, 4]
        with self.assertRaisesRegex(Plan28WireError, "canonical rational"):
            normalize_plan28_wire(row)

    def test_rejects_cooutput_not_present_on_produced_side(self) -> None:
        row = _minimal_document()
        row["port_catalog"]["decoded_nodes"][0][
            "physical_cooutput_counter"
        ] = [["b" * 64, 1]]
        with self.assertRaisesRegex(Plan28WireError, "produced submultiset"):
            normalize_plan28_wire(row)

    def test_rejects_nonidentical_catalog_alias(self) -> None:
        row = _minimal_document()
        row["port_catalog"]["bridge_node_ids"] = ["b" * 64]
        with self.assertRaisesRegex(Plan28WireError, "alias"):
            normalize_plan28_wire(row)

    def test_semantic_mutation_is_not_repaired(self) -> None:
        row = _minimal_document()
        original = copy.deepcopy(row)
        row["port_catalog"]["decoded_nodes"][0]["produced_terms"][0][
            "term_sha256"
        ] = "b" * 64
        with self.assertRaises(Plan28WireError):
            normalize_plan28_wire(row)
        self.assertNotEqual(row, original)

    def test_relative_node_hydration_is_bound_to_compact_hashes(self) -> None:
        ids = [character * 64 for character in "abcdef"]
        compiled = SimpleNamespace(
            catalog_id=ids[0],
            primitive_nodes=(SimpleNamespace(presentation_sha256=ids[1]),) * 4,
            variant_nodes=(SimpleNamespace(presentation_sha256=ids[2]),) * 143,
            fibers=(SimpleNamespace(fiber_id=ids[3]),),
            derivations=(SimpleNamespace(derivation_id=ids[4]),),
            relations=(SimpleNamespace(relation_id=ids[5]),),
            bridge_nodes=(SimpleNamespace(node_id=ids[1]),),
        )
        relative = {
            "catalog_id": ids[0],
            "primitive_presentation_sha256s": [ids[1]] * 4,
            "variant_presentation_sha256s": [ids[2]] * 143,
            "fiber_ids": [ids[3]], "derivation_ids": [ids[4]],
            "relation_ids": [ids[5]], "bridge_node_ids": [ids[1]],
        }
        artifact = {"relative_molecules": relative}
        _restore_relative_presentations(artifact, compiled)
        self.assertEqual(len(relative["primitive_nodes"]), 4)
        broken = {"relative_molecules": {
            key: value for key, value in relative.items()
            if key not in ("primitive_nodes", "variant_nodes")
        }}
        broken["relative_molecules"]["catalog_id"] = "0" * 64
        with self.assertRaisesRegex(Plan28WireError, "IDs disagree"):
            _restore_relative_presentations(broken, compiled)


if __name__ == "__main__":
    unittest.main()
