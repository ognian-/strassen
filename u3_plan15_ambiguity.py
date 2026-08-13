#!/usr/bin/env python3
"""Exact same-boundary ambiguity mining and one controlled feedback pass."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import combinations
from typing import Mapping, Sequence

from plan14_records import SparseEntries, add_sparse, negate_sparse
from u3_anchor import spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_plan14_atoms import ExactPresentationTerm
from u3_plan15_chart import (
    AbstractParallelItem,
    ChartState,
    MAX_CHART_KEYS_PER_DIRECTION,
    MAX_GENERATED_PRODUCTION_JOINS,
    _apply_forward,
    _backward_parallel_bridge,
    _coordinate_parallel_bridge,
    _dag_terminal_multiset,
    _term_registry,
    compile_abstract_parallel_chart,
    compile_charts,
)
from u3_plan15_grammar import (
    GrammarProduction,
    TermKey,
    compile_grammar,
)


MAX_AMBIGUITY_PAIRS = 25_000
MAX_EXACT_AMBIGUITY_REPLAYS = 10_000
MAX_AMBIGUITY_PAIRS_PER_LAYER = MAX_AMBIGUITY_PAIRS // 2
MAX_EXACT_AMBIGUITY_REPLAYS_PER_LAYER = MAX_EXACT_AMBIGUITY_REPLAYS // 2


class Plan15AmbiguityError(ValueError):
    """A claimed parse ambiguity does not yield its exact relation."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan15AmbiguityError(message)


def _difference(
    positive: Sequence[TermKey], negative: Sequence[TermKey],
) -> SparseEntries:
    return add_sparse(
        *(entries for _, entries in positive),
        *(negate_sparse(entries) for _, entries in negative),
    )


def _relation_sides(
    left: Sequence[TermKey], right: Sequence[TermKey],
) -> tuple[tuple[TermKey, ...], tuple[TermKey, ...]]:
    common = set(left) & set(right)
    positive = tuple(sorted(set(left) - common))
    negative = tuple(sorted(set(right) - common))
    _require(positive and negative,
             "same-boundary pair differs only by coherence/provenance")
    direct = positive, negative
    reverse = negative, positive
    return min(direct, reverse)


def _cancel_multiset_sides(
    positive_values: Sequence[TermKey],
    negative_values: Sequence[TermKey],
) -> tuple[tuple[TermKey, ...], tuple[TermKey, ...]]:
    """Cancel an exact term multiset without forgetting multiplicity."""

    positive = Counter(positive_values)
    negative = Counter(negative_values)
    for term in tuple(positive.keys() & negative.keys()):
        count = min(positive[term], negative[term])
        positive[term] -= count
        negative[term] -= count
    positive_terms = tuple(sorted(
        term for term, count in positive.items() for _ in range(count)
    ))
    negative_terms = tuple(sorted(
        term for term, count in negative.items() for _ in range(count)
    ))
    _require(positive_terms and negative_terms,
             "same-boundary pair differs only by coherence/provenance")
    return min(
        (positive_terms, negative_terms),
        (negative_terms, positive_terms),
    )


def _abstract_relation_sides(
    left: AbstractParallelItem, right: AbstractParallelItem,
) -> tuple[tuple[TermKey, ...], tuple[TermKey, ...]]:
    """Subtract two arrows with the same exact relative boundary."""

    return _cancel_multiset_sides(
        left.produced_terms + right.required_terms,
        left.required_terms + right.produced_terms,
    )


