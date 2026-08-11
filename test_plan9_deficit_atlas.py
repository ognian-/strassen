from dataclasses import replace
from fractions import Fraction
from inspect import signature
import unittest

from exact_linalg import BaseRing
from tensor_scheme import RankOneTerm
from u3_anchor import anchored_roots
from u3_deficit_atlas import (
    DeficitAtlasError,
    RelativeComponent,
    RelativeNode,
    decompose_relative_presentations,
    exact_anchor_stabilizer,
    projected_template,
    reference_residual_terms,
    support_template,
    validated_support_coefficient_status,
)
from u3_j1m6 import (
    J1M6SupportWitness,
    core_at,
    problem_from_root,
)


class RelativeComponentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.reference = dict(reference_residual_terms())

    def test_block26_self_comparison_has_nineteen_exact_zero_components(self):
        roles = {column: "flexible" for column in self.reference}
        components = decompose_relative_presentations(
            roles,
            candidate_terms=self.reference,
            cancel_common=False,
        )
        self.assertEqual(len(components), 19)
        self.assertTrue(all(component.support_zero for component in components))
        self.assertTrue(all(component.rational_zero for component in components))
        self.assertEqual({component.deficit for component in components}, {0})
        self.assertEqual({len(component.cells) for component in components}, {1})

    def test_rational_mutation_does_not_change_support_but_breaks_one_component(self):
        candidate = dict(self.reference)
        column = min(candidate)
        original = candidate[column]
        factors = [list(factor) for factor in original.factors]
        active = next(index for index, value in enumerate(factors[0]) if value)
        factors[0][active] = Fraction(2) * Fraction(factors[0][active])
        candidate[column] = RankOneTerm(
            original.space, tuple(tuple(factor) for factor in factors)
        )
        components = decompose_relative_presentations(
            {index: "flexible" for index in candidate},
            candidate_terms=candidate,
            cancel_common=False,
        )
        self.assertTrue(all(component.support_zero for component in components))
        self.assertEqual(sum(component.rational_zero is False
                             for component in components), 1)

    def test_rational_layer_rejects_finite_field_and_cancels_gauge_equivalence(self):
        roles = {column: "flexible" for column in self.reference}
        finite = {
            column: term.base_change(BaseRing.prime_field(2))
            for column, term in self.reference.items()
        }
        with self.assertRaises(DeficitAtlasError):
            decompose_relative_presentations(
                roles, candidate_terms=finite, cancel_common=False
            )

        gauged = dict(self.reference)
        column = min(gauged)
        original = gauged[column]
        factors = [list(factor) for factor in original.factors]
        first = next(index for index, value in enumerate(factors[0]) if value)
        second = next(index for index, value in enumerate(factors[1]) if value)
        factors[0][first] *= 2
        factors[1][second] /= 2
        gauged[column] = RankOneTerm(
            original.space, tuple(tuple(factor) for factor in factors)
        )
        self.assertEqual(
            decompose_relative_presentations(
                roles, candidate_terms=gauged, cancel_common=True
            ),
            (),
        )

    def test_component_inventory_mutation_is_rejected(self):
        node = RelativeNode("candidate", 1, "seed")
        component = RelativeComponent(
            (node,), (0,), 0, 1, -1, 1, 0, 0, False, None
        )
        with self.assertRaises(DeficitAtlasError):
            replace(component, nonlinear_count=1)


class ProjectedAtlasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.problem = problem_from_root(anchored_roots()[300])
        cls.core = core_at(cls.problem, 0)

    def test_projected_core_remains_visibly_below_support_level(self):
        record = projected_template(self.problem, self.core)
        self.assertEqual(record["level"], "projected")
        self.assertEqual(record["h"], 6)
        self.assertEqual(record["residual_weight"], 30)
        self.assertIsNone(record["deficit_partition"])
        self.assertEqual(record["relative_components"], [])
        self.assertEqual(len(record["port_signature"]), 6)
        self.assertTrue(record["core_components"])
        self.assertGreaterEqual(record["core_interaction_count"], 0)
        self.assertEqual(record["coefficient_status"],
                         "not_applicable_projected")
        self.assertEqual(len(record["template_sha256"]), 64)

    def test_support_and_exact_anchor_stabilizers_are_not_conflated(self):
        self.assertEqual(len(exact_anchor_stabilizer()), 6)

    def test_support_count_is_recomputed_and_status_cannot_claim_a_lift(self):
        self.assertNotIn("support_count", signature(support_template).parameters)
        with self.assertRaises(DeficitAtlasError):
            validated_support_coefficient_status(
                algorithmic=False, status="verified_rational_729"
            )
        self.assertEqual(
            validated_support_coefficient_status(
                algorithmic=True, status="not_attempted"
            ),
            "verified_rational_729",
        )

    def test_unclosed_port_core_cannot_enter_support_atlas(self):
        used = set(self.core.goals)
        flexible = tuple(
            (domain.goal, domain.zero_option.column)
            for domain in self.problem.flexible_domains
            if domain.goal not in used
        )
        witness = J1M6SupportWitness(self.core, flexible)
        with self.assertRaises(Exception):
            support_template(self.problem, witness)
        with self.assertRaises(Exception):
            support_template(
                self.problem, witness,
                coefficient_status="verified_rational_729",
            )


if __name__ == "__main__":
    unittest.main()
