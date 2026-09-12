"""Focused sparse-schedule tests for Plan 27."""

from __future__ import annotations

from types import SimpleNamespace
import unittest

from exact_linalg import Z
from tensor_scheme import MatrixFormat, RankOneTerm
from test_plan26_replay import CORNER, _witness
from u3_branch import stable_digest
from u3_plan18_cover import witness_from_rank_one
from u3_plan23_synthesis import affine_signing_classes
from u3_plan27_schedule import (
    OperationSlot, Plan27ScheduleError, _all_count_edges, _seam_axes,
    compile_two_hop_schedule,
)


def _key(row):
    return row.term_key, row.term_sha256


def _operation(label, required, produced, *, resources=()):
    return SimpleNamespace(
        operation_id=stable_digest(("plan27-test-operation", label)),
        required_terms=tuple(sorted(required, key=_key)),
        produced_terms=tuple(sorted(produced, key=_key)),
        resource_ids=tuple(resources),
    )


def _service(label, required, produced, *, resources=()):
    operation = _operation(label, required, produced, resources=resources)
    return SimpleNamespace(
        service_id=stable_digest(("plan27-test-service", label)),
        operation=operation, provenance_ids=(operation.operation_id,),
    )


def _oriented_atom(index, wanted_output):
    for signing in affine_signing_classes(index, CORNER):
        for orientation in (1, -1):
            required = []
            produced = []
            for term in signing.terms:
                witness = _witness(term)
                (produced if term.presentation_sign * orientation == 1
                 else required).append(witness)
            if wanted_output in produced:
                return tuple(required), tuple(produced)
    raise AssertionError(f"atom {index} does not produce the wanted witness")


def _base_relation():
    signing = affine_signing_classes(0, CORNER)[0]
    plus = tuple(_witness(row) for row in signing.terms
                 if row.presentation_sign == 1)
    minus = tuple(_witness(row) for row in signing.terms
                  if row.presentation_sign == -1)
    if len(plus) != 2:
        plus, minus = minus, plus
    target, r2 = plus
    x, = minus
    relation = SimpleNamespace(
        relation_id=stable_digest("plan27-test-G"),
        operation_id=stable_digest("plan27-test-G"),
        required_terms=(x,), produced_terms=tuple(sorted((target, r2), key=_key)),
    )
    return relation, target, r2, x


def chain_domain(*, reverse_services=False):
    relation, target, r2, x = _base_relation()
    c2_required, c2_produced = _oriented_atom(1, x)
    a, b = c2_required
    c1_required, c1_produced = _oriented_atom(17, a)
    if target in (*c1_required, *c1_produced):
        raise AssertionError("chain fixture accidentally touches the target")
    first = _service("chain-upstream", c1_required, c1_produced)
    first_alias = _service(
        "chain-upstream-alias", c1_required, c1_produced,
    )
    second = _service("chain-middle", c2_required, c2_produced)

    # A literal identity on a port outside the chain is a deletion-safe
    # spectator and must remain in the compressed complement.
    spectator_witness = next(
        _witness(row) for row in affine_signing_classes(100, CORNER)[0].terms
        if _witness(row) not in {
            target, r2, x, *c1_required, *c1_produced,
            *c2_required, *c2_produced,
        }
    )
    spectator = _service(
        "spectator", (spectator_witness,), (spectator_witness,),
    )
    services = (first, first_alias, second, spectator)
    if reverse_services:
        services = tuple(reversed(services))
    source = tuple(sorted((*c1_required, b), key=_key))
    demand_id = stable_digest("plan27-test-chain-demand")
    interface = SimpleNamespace(
        demand_id=demand_id, relation_id=relation.relation_id,
        relation=relation, primary_relation=relation,
        required_terms=relation.required_terms,
        produced_terms=relation.produced_terms,
        missing_terms=relation.required_terms,
        target_witness=target, r2_witness=r2,
    )
    interfaces = SimpleNamespace(
        interfaces=(interface,), services=services, source_terms=source,
    )
    handoff = SimpleNamespace(
        target_witness=target, r2_witness=r2, source_terms=source,
        services=services,
    )
    return handoff, interfaces, first, second, spectator