@dataclass(frozen=True, slots=True)
class AmbiguityContext:
    left_state_id: str
    right_state_id: str
    direction: str
    left_derivation: tuple[str, ...]
    right_derivation: tuple[str, ...]
    left_derivation_dag: tuple[object, ...] | None = None
    right_derivation_dag: tuple[object, ...] | None = None

    @property
    def sort_key(self) -> tuple[object, ...]:
        return (
            self.left_state_id, self.right_state_id, self.direction,
            self.left_derivation, self.right_derivation,
            repr(self.left_derivation_dag), repr(self.right_derivation_dag),
        )

    def __post_init__(self) -> None:
        _require(
            all(type(value) is str and len(value) == 64
                for value in (self.left_state_id, self.right_state_id))
            and self.left_state_id < self.right_state_id,
            "ambiguity context state IDs are malformed",
        )
        _require(self.direction in {
            "forward", "backward", "abstract_parallel",
        },
                 "ambiguity context direction is invalid")
        _require(
            type(self.left_derivation) is tuple
            and type(self.right_derivation) is tuple
            and all(type(value) is str and len(value) == 64
                    for value in (self.left_derivation
                                  + self.right_derivation)),
            "ambiguity context derivations are malformed",
        )
        _require(
            (self.direction != "abstract_parallel"
             and self.left_derivation_dag is None
             and self.right_derivation_dag is None)
            or (self.direction == "abstract_parallel"
                and type(self.left_derivation_dag) is tuple
                and type(self.right_derivation_dag) is tuple),
            "ambiguity DAG payload disagrees with its chart layer",
        )
        if self.direction == "abstract_parallel":
            _require(
                self.left_derivation
                == _dag_terminal_multiset(self.left_derivation_dag)
                and self.right_derivation
                == _dag_terminal_multiset(self.right_derivation_dag),
                "ambiguity flattened provenance does not match its DAG",
            )

    def to_data(self) -> dict[str, object]:
        return {
            "left_state_id": self.left_state_id,
            "right_state_id": self.right_state_id,
            "direction": self.direction,
            "left_derivation": list(self.left_derivation),
            "right_derivation": list(self.right_derivation),
            "left_derivation_dag": self.left_derivation_dag,
            "right_derivation_dag": self.right_derivation_dag,
        }


@dataclass(frozen=True, slots=True)
class AmbiguityRelation:
    relation_id: str
    positive_terms: tuple[TermKey, ...]
    negative_terms: tuple[TermKey, ...]
    left_state_id: str
    right_state_id: str
    classification: str
    feedback_reason: str
    feedback_orientations: tuple[int, ...]
    contexts: tuple[AmbiguityContext, ...]

    def __post_init__(self) -> None:
        _require(type(self.relation_id) is str and len(self.relation_id) == 64,
                 "ambiguity relation ID is malformed")
        _require(self.positive_terms and self.negative_terms
                 and _difference(self.positive_terms, self.negative_terms) == (),
                 "ambiguity difference is empty or nonzero")
        _require(self.classification in {
            "known_terminal_relation", "novel_in_scope_relation",
        }, "ambiguity classification is invalid")
        _require(self.feedback_reason in {
            "new_demanded_endpoint", "strict_complexity_reduction",
            "report_only_no_well_founded_improvement",
        }, "ambiguity feedback reason is invalid")
        _require(
            type(self.feedback_orientations) is tuple
            and self.feedback_orientations
            == tuple(sorted(set(self.feedback_orientations)))
            and set(self.feedback_orientations) <= {-1, 1},
            "ambiguity feedback orientations are malformed",
        )
        _require(
            bool(self.feedback_orientations)
            == (self.feedback_reason
                != "report_only_no_well_founded_improvement"),
            "feedback eligibility and oriented productions disagree",
        )
        _require(
            type(self.contexts) is tuple and self.contexts
            and self.contexts == tuple(sorted(
                set(self.contexts), key=lambda row: row.sort_key,
            ))
            and self.left_state_id == self.contexts[0].left_state_id
            and self.right_state_id == self.contexts[0].right_state_id,
            "ambiguity derivation contexts are empty or noncanonical",
        )

    @property
    def weight(self) -> int:
        return len(self.positive_terms) + len(self.negative_terms)

    def oriented_sides(self) -> tuple[
        tuple[tuple[TermKey, ...], tuple[TermKey, ...]], ...
    ]:
        return (
            (self.negative_terms, self.positive_terms),
            (self.positive_terms, self.negative_terms),
        )

    def to_data(self) -> dict[str, object]:
        records = compile_columns()
        positive_spatial = Counter(
            spatial_class(records[column]) for column, _ in self.positive_terms
        )
        negative_spatial = Counter(
            spatial_class(records[column]) for column, _ in self.negative_terms
        )
        positive_profiles = Counter(
            records[column].profile for column, _ in self.positive_terms
        )
        negative_profiles = Counter(
            records[column].profile for column, _ in self.negative_terms
        )
        return {
            "relation_id": self.relation_id,
            "positive_columns": [row[0] for row in self.positive_terms],
            "negative_columns": [row[0] for row in self.negative_terms],
            "positive_terms": [[column, [list(row) for row in entries]]
                               for column, entries in self.positive_terms],
            "negative_terms": [[column, [list(row) for row in entries]]
                               for column, entries in self.negative_terms],
            "weight": self.weight,
            "left_state_id": self.left_state_id,
            "right_state_id": self.right_state_id,
            "classification": self.classification,
            "feedback_reason": self.feedback_reason,
            "feedback_orientations": list(self.feedback_orientations),
            "source_target_costs": {
                "positive": len(self.positive_terms),
                "negative": len(self.negative_terms),
                "positive_minus_negative": (
                    len(self.positive_terms) - len(self.negative_terms)
                ),
            },
            "spatial_inventory": {
                "positive": dict(sorted(positive_spatial.items())),
                "negative": dict(sorted(negative_spatial.items())),
            },
            "profile_inventory": {
                "positive": dict(sorted(positive_profiles.items())),
                "negative": dict(sorted(negative_profiles.items())),
            },
            "context_count": len(self.contexts),
            "contexts": [row.to_data() for row in self.contexts],
        }


