"""Focused and all-root gates for the Plan-10 Phase-1 buffer compiler."""

from collections import Counter
from dataclasses import replace
import os
import unittest

from u3_anchor import anchored_roots
from u3_compiler import compile_columns
from u3_j1m7_buffers import (
    BufferCompilerError,
    EXPECTED_ALL_ROOT_CATALOG_SHA256,
    EXPECTED_LITERAL_DICTIONARY_SHA256,
    EXPECTED_NONLINEAR_INCIDENCES,
    EXPECTED_ONE_PORT_INCIDENCES,
    EXPECTED_ZERO_INCIDENCES,
    EXPECTED_ZERO_PROFILE_TOTALS,
    EXPECTED_ZERO_WIDTH_RANGE,
    all_root_buffer_report,
    independent_root_buffer_catalog,
    literal_buffer_dictionary_report,
    root_buffer_catalog,
)
from u3_margin_core import project_root_domains, widened_margin_domains


RUN_EXTENDED = os.environ.get("PLAN10_EXTENDED") == "1"


class Plan10BufferCompilerTests(unittest.TestCase):
    def test_literal_dictionary_is_exact_and_independently_rebuilt(self) -> None:
        report = literal_buffer_dictionary_report()
        self.assertEqual(report["goal_count"], 19)
        self.assertEqual(report["nonlinear_choice_count"], 10_138)
        self.assertEqual(report["profile_inventory"], {
            "122": 1_122, "212": 1_122, "221": 1_122, "222": 6_772,
        })
        self.assertEqual(report["junk_size_inventory"], {3: 3_366, 7: 6_772})
        self.assertEqual(report["preimage_multiplicity_histogram"], {1: 10_138})
        self.assertTrue(report["independent_equal"])
        self.assertEqual(report["literal_dictionary_sha256"],
                         report["independent_dictionary_sha256"])
        if EXPECTED_LITERAL_DICTIONARY_SHA256:
            self.assertEqual(report["literal_dictionary_sha256"],
                             EXPECTED_LITERAL_DICTIONARY_SHA256)

    def test_root_zero_one_partition_is_literal_lossless_and_plan9_equal(self) -> None:
        records = compile_columns()
        widened = widened_margin_domains()
        catalog = root_buffer_catalog(0)
        self.assertEqual(catalog.edge_ordinals, (0, 35, 70))
        self.assertEqual(catalog.boundary_cells,
                         (47, 101, 217, 225, 239, 479))
        self.assertEqual((catalog.zero_count, catalog.one_count), (6_784, 166))
        projected = {item.goal: item for item in project_root_domains(
            anchored_roots()[0]
        )}
        boundary = sum(1 << cell for cell in catalog.boundary_cells)
        for domain in catalog.domains:
            expected = widened[domain.goal].nonlinear_choices
            actual_columns = tuple(sorted(
                [item.column for item in domain.buffers]
                + [item.column for item in domain.one_port_choices]
            ))
            self.assertEqual(actual_columns,
                             tuple(item.column for item in expected))
            self.assertEqual(domain.nonlinear_count, len(expected))
            self.assertEqual(
                projected[domain.goal].zero_counts,
                (domain.zero_count - domain.zero_profile_counts["222"],
                 domain.zero_profile_counts["222"]),
            )
            for item in domain.buffers:
                self.assertEqual(item.junk_mask & boundary, 0)
                self.assertIn(item.mask_size, (3, 7))
                self.assertEqual(item.mask_size, 7 if item.is_222 else 3)
                self.assertEqual(
                    records[item.column].expansion_mask,
                    (1 << item.goal) ^ item.junk_mask,
                )
                self.assertIn(item.column, item.preimage_columns)
            for item in domain.one_port_choices:
                self.assertEqual((item.junk_mask & boundary).bit_count(), 1)
                self.assertEqual(item.junk_mask & boundary,
                                 1 << item.boundary_cell)

    def test_typed_catalog_independent_route_and_goal_compatibility(self) -> None:
        for ordinal in (0, 300, 7_632):
            self.assertEqual(root_buffer_catalog(ordinal),
                             independent_root_buffer_catalog(ordinal))
        catalog = root_buffer_catalog(300)
        used = catalog.unmatched_goals[:6]
        expected = sum(domain.zero_count for domain in catalog.domains
                       if domain.goal not in used)
        compatible = catalog.compatible_buffers(used)
        self.assertEqual(catalog.compatible_buffer_count(used), expected)
        self.assertEqual(len(compatible), expected)
        self.assertFalse({item.goal for item in compatible} & set(used))
        with self.assertRaises(BufferCompilerError):
            catalog.compatible_buffer_count((0,))

    def test_records_reject_mask_preimage_port_and_digest_mutations(self) -> None:
        catalog = root_buffer_catalog(0)
        buffer = catalog.buffers[0]
        one = catalog.one_port_choices[0]
        with self.assertRaises(BufferCompilerError):
            replace(buffer, preimage_columns=())
        with self.assertRaises(BufferCompilerError):
            replace(buffer, expansion_mask=buffer.expansion_mask ^ 1)
        with self.assertRaises(BufferCompilerError):
            replace(buffer, mask_size=1)
        with self.assertRaises(BufferCompilerError):
            replace(one, boundary_cell=next(
                cell for cell in one.boundary_cells
                if cell != one.boundary_cell
            ))
        with self.assertRaises(BufferCompilerError):
            replace(catalog.domains[0], literal_partition_sha256="0" * 64)
        with self.assertRaises(BufferCompilerError):
            replace(catalog, literal_catalog_sha256="0" * 64)

    @unittest.skipUnless(
        RUN_EXTENDED,
        "set PLAN10_EXTENDED=1 for the complete two-route 7,633-root replay",
    )
    def test_extended_all_root_buffer_gate(self) -> None:
        report = all_root_buffer_report()
        self.assertEqual(report["root_count"], 7_633)
        self.assertEqual(report["root_goal_count"], 99_229)
        self.assertEqual(report["zero_incidences"], EXPECTED_ZERO_INCIDENCES)
        self.assertEqual(report["zero_profile_totals"],
                         EXPECTED_ZERO_PROFILE_TOTALS)
        self.assertEqual(
            (report["zero_width_minimum"], report["zero_width_maximum"]),
            EXPECTED_ZERO_WIDTH_RANGE,
        )
        self.assertEqual(
            report["zero_incidences"] + report["one_port_incidences"],
            report["nonlinear_incidences"],
        )
        self.assertEqual(report["one_port_incidences"],
                         EXPECTED_ONE_PORT_INCIDENCES)
        self.assertEqual(report["nonlinear_incidences"],
                         EXPECTED_NONLINEAR_INCIDENCES)
        self.assertEqual(report["zero_junk_size_totals"], {
            3: 17_391_444, 7: 33_823_684,
        })
        self.assertEqual(report["zero_preimage_multiplicity_histogram"],
                         {1: EXPECTED_ZERO_INCIDENCES})
        self.assertTrue(report["independent_equal"])
        self.assertEqual(report["literal_catalog_sha256"],
                         report["independent_catalog_sha256"])
        if EXPECTED_ALL_ROOT_CATALOG_SHA256:
            self.assertEqual(report["literal_catalog_sha256"],
                             EXPECTED_ALL_ROOT_CATALOG_SHA256)


if __name__ == "__main__":
    unittest.main()
