#!/usr/bin/env python3
"""Focused tests for the bounded genuine Plan-28 family alphabet."""

from __future__ import annotations

from collections import Counter
import unittest

from u3_plan28_catalog import (
    TERM_PROFILES, compile_port_catalog, decoded_sector_transition,
)
from u3_plan28_controls import NONCORNER_NONSCALE_SECTORS


class Plan28CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = compile_port_catalog()

    def test_declared_real_family_layers_are_present(self) -> None:
        kinds = Counter(row.family_kind for row in self.catalog.families)
        self.assertEqual(kinds["term_torus"], len(TERM_PROFILES))
        self.assertEqual(kinds["rectangular_shear"], 6)
        self.assertEqual(kinds["block26_shear_product"], 1)
        self.assertGreater(kinds["delta1_fixed_point"], 0)
        self.assertEqual(kinds["corpus_fixed_point"], 1)
        self.assertTrue(self.catalog.fixed_service_adapter_available)

    def test_localized_221_is_not_counted_as_global(self) -> None:
        family = next(row for row in self.catalog.families
                      if row.support_profile == "221")
        decoder = next(row for row in self.catalog.decoders
                       if row.family_id == family.family_id)
        self.assertEqual(decoder.decoder_strength, "localized")
        self.assertTrue(family.gauge_slice.requires_localization)

    def test_sector_transitions_are_exact_physical_joint_nodes(self) -> None:
        # A catalog compiled without live witnesses does not fabricate search
        # suppliers.  The twelve endpoint controls remain directly replayable.
        self.assertEqual(len(self.catalog.decoded_nodes), 0)
        self.assertEqual(len(self.catalog.bridge_nodes), 0)
        for sector in NONCORNER_NONSCALE_SECTORS:
            forward = decoded_sector_transition(sector, 1)
            reverse = decoded_sector_transition(sector, -1)
            self.assertEqual(Counter(forward.required_terms),
                             Counter(reverse.produced_terms))
            self.assertEqual(Counter(forward.produced_terms),
                             Counter(reverse.required_terms))
            self.assertEqual(Counter(forward.physical_cooutput_terms),
                             Counter(forward.produced_terms))
            self.assertFalse(
                set(forward.observational_byproducts)
                & {row.term_sha256 for row in forward.physical_cooutput_terms}
            )
            self.assertEqual(forward.interface_width, 1)
            self.assertIsNotNone(forward.decoder_id)
            self.assertEqual(forward.source_parameters, ((0, 1),))
            self.assertEqual(forward.target_parameters, ((1, 1),))


if __name__ == "__main__":
    unittest.main()
