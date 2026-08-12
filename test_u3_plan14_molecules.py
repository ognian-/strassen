"""Focused catalog, codec, and mutation tests for Plan-14 open molecules."""

from __future__ import annotations

import copy
from dataclasses import replace
import unittest

from plan14_records import (
    ExactSignedEndpoint,
    OpenSeedMolecule,
    Plan14RecordError,
    add_sparse,
    flatten_tensor_entries,
    sparse_digest,
)
from tensor_scheme import RankOneTerm
from u3_plan14_molecules import (
    Plan14MoleculeError,
    exact_endpoint_index,
    open_molecule_report,
    open_seed_molecules,
    support_endpoint_index,
    verify_open_seed_molecule,
)


class Plan14MoleculeTests(unittest.TestCase):
    def test_complete_531_library_has_literal_nonzero_boundaries(self) -> None:
        rows = open_seed_molecules()
        self.assertEqual(len(rows), 531)
        self.assertEqual(len({row.molecule_id for row in rows}), 531)
        self.assertEqual(
            {distance: sum(row.edge_distance == distance for row in rows)
             for distance in (1, 2, 3)},
            {1: 405, 2: 78, 3: 48},
        )
        self.assertTrue(all(row.deficit == 1 for row in rows))
        self.assertTrue(all(row.boundary_entries for row in rows))
        self.assertTrue(all(not row.boundary_inside for row in rows))
        self.assertTrue(all(row.spatial_class == "margin" for row in rows))
        self.assertTrue(all(
            add_sparse(*(endpoint.signed_entries for endpoint in row.endpoints))
            == row.boundary_entries
            for row in rows
        ))
        self.assertTrue(all(verify_open_seed_molecule(row) for row in rows))

    def test_measured_profile_boundary_and_endpoint_censuses_are_stable(self) -> None:
        report = open_molecule_report()
        self.assertEqual(report["profile_counts"],
                         {"122": 15, "212": 15, "221": 15, "222": 486})
        self.assertEqual(report["boundary_size_counts"], {2: 45, 6: 486})
        self.assertEqual(report["inside_boundary_size_counts"], {0: 531})
        self.assertEqual(report["endpoint_reference_count"], 1593)
        self.assertEqual(report["distinct_exact_signed_endpoint_count"], 550)
        self.assertEqual(sum(map(len, exact_endpoint_index().values())), 1593)
        self.assertEqual(sum(map(len, support_endpoint_index().values())), 1593)

    def test_endpoint_and_molecule_codecs_preserve_literal_factors(self) -> None:
        for row in (open_seed_molecules()[0], open_seed_molecules()[45],
                    open_seed_molecules()[-1]):
            decoded = OpenSeedMolecule.from_data(row.to_data())
            self.assertEqual(decoded, row)
            for endpoint in decoded.endpoints:
                self.assertEqual(
                    ExactSignedEndpoint.from_data(endpoint.to_data()), endpoint
                )
                self.assertEqual(
                    flatten_tensor_entries(endpoint.to_rank_one_term().expand()),
                    endpoint.unsigned_entries,
                )

    def test_boundary_sign_mutation_is_rejected_by_literal_sum(self) -> None:
        wire = copy.deepcopy(open_seed_molecules()[0].to_data())
        wire["boundary_entries"][0][1] *= -1
        with self.assertRaises(Plan14RecordError):
            OpenSeedMolecule.from_data(wire)

    def test_factor_mutation_cannot_hide_behind_support_or_hash(self) -> None:
        endpoint = open_seed_molecules()[0].endpoints[0]
        wire = copy.deepcopy(endpoint.to_data())
        factor = next(axis for axis in range(3)
                      if sum(bool(value) for value in wire["factors"][axis]) == 2)
        coefficient = next(index for index, value
                           in enumerate(wire["factors"][factor]) if value)
        wire["factors"][factor][coefficient] *= -1
        with self.assertRaises(Plan14RecordError):
            ExactSignedEndpoint.from_data(wire)

    def test_consistent_same_support_sign_mutation_fails_live_section_replay(self) -> None:
        row = open_seed_molecules()[0]
        endpoint = row.endpoints[0]
        factors = [list(factor) for factor in endpoint.factors]
        factor = next(axis for axis in range(3)
                      if sum(bool(value) for value in factors[axis]) == 2)
        coefficient = next(index for index, value
                           in enumerate(factors[factor]) if value)
        factors[factor][coefficient] *= -1
        mutated_term = RankOneTerm(
            endpoint.to_rank_one_term().space,
            tuple(tuple(vector) for vector in factors),
        )
        mutated_endpoint = ExactSignedEndpoint.from_term(
            endpoint.role, endpoint.presentation_sign,
            endpoint.column_index, mutated_term,
        )
        endpoints = (mutated_endpoint,) + row.endpoints[1:]
        boundary = add_sparse(*(item.signed_entries for item in endpoints))
        forged = replace(
            row,
            endpoints=endpoints,
            boundary_entries=boundary,
            boundary_inside=(),
            boundary_outside=boundary,
            boundary_sha256=sparse_digest(boundary),
        )
        with self.assertRaises(Plan14MoleculeError):
            verify_open_seed_molecule(forged)

    def test_support_only_and_exact_keys_are_separate_objects(self) -> None:
        row = open_seed_molecules()[0]
        endpoint = row.endpoints[0]
        self.assertIsInstance(endpoint.column_index, int)
        self.assertIsInstance(endpoint.signed_signature, tuple)
        self.assertNotEqual(endpoint.column_index, endpoint.signed_signature)
        self.assertIn(endpoint.signed_signature, exact_endpoint_index())
        self.assertIn(endpoint.column_index, support_endpoint_index())

    def test_endpoint_factor_gauge_is_positive_leading_and_sign_is_stored_once(self):
        endpoint = open_seed_molecules()[0].endpoints[0]
        factors = [list(factor) for factor in endpoint.factors]
        factors[1] = [-value for value in factors[1]]
        gauge_term = RankOneTerm(
            endpoint.to_rank_one_term().space,
            tuple(tuple(vector) for vector in factors),
        )
        equivalent = ExactSignedEndpoint.from_term(
            endpoint.role, -endpoint.presentation_sign,
            endpoint.column_index, gauge_term,
        )
        self.assertEqual(equivalent, endpoint)
        self.assertTrue(all(next(value for value in factor if value) > 0
                            for factor in equivalent.factors))


if __name__ == "__main__":
    unittest.main()
