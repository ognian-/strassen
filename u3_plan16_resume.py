#!/usr/bin/env python3
"""Deterministic ``G15+`` registry and exact Plan-15 feedback continuation.

The status/report metadata functions are producer-free unless their names
explicitly say ``compile`` or ``resume``.  The expensive builders are cached
and operate only on the frozen Plan-15 artifacts.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
from typing import Iterable, Mapping, Sequence

from plan14_records import add_sparse, negate_sparse
from plan16_records import (
    FeedbackCheckpoint,
    G15Production,
    LEGACY_FEEDBACK_NEXT_PRODUCTION_ID,
    LEGACY_FEEDBACK_NEXT_STATE_ID,
    LEGACY_FEEDBACK_PROCESSED_PAIRS,
    LegacyDemandHit,
    LogicalFeedbackLedger,
    ResumeBoundaryControl,
    TransitionCursor,
    TransitionReplayLedger,
)
from u3_anchor import fixed_anchor, spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_plan14_atoms import ExactPresentationTerm
from u3_plan15_ambiguity import AmbiguityRelation, compile_ambiguities
from u3_plan15_chart import (
    MAX_DERIVATION_DEPTH,
    MAX_JUNCTION_COMPONENTS,
    MAX_LIVE_JUNCTION_TERMS,
    MAX_MOLECULE_LEAVES,
    ChartState,
    _columns_distinct,
    _difference,
    _extend_chart_contexts,
    _junction_count,
    compile_charts,
)
from u3_plan15_grammar import (
    ExactGrammar,
    GrammarProduction,
    TermKey,
    actual_term_key,
    compile_grammar,
)


MAX_LEGACY_SUFFIX_TRANSITION_REPLAYS = 2_000_000
LEGACY_SOURCE_GUARD_PROBE_STRIDE = 100_003


class Plan16ResumeError(ValueError):
    """The learned registry or continuation schedule failed exact replay."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan16ResumeError(message)


def _term_data(term: TermKey) -> list[object]:
    return [term[0], [list(row) for row in term[1]]]


def _pair_digest_payload(pair: tuple[int, str, str]) -> list[object]:
    return [pair[0], pair[1], pair[2]]


def _literal_exact_source_complete(
    state: ChartState, production: GrammarProduction,
    *, live: set[TermKey] | None = None,
    required: set[TermKey] | None = None,
) -> bool:
    """Return the literal first-guard predicate of forward application."""

    live = set(state.terms) if live is None else live
    required = (set(production.required_terms)
                if required is None else required)
    return required <= live


@lru_cache(maxsize=1)
def _actual_factor_registry() -> Mapping[TermKey, object]:
    """Return one factor witness for every exact arrow operand."""

    output = {}
    for production in compile_grammar().productions:
        for term in production.terms:
            key = actual_term_key(term)
            old = output.setdefault(key, term)
            _require(old.factors == term.factors,
                     "one exact operand acquired unequal factor witnesses")
    return output


def _learned_grammar_production(
    relation: AmbiguityRelation, orientation: int,
    factor_registry: Mapping[TermKey, object],
) -> GrammarProduction:
    sides = relation.oriented_sides()
    required, produced = sides[0 if orientation == 1 else 1]
    terms = []
    for presentation_sign, values in ((-1, required), (1, produced)):
        for key in values:
            rank_one = factor_registry[key]
            terms.append(ExactPresentationTerm.from_factors(
                presentation_sign, key[0], rank_one.factors,
            ))
    terms = tuple(sorted(terms, key=lambda row: row.canonical_key))
    actual_required = tuple(sorted(
        (term.column_index, negate_sparse(term.signed_entries))
        for term in terms if term.presentation_sign == -1
    ))
    actual_produced = tuple(sorted(
        (term.column_index, term.signed_entries)
        for term in terms if term.presentation_sign == 1
    ))
    _require((actual_required, actual_produced) == (required, produced),
             "learned factor witnesses changed their oriented sides")
    production_id = stable_digest({
        "schema": "plan16_g15_learned_production_v1",
        "relation_id": relation.relation_id,
        "orientation": orientation,
        "required": [_term_data(row) for row in required],
        "produced": [_term_data(row) for row in produced],
    })
    return GrammarProduction(
        production_id, "targeted_zero_relation", terms, (), None, 0,
        (f"ambiguity:{relation.relation_id}:{orientation}",),
    )