def _gauge(value, flips):
    factors = tuple(
        tuple(-cell for cell in factor) if index in flips else factor
        for index, factor in enumerate(value.factors)
    )
    return witness_from_rank_one(
        value.column,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), factors),
    )


def cyclic_domain():
    base, target, r2, x = _base_relation()
    p = _gauge(x, {0, 1})
    # Adding p to both sides keeps G exact.  The service p->x creates two
    # opposing seams; their maximal count vector is an ownerless cycle.
    relation = SimpleNamespace(
        relation_id=stable_digest("plan27-test-cyclic-G"),
        operation_id=stable_digest("plan27-test-cyclic-G"),
        required_terms=tuple(sorted((x, p), key=_key)),
        produced_terms=tuple(sorted((target, r2, p), key=_key)),
    )
    cycle = _service("cyclic-pair", (p,), (x,))
    q = _gauge(x, {0, 2})
    r2_provider = _service("cycle-root-provider", (q,), (p,))
    source = (q,)
    interface = SimpleNamespace(
        demand_id=stable_digest("plan27-test-cyclic-demand"),
        relation_id=relation.relation_id, relation=relation,
        primary_relation=relation, target_witness=target, r2_witness=r2,
    )
    interfaces = SimpleNamespace(
        interfaces=(interface,), services=(cycle, r2_provider),
        source_terms=source,
    )
    handoff = SimpleNamespace(
        target_witness=target, r2_witness=r2,
        services=(cycle, r2_provider), source_terms=source,
    )
    return handoff, interfaces, cycle, r2_provider


def repeated_service_domain():
    base, target, r2, x = _base_relation()
    relation = SimpleNamespace(
        relation_id=stable_digest("plan27-test-repeated-G"),
        operation_id=stable_digest("plan27-test-repeated-G"),
        required_terms=(x, x),
        produced_terms=tuple(sorted((target, r2, x), key=_key)),
    )
    required, produced = _oriented_atom(1, x)
    service = _service("repeated-provider", required, produced)
    source = tuple(sorted(required, key=_key))
    interface = SimpleNamespace(
        demand_id=stable_digest("plan27-test-repeated-demand"),
        relation_id=relation.relation_id, relation=relation,
        primary_relation=relation, target_witness=target, r2_witness=r2,
    )
    interfaces = SimpleNamespace(
        interfaces=(interface,), services=(service,), source_terms=source,
    )
    handoff = SimpleNamespace(
        target_witness=target, r2_witness=r2,
        services=(service,), source_terms=source,
    )
    return handoff, interfaces, service


def no_r2_domain():
    _base, _old_target, r2, x = _base_relation()
    target = x
    y = _gauge(x, {0, 1})
    z = _gauge(x, {0, 2})
    q = _gauge(x, {1, 2})
    relation = SimpleNamespace(
        relation_id=stable_digest("plan27-test-no-r2-G"),
        operation_id=stable_digest("plan27-test-no-r2-G"),
        required_terms=(y,), produced_terms=(target,),
    )
    middle = _service("no-r2-middle", (z,), (y,))
    upstream = _service("no-r2-upstream", (q,), (z,))
    source = (q,)
    interface = SimpleNamespace(
        demand_id=stable_digest("plan27-test-no-r2-demand"),
        relation_id=relation.relation_id, relation=relation,
        primary_relation=relation, target_witness=target, r2_witness=r2,
    )
    interfaces = SimpleNamespace(
        interfaces=(interface,), services=(middle, upstream),
        source_terms=source,
    )
    handoff = SimpleNamespace(
        target_witness=target, r2_witness=r2,
        services=(middle, upstream), source_terms=source,
    )
    return handoff, interfaces, upstream, middle