def _relation_id(
    positive: Sequence[TermKey], negative: Sequence[TermKey],
) -> str:
    return stable_digest({
        "schema": "plan15_parse_ambiguity_relation_v1",
        "positive": [[column, [list(row) for row in entries]]
                     for column, entries in positive],
        "negative": [[column, [list(row) for row in entries]]
                     for column, entries in negative],
    })


def _known_zero_sides() -> set[
    tuple[tuple[TermKey, ...], tuple[TermKey, ...]]
]:
    output = set()
    for production in compile_grammar().productions:
        if production.boundary_entries:
            continue
        pair = (
            tuple(sorted(production.produced_terms)),
            tuple(sorted(production.required_terms)),
        )
        output.add(min(pair, (pair[1], pair[0])))
    return output


def _side_complexity(terms: Sequence[TermKey]) -> tuple[int, int]:
    """A terminating cost for directed ambiguity feedback.

    Term count is primary.  At equal cost, fewer live junction tensors is a
    strict improvement.  We deliberately do not add both orientations of one
    equality: doing so would turn a nominal reduction rule into an immediate
    two-cycle.
    """

    records = compile_columns()
    return (
        len(terms),
        sum(spatial_class(records[column]) == "junction"
            for column, _ in terms),
    )


def _reducing_orientations(
    positive: Sequence[TermKey], negative: Sequence[TermKey],
) -> tuple[int, ...]:
    sides = (
        (1, negative, positive),
        (-1, positive, negative),
    )
    return tuple(sorted(
        orientation for orientation, required, produced in sides
        if _side_complexity(required) > _side_complexity(produced)
    ))