def _legacy_feedback_production(
    relation: AmbiguityRelation, orientation: int,
    factor_registry: Mapping[TermKey, object],
) -> GrammarProduction:
    """Rebuild the exact Plan-15 feedback ID needed by its saved worklist."""

    production = _learned_grammar_production(
        relation, orientation, factor_registry,
    )
    legacy_id = stable_digest({
        "schema": "plan15_feedback_production_v1",
        "relation_id": relation.relation_id,
        "orientation": orientation,
    })
    return GrammarProduction(
        legacy_id, production.kind, production.terms,
        production.boundary_entries, production.goal_pair,
        production.molecule_leaf_count, production.provenance_ids,
    )


def _learned_orientations(
    relation: AmbiguityRelation,
) -> tuple[tuple[int, str, str], ...]:
    if relation.classification != "novel_in_scope_relation":
        return ()
    if relation.feedback_reason == "new_demanded_endpoint":
        return tuple(
            (orientation, "learned_demand", "demand_producing")
            for orientation in relation.feedback_orientations
        )
    if relation.feedback_reason == "strict_complexity_reduction":
        return tuple(
            (orientation, "learned_strict", "strict_decrease")
            for orientation in relation.feedback_orientations
        )
    _require(
        relation.feedback_reason == "report_only_no_well_founded_improvement"
        and not relation.feedback_orientations,
        "learned relation has an unknown orientation discipline",
    )
    return (
        (-1, "learned_report_only", "equal_complexity_bridge"),
        (1, "learned_report_only", "equal_complexity_bridge"),
    )


def _wrap_production(
    production: GrammarProduction, *, kind: str, priority_class: str,
    provenance_ids: Sequence[str] | None = None,
) -> G15Production:
    columns = tuple(sorted({
        column for column, _ in (
            production.required_terms + production.produced_terms
        )
    }))
    records = compile_columns()
    has_junction = any(
        spatial_class(records[column]) == "junction" for column in columns
    )
    provenances = tuple(sorted(set(
        provenance_ids if provenance_ids is not None
        else production.provenance_ids
    )))
    witness = GrammarProduction(
        production.production_id, production.kind, production.terms,
        production.boundary_entries, production.goal_pair,
        production.molecule_leaf_count, provenances,
    )
    return G15Production(
        witness.production_id, kind, priority_class,
        witness.required_terms, witness.produced_terms,
        witness.boundary_entries, witness.goal_pair,
        witness.molecule_leaf_count, columns, has_junction,
        provenances, witness,
    )


@dataclass(frozen=True, slots=True)
class G15Registry:
    productions: tuple[G15Production, ...]
    base_productions: tuple[G15Production, ...]
    learned_productions: tuple[G15Production, ...]
    demands: tuple[TermKey, ...]
    learned_orientation_population: tuple[tuple[str, int], ...]
    learned_pre_dedup_count: int
    learned_duplicate_count: int

    def __post_init__(self) -> None:
        _require(self.productions == tuple(sorted(
            self.productions, key=lambda row: row.production_id
        )) and len({row.production_id for row in self.productions})
        == len(self.productions),
                 "G15+ registry IDs are duplicated or unordered")
        _require(set(self.productions)
                 == set(self.base_productions) | set(self.learned_productions)
                 and not (set(self.base_productions)
                          & set(self.learned_productions)),
                 "G15+ base/learned partition is not disjoint and complete")
        _require(len(self.base_productions) == 29_682,
                 "G15+ registry omitted an inherited base production")
        _require(dict(self.learned_orientation_population) == {
            "learned_demand": 641,
            "learned_report_only": 6_876,
            "learned_strict": 2_727,
        },
                 "G15+ learned orientation population is incomplete")
        _require(self.demands == tuple(sorted(set(self.demands)))
                 and len(self.demands) == 96,
                 "G15+ demand set is not the exact 96-object set")
        _require(self.learned_pre_dedup_count == (
            len(self.learned_productions) + self.learned_duplicate_count
        ), "G15+ learned deduplication accounting is inconsistent")
        _require(self.learned_duplicate_count == 0
                 and len(self.learned_productions) == 10_244
                 and len(self.productions) == 39_926,
                 "G15+ learned oriented sides unexpectedly deduplicated")

    @property
    def by_id(self) -> dict[str, G15Production]:
        return {row.production_id: row for row in self.productions}

    @property
    def registry_sha256(self) -> str:
        return stable_digest(self.to_data(include_rows=False))

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        kinds = Counter(row.kind for row in self.productions)
        priorities = Counter(row.priority_class for row in self.productions)
        return {
            "kind": "plan16_g15_plus_registry",
            "status": "complete_frozen_registry",
            "production_count": len(self.productions),
            "base_production_count": len(self.base_productions),
            "learned_production_count": len(self.learned_productions),
            "learned_pre_dedup_count": self.learned_pre_dedup_count,
            "learned_duplicate_count": self.learned_duplicate_count,
            "production_kind_counts": dict(sorted(kinds.items())),
            "priority_class_counts": dict(sorted(priorities.items())),
            "learned_orientation_population": dict(
                self.learned_orientation_population
            ),
            "demand_count": len(self.demands),
            "production_set_sha256": stable_digest(
                [row.production_id for row in self.productions]
            ),
            "demand_set_sha256": stable_digest(self.demands),
            "rows": ([row.to_data(include_terms=True)
                      for row in self.productions] if include_rows else []),
        }