def bidirectional_added_domain():
    _base, target, r2, x = _base_relation()
    middle_required, middle_produced = _oriented_atom(1, x)
    occupied = {target, r2, x, *middle_required, *middle_produced}
    q = next(
        _witness(row) for row in affine_signing_classes(100, CORNER)[0].terms
        if _witness(row) not in occupied
    )
    relation = SimpleNamespace(
        relation_id=stable_digest("plan27-test-bidirectional-G"),
        operation_id=stable_digest("plan27-test-bidirectional-G"),
        required_terms=tuple(sorted((x, q), key=_key)),
        produced_terms=tuple(sorted((target, r2, q), key=_key)),
    )
    middle = _service("bidirectional-middle", middle_required, middle_produced)
    loop = _service("bidirectional-loop", (q,), (q,))
    source = tuple(sorted(middle_required, key=_key))
    interface = SimpleNamespace(
        demand_id=stable_digest("plan27-test-bidirectional-demand"),
        relation_id=relation.relation_id, relation=relation,
        primary_relation=relation, target_witness=target, r2_witness=r2,
    )
    interfaces = SimpleNamespace(
        interfaces=(interface,), services=(middle, loop), source_terms=source,
    )
    handoff = SimpleNamespace(
        target_witness=target, r2_witness=r2,
        services=(middle, loop), source_terms=source,
    )
    return handoff, interfaces, middle, loop


def cleanup_domain():
    """A second supplier whose only payoff is removing a column collision."""

    g_signing = affine_signing_classes(0, CORNER)[0]
    g_required = tuple(
        _witness(row) for row in g_signing.terms
        if row.presentation_sign == 1
    )
    target, = tuple(
        _witness(row) for row in g_signing.terms
        if row.presentation_sign == -1
    )
    a, b = g_required

    c1_signing = affine_signing_classes(9, CORNER)[1]
    c1_required = tuple(
        _witness(row) for row in c1_signing.terms
        if row.presentation_sign == 1
    )
    c1_produced = tuple(
        _witness(row) for row in c1_signing.terms
        if row.presentation_sign == -1
    )
    if a not in c1_produced:
        raise AssertionError("cleanup fixture lost its G/C1 seam")
    p, = tuple(row for row in c1_produced if row != a)

    c2_signing = affine_signing_classes(17, CORNER)[0]
    c2_required = tuple(
        _witness(row) for row in c2_signing.terms
        if row.presentation_sign == -1
    )
    c2_produced = tuple(
        _witness(row) for row in c2_signing.terms
        if row.presentation_sign == 1
    )
    if c2_required != (p,):
        raise AssertionError("cleanup fixture lost its exposed cooutput seam")

    occupied_columns = {
        target.column, a.column, b.column, p.column,
        *(row.column for row in c1_required),
        *(row.column for row in c2_produced),
    }
    r2 = next(
        _witness(row) for row in affine_signing_classes(100, CORNER)[0].terms
        if _witness(row).column not in occupied_columns
    )
    # q is a distinct literal witness in p's column.  It survives from the
    # source; deleting C2 leaves p beside it, while the full fused exterior
    # consumes p and is collision-free.
    q = _gauge(p, {0, 1})
    relation = SimpleNamespace(
        relation_id=stable_digest("plan27-test-cleanup-G"),
        operation_id=stable_digest("plan27-test-cleanup-G"),
        required_terms=tuple(sorted((*g_required, r2), key=_key)),
        produced_terms=tuple(sorted((target, r2), key=_key)),
    )
    first = _service("cleanup-maker", c1_required, c1_produced)
    second = _service("cleanup-consumer", c2_required, c2_produced)
    source = tuple(sorted((*c1_required, b, r2, q), key=_key))
    interface = SimpleNamespace(
        demand_id=stable_digest("plan27-test-cleanup-demand"),
        relation_id=relation.relation_id, relation=relation,
        primary_relation=relation, target_witness=target, r2_witness=r2,
    )
    interfaces = SimpleNamespace(
        interfaces=(interface,), services=(first, second), source_terms=source,
    )
    handoff = SimpleNamespace(
        target_witness=target, r2_witness=r2,
        services=(first, second), source_terms=source,
    )
    return handoff, interfaces, first, second, p.column