def _production_from_ambiguity(
    relation: AmbiguityRelation, orientation: int,
    registry: Mapping[TermKey, object],
) -> GrammarProduction:
    required, produced = relation.oriented_sides()[0 if orientation == 1 else 1]
    terms = []
    for presentation_sign, values in ((-1, required), (1, produced)):
        for key in values:
            column, _ = key
            rank_one = registry[key]
            terms.append(ExactPresentationTerm.from_factors(
                presentation_sign, column, rank_one.factors,
            ))
    canonical = tuple(sorted(terms, key=lambda row: row.canonical_key))
    # Rank-one factor normalization may move an actual tensor sign into the
    # presentation coefficient; verify the intended exact sides afterward.
    actual_required = tuple(sorted(
        (term.column_index, negate_sparse(term.signed_entries))
        for term in canonical if term.presentation_sign == -1
    ))
    actual_produced = tuple(sorted(
        (term.column_index, term.signed_entries)
        for term in canonical if term.presentation_sign == 1
    ))
    _require((actual_required, actual_produced) == (required, produced),
             "feedback factor witnesses changed the ambiguity orientation")
    pid = stable_digest({
        "schema": "plan15_feedback_production_v1",
        "relation_id": relation.relation_id,
        "orientation": orientation,
    })
    return GrammarProduction(
        pid, "targeted_zero_relation", canonical, (), None, 0,
        (f"ambiguity:{relation.relation_id}:{orientation}",),
    )


@dataclass(frozen=True, slots=True)
class AmbiguityAtlas:
    relations: tuple[AmbiguityRelation, ...]
    candidate_pair_count: int
    exact_zero_replay_count: int
    candidate_pair_counts: tuple[tuple[str, int], ...]
    exact_zero_replay_counts: tuple[tuple[str, int], ...]
    duplicate_relation_derivation_count: int
    frontier: dict[str, object] | None
    feedback_production_count: int
    feedback_application_checks: int
    demand_feedback_application_checks: int
    feedback_new_state_count: int
    feedback_reached_demand_count: int
    feedback_frontier: dict[str, object] | None
    first_demand_hit: dict[str, object] | None

    @property
    def complete(self) -> bool:
        return self.frontier is None and self.feedback_frontier is None

    def to_data(self, *, include_rows: bool = True) -> dict[str, object]:
        classifications = Counter(row.classification for row in self.relations)
        reasons = Counter(row.feedback_reason for row in self.relations)
        context_counts = Counter(len(row.contexts) for row in self.relations)
        return {
            "kind": "plan15_exact_parse_ambiguity_atlas",
            "status": "complete" if self.complete else "unknown_frontier",
            "candidate_pair_count": self.candidate_pair_count,
            "exact_zero_replay_count": self.exact_zero_replay_count,
            "candidate_pair_counts": dict(self.candidate_pair_counts),
            "exact_zero_replay_counts": dict(
                self.exact_zero_replay_counts
            ),
            "distinct_relation_count": len(self.relations),
            "duplicate_relation_derivation_count": (
                self.duplicate_relation_derivation_count
            ),
            "classification_counts": dict(sorted(classifications.items())),
            "feedback_reason_counts": dict(sorted(reasons.items())),
            "relation_weight_histogram": dict(sorted(Counter(
                row.weight for row in self.relations
            ).items())),
            "derivation_context_count": sum(
                len(row.contexts) for row in self.relations
            ),
            "contexts_per_relation_histogram": dict(sorted(
                context_counts.items()
            )),
            "relation_set_sha256": stable_digest(
                [row.relation_id for row in self.relations]
            ),
            "relation_context_set_sha256": stable_digest([
                stable_digest({
                    "relation_id": row.relation_id,
                    "contexts": [context.to_data()
                                 for context in row.contexts],
                }) for row in self.relations
            ]),
            "frontier": self.frontier,
            "feedback_rounds_attempted": 1,
            "feedback_rounds_completed": (
                1 if self.feedback_frontier is None else 0
            ),
            "feedback_status": (
                "complete_one_bounded_round"
                if self.feedback_frontier is None
                else "unknown_feedback_frontier"
            ),
            "feedback_production_count": self.feedback_production_count,
            "feedback_application_checks": self.feedback_application_checks,
            "demand_feedback_application_checks": (
                self.demand_feedback_application_checks
            ),
            "demand_feedback_complete": not (
                self.feedback_frontier is not None
                and self.feedback_frontier["reason"]
                == "shared_production_join_cap_demand_feedback"
            ),
            "feedback_new_state_count": self.feedback_new_state_count,
            "feedback_reached_demand_count": self.feedback_reached_demand_count,
            "feedback_frontier": self.feedback_frontier,
            "first_demand_hit": self.first_demand_hit,
            "generation_claimed": False,
            "confluence_claimed": False,
            "relations": ([row.to_data() for row in self.relations]
                          if include_rows else []),
        }