@lru_cache(maxsize=1)
def compile_g15_registry() -> G15Registry:
    grammar = compile_grammar()
    ambiguity = compile_ambiguities()
    factors = _actual_factor_registry()
    base = tuple(_wrap_production(
        row, kind="base", priority_class="base",
    ) for row in grammar.productions)

    grouped: dict[tuple[tuple[TermKey, ...], tuple[TermKey, ...]], list[
        tuple[GrammarProduction, str, str]
    ]] = defaultdict(list)
    population: Counter[str] = Counter()
    for relation in ambiguity.relations:
        for orientation, kind, priority in _learned_orientations(relation):
            population[kind] += 1
            production = _learned_grammar_production(
                relation, orientation, factors,
            )
            grouped[(production.required_terms,
                     production.produced_terms)].append(
                (production, kind, priority)
            )

    learned = []
    priority_rank = {
        "demand_producing": 0,
        "strict_decrease": 1,
        "equal_complexity_bridge": 2,
    }
    kind_for_priority = {
        "demand_producing": "learned_demand",
        "strict_decrease": "learned_strict",
        "equal_complexity_bridge": "learned_report_only",
    }
    for sides, rows in sorted(grouped.items(), key=repr):
        primary = min(rows, key=lambda row: (
            priority_rank[row[2]], row[0].production_id
        ))
        provenance = tuple(sorted({
            value for production, _, _ in rows
            for value in production.provenance_ids
        }))
        # The deterministic grouped ID binds exact sides and all provenance.
        production_id = stable_digest({
            "schema": "plan16_g15_grouped_production_v1",
            "required": [_term_data(row) for row in sides[0]],
            "produced": [_term_data(row) for row in sides[1]],
            "provenance_ids": list(provenance),
        })
        source = primary[0]
        witness = GrammarProduction(
            production_id, source.kind, source.terms,
            source.boundary_entries, source.goal_pair,
            source.molecule_leaf_count, provenance,
        )
        learned.append(_wrap_production(
            witness, kind=kind_for_priority[primary[2]],
            priority_class=primary[2], provenance_ids=provenance,
        ))
    learned_tuple = tuple(sorted(learned, key=lambda row: row.production_id))
    production_tuple = tuple(sorted(base + learned_tuple,
                                    key=lambda row: row.production_id))
    _require(len({row.production_id for row in production_tuple})
             == len(production_tuple),
             "G15+ learned production ID collided with a base ID")
    return G15Registry(
        production_tuple,
        tuple(sorted(base, key=lambda row: row.production_id)),
        learned_tuple,
        grammar.demanded_terms,
        tuple(sorted(population.items())),
        sum(population.values()),
        sum(population.values()) - len(learned_tuple),
    )


@lru_cache(maxsize=1)
def _legacy_demand_productions() -> tuple[GrammarProduction, ...]:
    grammar = compile_grammar()
    factors = _actual_factor_registry()
    output = []
    for relation in compile_ambiguities().relations:
        if (relation.classification != "novel_in_scope_relation"
                or relation.feedback_reason != "new_demanded_endpoint"):
            continue
        for orientation in relation.feedback_orientations:
            output.append(_legacy_feedback_production(
                relation, orientation, factors,
            ))
    return tuple(sorted(output, key=lambda row: row.production_id))


def _legacy_worklist(
    state_id_pairs: Sequence[tuple[str, ChartState]],
    productions: Sequence[GrammarProduction],
) -> Iterable[tuple[int, str, str]]:
    by_required: dict[TermKey, list[GrammarProduction]] = defaultdict(list)
    for production in productions:
        for term in production.required_terms:
            by_required[term].append(production)
    ordinal = 0
    for state_id, state in state_id_pairs:
        candidates = {
            production.production_id: production
            for term in state.terms
            for production in by_required.get(term, ())
        }
        for production in sorted(candidates.values(),
                                 key=lambda row: row.production_id):
            yield ordinal, state_id, production.production_id
            ordinal += 1