class Plan27ScheduleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.domain = chain_domain()
        cls.schedule = compile_two_hop_schedule(*cls.domain[:2])

    def test_sparse_chain_and_complement_replace_service_square(self):
        handoff, interfaces, upstream, middle, spectator = self.domain
        roots = tuple(row for row in self.schedule.root_presentations
                      if row.first_service_id == middle.service_id)
        self.assertTrue(roots)
        candidates = tuple(row for row in self.schedule.candidates
                           if row.root_id in {root.root_id for root in roots})
        self.assertTrue(any(row.second_service_id == upstream.service_id
                            for row in candidates))
        self.assertFalse(any(row.second_service_id == spectator.service_id
                             for row in candidates))
        self.assertEqual(
            self.schedule.raw_square_count,
            len(interfaces.interfaces) * len(interfaces.services) ** 2,
        )
        self.assertLess(self.schedule.candidate_universe_count,
                        self.schedule.raw_square_count)
        complement = next(row for row in self.schedule.complements
                          if row.root_id == roots[0].root_id)
        self.assertTrue(complement.deletion_safe)
        self.assertGreater(complement.unscheduled_service_count, 0)
        summaries = self.schedule.to_data()[
            "per_demand_closure_summary"
        ]
        self.assertEqual(len(summaries), 1)
        self.assertEqual(
            summaries[0]["two_hop_candidate_count"],
            self.schedule.candidate_universe_count,
        )
        self.assertEqual(
            summaries[0]["one_hop_root_presentation_count"],
            len(self.schedule.root_presentations),
        )

    def test_service_and_posting_permutations_are_invariant(self):
        other = compile_two_hop_schedule(*chain_domain(reverse_services=True)[:2])
        self.assertEqual(other.schedule_id, self.schedule.schedule_id)
        self.assertEqual(other.universe_id, self.schedule.universe_id)

    def test_cursor_is_inclusive_cumulative_and_deterministic(self):
        if self.schedule.candidate_universe_count < 2:
            self.skipTest("fixture has fewer than two sparse candidates")
        first = compile_two_hop_schedule(
            *self.domain[:2], max_rows=1,
        )
        self.assertFalse(first.complete)
        self.assertEqual(len(first.candidates), 1)
        resumed = compile_two_hop_schedule(
            *self.domain[:2], cursor=first.cursor, max_rows=10_000,
        )
        self.assertTrue(resumed.complete)
        self.assertEqual(resumed.schedule_id, self.schedule.schedule_id)
        self.assertEqual(resumed.candidates, self.schedule.candidates)
        forged = SimpleNamespace(
            offset=first.cursor.offset, total=first.cursor.total,
            universe_id=stable_digest("wrong-universe"),
        )
        with self.assertRaisesRegex(Plan27ScheduleError, "cursor"):
            compile_two_hop_schedule(*self.domain[:2], cursor=forged)

    def test_nonmaximal_and_maximal_root_vectors_are_both_retained(self):
        handoff, interfaces, cycle, _provider = cyclic_domain()
        schedule = compile_two_hop_schedule(handoff, interfaces)
        roots = tuple(row for row in schedule.root_presentations
                      if row.first_service_id == cycle.service_id)
        self.assertEqual({len(row.cancellation_edges) for row in roots}, {1, 2})
        self.assertGreaterEqual(len(roots), 3)

    def test_shared_equal_port_capacity_enumerates_both_injective_matchings(self):
        _relation, _target, _r2, x = _base_relation()
        producer_op = _operation("shared-producer", (x, x), (x, x))
        left_op = _operation("shared-left", (x,), (x,))
        right_op = _operation("shared-right", (x,), (x,))
        producer = OperationSlot.create(
            role="C2", operation=producer_op,
            service_id=stable_digest("shared-producer-service"),
        )
        left = OperationSlot.create(role="G", operation=left_op)
        right = OperationSlot.create(
            role="C1", operation=right_op,
            service_id=stable_digest("shared-right-service"),
        )
        axes = _seam_axes((producer,), (left, right))
        variants = _all_count_edges(axes, allow_empty=False)
        perfect = tuple(row for row in variants if len(row) == 2)
        self.assertEqual(len(perfect), 2)
        for matching in perfect:
            outputs = [row.producer.port_id for row in matching]
            inputs = [row.consumer.port_id for row in matching]
            self.assertEqual(len(outputs), len(set(outputs)))
            self.assertEqual(len(inputs), len(set(inputs)))


if __name__ == "__main__":
    unittest.main()