@lru_cache(maxsize=1)
def compile_ambiguities() -> AmbiguityAtlas:
    chart = compile_charts()
    abstract = compile_abstract_parallel_chart()
    grammar = compile_grammar()
    known = _known_zero_sides()
    buckets: dict[tuple[object, ...], list[ChartState]] = defaultdict(list)
    # Mine both chart layers.  The state's boundary bucket includes its
    # coordinate-root or fixed-demand binding, so an abstract regression is
    # never compared with an applicable coordinate presentation.
    for state in (*chart.forward_states, *chart.backward_states):
        if state.depth:
            buckets[state.boundary_bucket].append(state)
    candidates = 0
    replays = 0
    candidate_counts: Counter[str] = Counter()
    replay_counts: Counter[str] = Counter()
    frontier = None
    relations: dict[str, AmbiguityRelation] = {}
    demands = set(grammar.demanded_terms)
    already_reached = {
        demand for state in chart.forward_states for demand in demands
        if demand in set(state.terms)
    }
    stop = False
    for bucket in sorted(buckets, key=repr):
        states = tuple(sorted(buckets[bucket], key=lambda row: row.state_id))
        if len(states) < 2:
            continue
        for left, right in combinations(states, 2):
            lane = "coordinate"
            if candidate_counts[lane] >= (
                MAX_AMBIGUITY_PAIRS_PER_LAYER
            ):
                frontier = {
                    "reason": "ambiguity_pair_cap",
                    "boundary_bucket_sha256": stable_digest(repr(bucket)),
                    "left_state_id": left.state_id,
                    "right_state_id": right.state_id,
                }
                stop = True
                break
            candidates += 1
            candidate_counts[lane] += 1
            try:
                positive, negative = _relation_sides(left.terms, right.terms)
            except Plan15AmbiguityError:
                # Same live presentation reached by a different association;
                # application-key dedup normally catches this earlier.
                continue
            if replay_counts[lane] >= (
                MAX_EXACT_AMBIGUITY_REPLAYS_PER_LAYER
            ):
                frontier = {
                    "reason": "ambiguity_zero_replay_cap",
                    "boundary_bucket_sha256": stable_digest(repr(bucket)),
                    "left_state_id": left.state_id,
                    "right_state_id": right.state_id,
                }
                stop = True
                break
            replays += 1
            replay_counts[lane] += 1
            _require(_difference(positive, negative) == (),
                     "same-boundary chart states did not subtract to zero")
            _require(left.direction == right.direction,
                     "ambiguity crossed abstract/applicable chart layers")
            rid = _relation_id(positive, negative)
            contexts_for_pair = tuple(
                AmbiguityContext(
                    left.state_id, right.state_id, left.direction,
                    left_derivation, right_derivation,
                )
                for left_derivation in left.derivation_contexts
                for right_derivation in right.derivation_contexts
            )
            if rid in relations:
                current = relations[rid]
                contexts = tuple(sorted(
                    set(current.contexts + contexts_for_pair),
                    key=lambda row: row.sort_key,
                ))
                relations[rid] = replace(
                    current, left_state_id=contexts[0].left_state_id,
                    right_state_id=contexts[0].right_state_id,
                    contexts=contexts,
                )
                continue
            side_key = min((positive, negative), (negative, positive))
            classification = (
                "known_terminal_relation" if side_key in known
                else "novel_in_scope_relation"
            )
            new_demand = bool((set(positive) | set(negative))
                              & (demands - already_reached))
            demand_orientations = tuple(sorted(
                orientation
                for orientation, (_, produced) in zip(
                    (1, -1),
                    ((negative, positive), (positive, negative)),
                )
                if bool(set(produced) & (demands - already_reached))
            ))
            reducing_orientations = _reducing_orientations(
                positive, negative,
            )
            if new_demand and demand_orientations:
                feedback_reason = "new_demanded_endpoint"
                feedback_orientations = demand_orientations
            elif reducing_orientations:
                feedback_reason = "strict_complexity_reduction"
                feedback_orientations = reducing_orientations
            else:
                feedback_reason = "report_only_no_well_founded_improvement"
                feedback_orientations = ()
            relations[rid] = AmbiguityRelation(
                rid, positive, negative, left.state_id, right.state_id,
                classification, feedback_reason, feedback_orientations,
                tuple(sorted(set(contexts_for_pair),
                             key=lambda row: row.sort_key)),
            )
        if stop:
            break

    # Give the root-independent parallel chart an explicit, separate
    # ambiguity lane.  Coordinate and abstract entries never share a bucket,
    # and the same global pair/replay ceilings apply across both lanes.
    abstract_buckets: dict[
        tuple[object, ...], list[AbstractParallelItem]
    ] = defaultdict(list)
    for item in abstract.items:
        abstract_buckets[item.boundary_bucket].append(item)
    coordinate_frontier = frontier
    stop = False
    frontier = None
    for bucket in sorted(abstract_buckets, key=repr):
            items = tuple(sorted(
                abstract_buckets[bucket], key=lambda row: row.item_id
            ))
            if len(items) < 2:
                continue
            for left, right in combinations(items, 2):
                if candidate_counts["abstract_parallel"] >= (
                    MAX_AMBIGUITY_PAIRS_PER_LAYER
                ):
                    frontier = {
                        "reason": "ambiguity_pair_cap",
                        "layer": "abstract_parallel",
                        "boundary_bucket_sha256": stable_digest(repr(bucket)),
                        "left_state_id": left.item_id,
                        "right_state_id": right.item_id,
                    }
                    stop = True
                    break
                candidates += 1
                candidate_counts["abstract_parallel"] += 1
                try:
                    positive, negative = _abstract_relation_sides(left, right)
                except Plan15AmbiguityError:
                    continue
                if replay_counts["abstract_parallel"] >= (
                    MAX_EXACT_AMBIGUITY_REPLAYS_PER_LAYER
                ):
                    frontier = {
                        "reason": "ambiguity_zero_replay_cap",
                        "layer": "abstract_parallel",
                        "boundary_bucket_sha256": stable_digest(repr(bucket)),
                        "left_state_id": left.item_id,
                        "right_state_id": right.item_id,
                    }
                    stop = True
                    break
                replays += 1
                replay_counts["abstract_parallel"] += 1
                _require(
                    _difference(positive, negative) == (),
                    "abstract same-boundary arrows did not subtract to zero",
                )
                rid = _relation_id(positive, negative)
                left_id, right_id = sorted((left.item_id, right.item_id))
                left_provenances = left.provenances
                right_provenances = right.provenances
                if left.item_id > right.item_id:
                    left_provenances, right_provenances = (
                        right_provenances, left_provenances
                    )
                contexts_for_pair = tuple(
                    AmbiguityContext(
                        left_id, right_id, "abstract_parallel",
                        left_row.terminal_multiset,
                        right_row.terminal_multiset,
                        left_row.derivation_dag,
                        right_row.derivation_dag,
                    )
                    for left_row in left_provenances
                    for right_row in right_provenances
                )
                if rid in relations:
                    current = relations[rid]
                    contexts = tuple(sorted(
                        set(current.contexts + contexts_for_pair),
                        key=lambda row: row.sort_key,
                    ))
                    relations[rid] = replace(
                        current, left_state_id=contexts[0].left_state_id,
                        right_state_id=contexts[0].right_state_id,
                        contexts=contexts,
                    )
                    continue
                side_key = min(
                    (positive, negative), (negative, positive)
                )
                classification = (
                    "known_terminal_relation" if side_key in known
                    else "novel_in_scope_relation"
                )
                new_demand = bool(
                    (set(positive) | set(negative))
                    & (demands - already_reached)
                )
                demand_orientations = tuple(sorted(
                    orientation
                    for orientation, (_, produced) in zip(
                        (1, -1),
                        ((negative, positive), (positive, negative)),
                    )
                    if bool(set(produced) & (demands - already_reached))
                ))
                reducing_orientations = _reducing_orientations(
                    positive, negative,
                )
                if new_demand and demand_orientations:
                    feedback_reason = "new_demanded_endpoint"
                    feedback_orientations = demand_orientations
                elif reducing_orientations:
                    feedback_reason = "strict_complexity_reduction"
                    feedback_orientations = reducing_orientations
                else:
                    feedback_reason = (
                        "report_only_no_well_founded_improvement"
                    )
                    feedback_orientations = ()
                relations[rid] = AmbiguityRelation(
                    rid, positive, negative, left_id, right_id,
                    classification, feedback_reason,
                    feedback_orientations,
                    tuple(sorted(set(contexts_for_pair),
                                 key=lambda row: row.sort_key)),
                )
            if stop:
                break
    abstract_frontier = frontier
    frontier = {
        "kind": "per_layer_exact_frontiers",
        "coordinate": coordinate_frontier,
        "abstract_parallel": abstract_frontier,
    } if coordinate_frontier is not None or abstract_frontier is not None else None

    relation_tuple = tuple(sorted(relations.values(), key=lambda row: row.relation_id))
    derivation_context_count = sum(len(row.contexts) for row in relation_tuple)
    duplicate_contexts = derivation_context_count - len(relation_tuple)
    _require(candidates <= MAX_AMBIGUITY_PAIRS
             and replays <= MAX_EXACT_AMBIGUITY_REPLAYS,
             "per-layer ambiguity quotas exceeded the frozen global caps")
    _require(derivation_context_count >= replays,
             "ambiguity derivation contexts do not cover exact item pairs")
    feedback_relations = tuple(
        row for row in relation_tuple
        if row.classification == "novel_in_scope_relation"
        and row.feedback_orientations
    )
    feedback_productions = []
    registry = _term_registry(grammar)
    for relation in feedback_relations:
        for orientation in relation.feedback_orientations:
            feedback_productions.append(
                _production_from_ambiguity(relation, orientation, registry)
            )

    # Exactly one unary feedback pass over the already retained applicable
    # chart.  It does not recursively consume states created in this pass.
    feedback_checks = 0
    new_states = {}
    feedback_frontier = None
    used_before_bridges = (
        chart.forward_generated_joins + chart.backward_generated_joins
        + chart.meet_checks + abstract.generated_parallel_joins
        + abstract.generated_sequential_joins
    )
    bridge_remaining = max(
        0, MAX_GENERATED_PRODUCTION_JOINS - used_before_bridges
    )
    forward_bridge = _coordinate_parallel_bridge(
        abstract, chart.forward_states, grammar,
        maximum_checks=bridge_remaining,
    )
    bridge_remaining -= forward_bridge["application_checks"]
    backward_bridge = _backward_parallel_bridge(
        abstract, chart.backward_states, maximum_checks=bridge_remaining,
    )
    remaining = max(
        0, bridge_remaining - backward_bridge["application_checks"]
    )
    feedback_index: dict[TermKey, list[GrammarProduction]] = defaultdict(list)
    for production in feedback_productions:
        for term in production.required_terms:
            feedback_index[term].append(production)
    existing_keys = {state.application_key for state in chart.forward_states}
    demand_production_ids = {
        production.production_id
        for relation in feedback_relations
        if relation.feedback_reason == "new_demanded_endpoint"
        for orientation in relation.feedback_orientations
        for production in (
            _production_from_ambiguity(relation, orientation, registry),
        )
    }
    demand_hits = set()
    first_demand_hit = None
    # Demand-producing feedback is the scientific query, so exhaust those
    # applications before generic reductions compete for the full key table.
    for state in chart.forward_states:
        candidate_productions = {
            production.production_id: production
            for term in state.terms
            for production in feedback_index.get(term, ())
            if production.production_id in demand_production_ids
        }
        for production in sorted(candidate_productions.values(),
                                 key=lambda row: row.production_id):
            if feedback_checks >= remaining:
                feedback_frontier = {
                    "reason": "shared_production_join_cap_demand_feedback",
                    "state_id": state.state_id,
                    "production_id": production.production_id,
                }
                break
            feedback_checks += 1
            result, _ = _apply_forward(state, production, grammar)
            if result is None:
                continue
            reached_now = set(result.terms) & demands
            if reached_now:
                demand_hits.update(reached_now)
                if first_demand_hit is None:
                    first_demand_hit = {
                        "state_id": state.state_id,
                        "production_id": production.production_id,
                        "result_state_id": result.state_id,
                        "demand_columns": sorted(
                            column for column, _ in reached_now
                        ),
                    }
        if feedback_frontier is not None:
            break
    demand_feedback_checks = feedback_checks
    if feedback_frontier is None:
        for state in chart.forward_states:
            candidate_productions = {
                production.production_id: production
                for term in state.terms
                for production in feedback_index.get(term, ())
                if production.production_id not in demand_production_ids
            }
            for production in sorted(candidate_productions.values(),
                                     key=lambda row: row.production_id):
                if feedback_checks >= remaining:
                    feedback_frontier = {
                        "reason": "shared_production_join_cap",
                        "state_id": state.state_id,
                        "production_id": production.production_id,
                    }
                    break
                feedback_checks += 1
                result, _ = _apply_forward(state, production, grammar)
                if (result is not None
                        and result.application_key not in existing_keys):
                    if (len(existing_keys) + len(new_states)
                            >= MAX_CHART_KEYS_PER_DIRECTION):
                        reaches_demand = bool(set(result.terms) & demands)
                        feedback_frontier = {
                            "reason": "shared_forward_application_key_cap",
                            "state_id": state.state_id,
                            "production_id": production.production_id,
                            "result_state_id": result.state_id,
                            "result_application_key_sha256": stable_digest(
                                result.application_key
                            ),
                            "result_reaches_demand": reaches_demand,
                        }
                        break
                    new_states.setdefault(result.application_key, result)
            if feedback_frontier is not None:
                break
    feedback_reached = len(demand_hits | {
        demand for state in new_states.values() for demand in demands
        if demand in set(state.terms)
    })
    return AmbiguityAtlas(
        relation_tuple, candidates, replays,
        tuple(sorted(candidate_counts.items())),
        tuple(sorted(replay_counts.items())), duplicate_contexts, frontier,
        len(feedback_productions), feedback_checks, demand_feedback_checks,
        len(new_states),
        feedback_reached, feedback_frontier, first_demand_hit,
    )


def ambiguity_report() -> dict[str, object]:
    report = compile_ambiguities().to_data(include_rows=False)
    report["ambiguity_sha256"] = stable_digest(report)
    return report


__all__ = [
    "AmbiguityAtlas", "AmbiguityContext", "AmbiguityRelation",
    "MAX_AMBIGUITY_PAIRS",
    "MAX_EXACT_AMBIGUITY_REPLAYS", "Plan15AmbiguityError",
    "ambiguity_report", "compile_ambiguities",
]