def _digest_row(hasher, row: object) -> None:
    payload = json.dumps(row, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=True).encode("ascii")
    hasher.update(len(payload).to_bytes(8, "big"))
    hasher.update(payload)


def _component_count_extended(
    derivation: Sequence[str], interfaces: Mapping[
        str, tuple[frozenset[TermKey], bool]
    ],
) -> int:
    rows = []
    for production_id in derivation:
        _require(production_id in interfaces,
                 "extended derivation names an absent production")
        rows.append(interfaces[production_id])
    if not rows:
        return 0
    parent = list(range(len(rows)))

    def find(index: int) -> int:
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    for left in range(len(rows)):
        for right in range(left):
            if rows[left][0] & rows[right][0]:
                a, b = find(left), find(right)
                if a != b:
                    parent[a] = b
    return len({find(index) for index, (_, junction) in enumerate(rows)
                if junction})


def extended_interface_registry(
    registry: G15Registry | None = None,
) -> dict[str, tuple[frozenset[TermKey], bool]]:
    registry = compile_g15_registry() if registry is None else registry
    return {
        row.production_id: (
            frozenset(row.required_terms + row.produced_terms),
            row.has_junction,
        ) for row in registry.productions
    }


def legacy_feedback_production_aliases(
    registry: G15Registry | None = None,
) -> tuple[
    Mapping[str, GrammarProduction], Mapping[str, tuple[str, ...]],
]:
    """Bind every legacy feedback ID to all exact G15+ side aliases."""

    registry = compile_g15_registry() if registry is None else registry
    by_sides: dict[
        tuple[tuple[TermKey, ...], tuple[TermKey, ...]], list[str]
    ] = defaultdict(list)
    for production in registry.productions:
        by_sides[(production.required_terms,
                  production.produced_terms)].append(
            production.production_id
        )
    legacy = {
        production.production_id: production
        for production in _legacy_demand_productions()
    }
    aliases = {
        production_id: tuple(sorted(by_sides[
            (production.required_terms, production.produced_terms)
        ]))
        for production_id, production in legacy.items()
    }
    _require(
        all(aliases.values()),
        "legacy feedback production lacks an exact G15+ side alias",
    )
    return legacy, aliases


def apply_g15_forward(
    state: ChartState, production: G15Production | GrammarProduction,
    grammar: ExactGrammar | None = None, *,
    interface_registry: Mapping[
        str, tuple[frozenset[TermKey], bool]
    ] | None = None,
) -> tuple[ChartState | None, str]:
    """Apply one base or learned arrow with full Plan-15 coordinate guards."""

    grammar = compile_grammar() if grammar is None else grammar
    gp = (production.grammar_production
          if isinstance(production, G15Production) else production)
    live = set(state.terms)
    required = set(gp.required_terms)
    if not _literal_exact_source_complete(
        state, gp, live=live, required=required,
    ):
        return None, "required_exact_source_absent"
    production_columns = {
        column for column, _ in (gp.required_terms + gp.produced_terms)
    }
    if any(column in set(fixed_anchor().indices) for column, _ in required):
        return None, "fixed_anchor_source_forbidden"
    pairs = state.goal_pairs
    if gp.goal_pair is not None:
        old_goals = {goal for pair in pairs for goal in pair}
        if set(gp.goal_pair) & old_goals:
            return None, "residual_goal_overlap"
        pairs = tuple(sorted(pairs + (gp.goal_pair,)))
    if len(pairs) > MAX_MOLECULE_LEAVES:
        return None, "molecule_leaf_cap"
    remaining = live - required
    remaining_columns = {column for column, _ in remaining}
    produced = set(gp.produced_terms)
    if len(produced) != len(gp.produced_terms):
        return None, "duplicate_exact_target"
    if any(column in remaining_columns for column, _ in produced):
        return None, "target_column_collision"
    terms = tuple(sorted(remaining | produced))
    if not _columns_distinct(terms):
        return None, "target_support_collision"
    if 26 - len(terms) > 3:
        return None, "deficit_cap"
    if _junction_count(terms) > MAX_LIVE_JUNCTION_TERMS:
        return None, "junction_interface_cap"
    # A ChartState retains alternative derivations of one application key.
    # Extend exactly the parent witnesses that remain inside the declared
    # depth bound.  A longer co-retained witness is not allowed to poison a
    # valid shorter continuation (and must not make the record constructor
    # fail merely because its child would have depth five).
    parent_contexts = tuple(
        context for context in state.derivation_contexts
        if len(context) < MAX_DERIVATION_DEPTH
    )
    if not parent_contexts:
        return None, "depth_cap"
    contexts = tuple(sorted(
        {context + (gp.production_id,) for context in parent_contexts},
        key=lambda row: (len(row), row),
    ))
    primary = contexts[0]
    interfaces = (extended_interface_registry()
                  if interface_registry is None else interface_registry)
    _require(all(production_id in interfaces
                 for context in contexts for production_id in context),
             "extended derivation names an absent production")
    by_component: dict[int, list[tuple[str, ...]]] = defaultdict(list)
    for context in contexts:
        by_component[_component_count_extended(
            context, interfaces,
        )].append(context)
    # Component count belongs to the application key.  Consequently one
    # call cannot silently choose between two valid child keys.  The current
    # inherited domain is expected to make this signature unique; a future
    # counterexample must be split by the caller rather than losing one
    # context here.
    _require(
        len(by_component) == 1,
        "extended child contexts have a component-signature divergence",
    )
    component_count = next(iter(by_component))
    if component_count > MAX_JUNCTION_COMPONENTS:
        return None, "junction_component_cap"
    contexts = tuple(sorted(
        by_component[component_count], key=lambda row: (len(row), row),
    ))
    primary = contexts[0]
    boundary = add_sparse(state.boundary_entries, gp.boundary_entries)
    if _difference(terms, grammar.root_terms) != boundary:
        return None, "literal_forward_boundary_mismatch"
    resources = tuple(sorted(set(state.resource_columns) | production_columns))
    # ChartState validates every generic invariant.  Its base-only context
    # checks intentionally skip unknown learned IDs; replay those explicitly
    # against the complete extended registry before construction.
    replayed_resources = {
        tuple(sorted({
            column for production_id in context
            for column, _ in interfaces[production_id][0]
        })) for context in contexts
    }
    _require(replayed_resources == {resources},
             "extended chart resource history does not replay")
    result = ChartState(
        "forward", terms, boundary, pairs, len(pairs), len(primary), primary,
        component_count, None, False, contexts, resources,
    )
    _require(result.application_key[0] == "forward",
             "extended chart state construction failed")
    return result, "applied"


@dataclass(frozen=True, slots=True)
class FeedbackResumeCampaign:
    registry: G15Registry
    checkpoint: FeedbackCheckpoint
    control: ResumeBoundaryControl
    logical: LogicalFeedbackLedger
    transitions: TransitionReplayLedger

    def __post_init__(self) -> None:
        checkpoint_pair = (
            self.checkpoint.next_ordinal,
            self.checkpoint.next_state_id,
            self.checkpoint.next_production_id,
        )
        _require(
            checkpoint_pair[1:] == (
                self.control.state_id, self.control.production_id,
            ) and self.control.application_count == 1,
            "resume-boundary control is not the one inclusive checkpoint",
        )
        _require(
            self.transitions.agenda_count
            == self.logical.suffix_source_complete_count,
            "dense transition agenda disagrees with the logical I ledger",
        )
        if self.transitions.replayed_count:
            _require(
                self.transitions.first_replayed_pair
                == self.logical.first_source_complete_pair,
                "dense transition replay did not start at the first I row",
            )
        elif self.transitions.cursor is not None:
            cursor_pair = (
                self.transitions.cursor.legacy_ordinal,
                self.transitions.cursor.state_id,
                self.transitions.cursor.production_id,
            )
            _require(
                cursor_pair == self.logical.first_source_complete_pair,
                "zero-length dense replay cursor is not the first I row",
            )
        if self.transitions.cursor is not None:
            cursor_pair = (
                self.transitions.cursor.legacy_ordinal,
                self.transitions.cursor.state_id,
                self.transitions.cursor.production_id,
            )
            _require(
                self.transitions.last_replayed_pair is None
                or cursor_pair[0] > self.transitions.last_replayed_pair[0],
                "dense transition cursor does not follow its retained prefix",
            )
        elif self.transitions.agenda_count:
            _require(
                self.transitions.last_replayed_pair
                == self.logical.last_source_complete_pair,
                "complete dense replay did not end at the last I row",
            )
        _require(
            (self.control.source_complete
             and self.control.dense_source_complete_ordinal == 0
             and self.logical.first_source_complete_pair == checkpoint_pair)
            or (not self.control.source_complete
                and self.control.dense_source_complete_ordinal is None
                and self.logical.first_source_absent_pair == checkpoint_pair),
            "resume control leaked into or disagrees with dense I accounting",
        )

    @property
    def complete(self) -> bool:
        return self.transitions.complete

    def to_data(self) -> dict[str, object]:
        return {
            "kind": "plan16_feedback_resume_campaign",
            "status": "complete" if self.complete else "unknown_frontier",
            "registry_sha256": self.registry.registry_sha256,
            "checkpoint": self.checkpoint.to_data(),
            "resume_boundary_control": self.control.to_data(),
            "logical_ledger": self.logical.to_data(),
            "transition_ledger": self.transitions.to_data(),
            "generic_strict_reduction_lane_started": False,
        }


@lru_cache(maxsize=1)
def compile_resume_campaign(
    replay_cap: int = MAX_LEGACY_SUFFIX_TRANSITION_REPLAYS,
) -> FeedbackResumeCampaign:
    _require(type(replay_cap) is int and replay_cap >= 0,
             "transition replay cap is invalid")
    registry = compile_g15_registry()
    grammar = compile_grammar()
    ambiguity = compile_ambiguities()
    chart = compile_charts()
    state_id_pairs = tuple(sorted(
        ((row.state_id, row) for row in chart.forward_states),
        key=lambda pair: pair[0],
    ))
    state_by_id = dict(state_id_pairs)
    legacy_productions = _legacy_demand_productions()
    production_by_id = {row.production_id: row for row in legacy_productions}
    postings: dict[TermKey, set[str]] = defaultdict(set)
    for state_id, state in state_id_pairs:
        for term in state.terms:
            postings[term].add(state_id)
    source_complete_ids = {}
    for production in legacy_productions:
        required_postings = [postings.get(term, set())
                             for term in production.required_terms]
        source_complete_ids[production.production_id] = (
            set.intersection(*required_postings)
            if required_postings else set()
        )

    full_hasher = hashlib.sha256()
    prefix_hasher = hashlib.sha256()
    suffix_hasher = hashlib.sha256()
    agenda_hasher = hashlib.sha256()
    classification_hasher = hashlib.sha256()
    total_count = suffix_count = source_absent = 0
    retained_source_complete: list[tuple[int, str, str]] = []
    source_complete_count = 0
    next_pair = None
    first_source_absent = last_source_absent = None
    first_source_complete = last_source_complete = None
    control_dense_source_complete_ordinal = None
    guard_probe_rows: dict[tuple[int, str, str], bool] = {}
    for row in _legacy_worklist(state_id_pairs, legacy_productions):
        payload = _pair_digest_payload(row)
        _digest_row(full_hasher, payload)
        total_count += 1
        if row[0] < LEGACY_FEEDBACK_PROCESSED_PAIRS:
            _digest_row(prefix_hasher, payload)
            continue
        if next_pair is None:
            next_pair = row
        suffix_count += 1
        _digest_row(suffix_hasher, payload)
        indexed_source_complete = row[1] in source_complete_ids[row[2]]
        _digest_row(
            classification_hasher,
            payload + [indexed_source_complete],
        )
        if ((row[0] - LEGACY_FEEDBACK_PROCESSED_PAIRS)
                % LEGACY_SOURCE_GUARD_PROBE_STRIDE == 0):
            guard_probe_rows[row] = indexed_source_complete
        if indexed_source_complete:
            dense_ordinal = source_complete_count
            source_complete_count += 1
            if first_source_complete is None:
                first_source_complete = row
                guard_probe_rows[row] = True
            last_source_complete = row
            if row == (
                LEGACY_FEEDBACK_PROCESSED_PAIRS,
                LEGACY_FEEDBACK_NEXT_STATE_ID,
                LEGACY_FEEDBACK_NEXT_PRODUCTION_ID,
            ):
                control_dense_source_complete_ordinal = dense_ordinal
            if len(retained_source_complete) <= replay_cap:
                retained_source_complete.append(row)
            _digest_row(agenda_hasher, payload)
        else:
            source_absent += 1
            if first_source_absent is None:
                first_source_absent = row
                guard_probe_rows[row] = False
            last_source_absent = row
    if last_source_absent is not None:
        guard_probe_rows[last_source_absent] = False
    if last_source_complete is not None:
        guard_probe_rows[last_source_complete] = True
    _require(next_pair == (
        LEGACY_FEEDBACK_PROCESSED_PAIRS,
        LEGACY_FEEDBACK_NEXT_STATE_ID,
        LEGACY_FEEDBACK_NEXT_PRODUCTION_ID,
    ), "legacy feedback cursor did not reconstruct exactly")
    ambiguity_data = ambiguity.to_data(include_rows=False)
    chart_data = chart.to_data(include_samples=False)
    checkpoint = FeedbackCheckpoint(
        "plan15_state_then_demand_feedback_production_v1",
        "inclusive_first_unvisited_zero_based",
        chart_data["forward_application_state_set_sha256"],
        chart_data["forward_derivation_provenance_sha256"],
        ambiguity_data["relation_set_sha256"],
        ambiguity_data["relation_context_set_sha256"],
        stable_digest([row.production_id for row in legacy_productions]),
        full_hasher.hexdigest(), prefix_hasher.hexdigest(),
        LEGACY_FEEDBACK_PROCESSED_PAIRS,
        LEGACY_FEEDBACK_PROCESSED_PAIRS,
        LEGACY_FEEDBACK_NEXT_STATE_ID,
        LEGACY_FEEDBACK_NEXT_PRODUCTION_ID,
    )

    demands = set(registry.demands)
    interfaces = extended_interface_registry(registry)
    # Add legacy IDs as aliases of their exact learned interfaces.  They are
    # needed only to reproduce the old continuation, not inserted into G15+.
    records = compile_columns()
    for production in legacy_productions:
        endpoints = frozenset(
            production.required_terms + production.produced_terms
        )
        interfaces[production.production_id] = (
            endpoints,
            any(spatial_class(records[column]) == "junction"
                for column, _ in endpoints),
        )
    control_state = state_by_id[next_pair[1]]
    control_production = production_by_id[next_pair[2]]
    control_complete = set(control_production.required_terms) <= set(
        control_state.terms
    )
    _require(
        control_complete
        == (control_state.state_id
            in source_complete_ids[control_production.production_id]),
        "resume control posting classification changed its literal guard",
    )
    control_result, control_reason = apply_g15_forward(
        control_state, control_production, grammar,
        interface_registry=interfaces,
    )
    control_reached = tuple(sorted({
        column for column, entries in (() if control_result is None
                                       else control_result.terms)
        if (column, entries) in demands
    }))
    control = ResumeBoundaryControl(
        state_id=control_state.state_id,
        production_id=control_production.production_id,
        source_complete=control_complete,
        application_count=1,
        dense_source_complete_ordinal=(
            control_dense_source_complete_ordinal
        ),
        transition_reason=control_reason,
        result_state_id=(
            None if control_result is None else control_result.state_id
        ),
        reached_demand_columns=control_reached,
    )

    probes = tuple(sorted(
        ((ordinal, state_id, production_id, disposition)
         for (ordinal, state_id, production_id), disposition
         in guard_probe_rows.items()),
        key=lambda row: row[:3],
    ))
    # The postings intersection and the literal first guard are deliberately
    # independent routes.  Audit a deterministic spread plus both endpoints
    # of each nonempty U/I class before accepting bulk classification.
    for _, state_id, production_id, disposition in probes:
        literal = _literal_exact_source_complete(
            state_by_id[state_id], production_by_id[production_id],
        )
        _require(
            literal == disposition,
            "source posting classification disagrees with the literal first guard",
        )

    logical = LogicalFeedbackLedger(
        total_pair_count=total_count,
        processed_prefix_count=LEGACY_FEEDBACK_PROCESSED_PAIRS,
        suffix_pair_count=suffix_count,
        suffix_source_absent_count=source_absent,
        suffix_source_complete_count=source_complete_count,
        full_worklist_sha256=full_hasher.hexdigest(),
        suffix_sha256=suffix_hasher.hexdigest(),
        source_complete_agenda_sha256=agenda_hasher.hexdigest(),
        source_classification_sha256=classification_hasher.hexdigest(),
        first_source_absent_pair=first_source_absent,
        last_source_absent_pair=last_source_absent,
        first_source_complete_pair=first_source_complete,
        last_source_complete_pair=last_source_complete,
        source_guard_probes=probes,
    )

    rejections: Counter[str] = Counter()
    result_state_ids: set[str] = set()
    reached_demands = set()
    demand_hits: list[LegacyDemandHit] = []
    replayed_rows = retained_source_complete[:replay_cap]
    replay_hasher = hashlib.sha256()
    for _, row in enumerate(replayed_rows):
        _digest_row(replay_hasher, _pair_digest_payload(row))
        state = state_by_id[row[1]]
        production = production_by_id[row[2]]
        if row == next_pair:
            # The inclusive checkpoint pair was already applied exactly once
            # as the explicit boundary control.  Reuse that literal result if
            # it is also the first dense-I row; do not execute it twice.
            result, reason = control_result, control_reason
        else:
            result, reason = apply_g15_forward(
                state, production, grammar, interface_registry=interfaces,
            )
        if result is None:
            _require(reason != "required_exact_source_absent",
                     "source-complete transition failed its first guard")
            rejections[reason] += 1
            continue
        # A state ID binds the complete application key, so retaining the ID
        # is sufficient for exact distinct-result accounting and avoids
        # pinning every (potentially large) ChartState in memory.
        result_state_ids.add(result.state_id)
        reached_now = set(result.terms) & demands
        if reached_now:
            reached_demands.update(reached_now)
            demand_hits.append(LegacyDemandHit(
                row[0], row[1], row[2], result.state_id,
                tuple(sorted(reached_now)),
            ))
    cursor = None
    if len(replayed_rows) < source_complete_count:
        row = retained_source_complete[len(replayed_rows)]
        cursor = TransitionCursor(
            "inclusive_first_unvisited_zero_based", len(replayed_rows),
            len(replayed_rows), row[0], row[1], row[2],
        )
    demand_hits_tuple = tuple(sorted(
        demand_hits, key=lambda witness: witness.ordering_key,
    ))
    transitions = TransitionReplayLedger(
        replay_cap=replay_cap,
        agenda_count=source_complete_count,
        replayed_count=len(replayed_rows),
        rejection_histogram=tuple(sorted(rejections.items())),
        result_count=len(replayed_rows) - sum(rejections.values()),
        distinct_result_count=len(result_state_ids),
        reached_demand_count=len(reached_demands),
        first_demand_hit=(
            None if not demand_hits_tuple
            else demand_hits_tuple[0].to_data()
        ),
        demand_hits=demand_hits_tuple,
        demand_hit_set_sha256=stable_digest([
            row.to_data() for row in demand_hits_tuple
        ]),
        cursor=cursor,
        first_replayed_pair=(replayed_rows[0] if replayed_rows else None),
        last_replayed_pair=(replayed_rows[-1] if replayed_rows else None),
        replay_prefix_sha256=replay_hasher.hexdigest(),
        result_set_sha256=stable_digest(sorted(result_state_ids)),
    )
    return FeedbackResumeCampaign(
        registry, checkpoint, control, logical, transitions,
    )


def g15_registry_status() -> dict[str, object]:
    """Producer-free status surface used by the Plan-16 coordinator."""

    return {
        "kind": "plan16_g15_registry_status",
        "status": (
            "compiled" if compile_g15_registry.cache_info().currsize
            else "producer_not_started"
        ),
        "producer_started": bool(compile_g15_registry.cache_info().currsize),
        "expected_base_production_count": 29_682,
        "expected_learned_pre_dedup_count": 10_244,
        "transition_replay_cap": MAX_LEGACY_SUFFIX_TRANSITION_REPLAYS,
    }


def g15_registry_report() -> dict[str, object]:
    report = compile_g15_registry().to_data(include_rows=False)
    report["registry_sha256"] = stable_digest(report)
    return report


def resume_report() -> dict[str, object]:
    report = compile_resume_campaign().to_data()
    report["resume_sha256"] = stable_digest(report)
    return report


def resume_measurements() -> dict[str, object]:
    """Compact measured populations for coordinators and outcome reports."""

    campaign = compile_resume_campaign()
    return {
        "registry_production_count": len(campaign.registry.productions),
        "learned_production_count": len(campaign.registry.learned_productions),
        "learned_orientation_population": dict(
            campaign.registry.learned_orientation_population
        ),
        "logical_pair_count": campaign.logical.total_pair_count,
        "logical_suffix_pair_count": campaign.logical.suffix_pair_count,
        "suffix_source_absent_count": (
            campaign.logical.suffix_source_absent_count
        ),
        "suffix_source_complete_count": (
            campaign.logical.suffix_source_complete_count
        ),
        "transition_replayed_count": campaign.transitions.replayed_count,
        "transition_result_count": campaign.transitions.result_count,
        "transition_distinct_result_count": (
            campaign.transitions.distinct_result_count
        ),
        "transition_reached_demand_count": (
            campaign.transitions.reached_demand_count
        ),
        "transition_demand_hit_witness_count": len(
            campaign.transitions.demand_hits
        ),
        "transition_demand_hit_set_sha256": (
            campaign.transitions.demand_hit_set_sha256
        ),
        "transition_cursor": (
            None if campaign.transitions.cursor is None
            else campaign.transitions.cursor.to_data()
        ),
        "registry_sha256": campaign.registry.registry_sha256,
        "resume_sha256": stable_digest(campaign.to_data()),
    }


__all__ = [
    "FeedbackResumeCampaign", "G15Registry",
    "LEGACY_SOURCE_GUARD_PROBE_STRIDE",
    "MAX_LEGACY_SUFFIX_TRANSITION_REPLAYS", "Plan16ResumeError",
    "apply_g15_forward", "compile_g15_registry", "compile_resume_campaign",
    "extended_interface_registry", "g15_registry_report",
    "legacy_feedback_production_aliases",
    "g15_registry_status", "resume_measurements", "resume_report",
]
