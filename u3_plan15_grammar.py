#!/usr/bin/env python3
"""Exact demand grammar and conservative bounded endpoint fixed point.

This layer does not parse support words.  It compiles exact oriented
presentations into a term hypergraph and computes a conservative depth-four
forward/backward closure.  If a demanded endpoint is absent even from this
over-approximation, no exact chart using the same production alphabet can
create it.  A positive reachability result is only permission to run the
context-sensitive chart.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Sequence

from plan14_records import SparseEntries, add_sparse, negate_sparse
from plan15_records import relation_key
from u3_anchor import fixed_anchor, spatial_class
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_plan14_atoms import ExactPresentationTerm, compile_atom_shell
from u3_plan15_signing import (
    compile_targeted_signings,
    regenerated_junction_transports,
)


MAX_FIXED_POINT_DEPTH = 4
TermKey = tuple[int, SparseEntries]


class Plan15GrammarError(ValueError):
    """The exact production alphabet or bounded closure is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan15GrammarError(message)


def actual_term_key(term: ExactPresentationTerm) -> TermKey:
    """Return the unsigned tensor operand on one side of an arrow.

    ``presentation_sign`` chooses source versus target in ``target-source``;
    it is not the coefficient of a live decomposition slot.  Canonical
    positive-leading factors therefore identify the operand on either side.
    Literal fixture slots use :func:`literal_term_key` instead.
    """

    entries = (term.signed_entries if term.presentation_sign == 1
               else negate_sparse(term.signed_entries))
    return term.column_index, entries


def literal_term_key(term: ExactPresentationTerm) -> TermKey:
    """Return the signed tensor contribution of a literal decomposition slot."""

    return term.column_index, term.signed_entries


def _presentation_sides(
    terms: Sequence[ExactPresentationTerm],
) -> tuple[tuple[TermKey, ...], tuple[TermKey, ...]]:
    required = tuple(sorted(actual_term_key(term) for term in terms
                            if term.presentation_sign == -1))
    produced = tuple(sorted(actual_term_key(term) for term in terms
                            if term.presentation_sign == 1))
    _require(required and produced,
             "grammar production must have nonempty source and target")
    return required, produced


@dataclass(frozen=True, slots=True)
class GrammarProduction:
    production_id: str
    kind: str
    terms: tuple[ExactPresentationTerm, ...]
    boundary_entries: SparseEntries
    goal_pair: tuple[int, int] | None
    molecule_leaf_count: int
    provenance_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        _require(type(self.production_id) is str
                 and len(self.production_id) == 64,
                 "grammar production ID is malformed")
        _require(self.kind in {
            "primitive_open", "plan14_open_variant", "junction_transport",
            "targeted_zero_relation",
        }, "grammar production has an unknown kind")
        _require(type(self.terms) is tuple and self.terms
                 and self.terms == tuple(sorted(
                     self.terms, key=lambda row: row.canonical_key,
                 )), "grammar production terms are not canonical")
        _require(add_sparse(*(term.signed_entries for term in self.terms))
                 == self.boundary_entries,
                 "grammar production does not replay its boundary")
        _presentation_sides(self.terms)
        _require((self.goal_pair is None and self.molecule_leaf_count == 0)
                 or (type(self.goal_pair) is tuple and len(self.goal_pair) == 2
                     and self.goal_pair[0] < self.goal_pair[1]
                     and self.molecule_leaf_count == 1),
                 "grammar goal/leaf binding is malformed")
        _require(type(self.provenance_ids) is tuple and self.provenance_ids,
                 "grammar production lacks provenance")

    @property
    def required_terms(self) -> tuple[TermKey, ...]:
        return _presentation_sides(self.terms)[0]

    @property
    def produced_terms(self) -> tuple[TermKey, ...]:
        return _presentation_sides(self.terms)[1]

    @property
    def source_cost(self) -> int:
        return len(self.required_terms)

    @property
    def target_cost(self) -> int:
        return len(self.produced_terms)

    @property
    def deficit(self) -> int:
        return self.source_cost - self.target_cost

    def to_data(self, *, include_terms: bool = False) -> dict[str, object]:
        return {
            "production_id": self.production_id,
            "kind": self.kind,
            "goal_pair": (None if self.goal_pair is None
                          else list(self.goal_pair)),
            "molecule_leaf_count": self.molecule_leaf_count,
            "source_cost": self.source_cost,
            "target_cost": self.target_cost,
            "deficit": self.deficit,
            "required_columns": [row[0] for row in self.required_terms],
            "produced_columns": [row[0] for row in self.produced_terms],
            "boundary_entries": [list(row) for row in self.boundary_entries],
            "provenance_ids": list(self.provenance_ids),
            "terms": ([term.to_data() for term in self.terms]
                      if include_terms else []),
        }


def _production_id(
    kind: str, terms: Sequence[ExactPresentationTerm],
    boundary: SparseEntries, goal_pair: tuple[int, int] | None,
) -> str:
    return stable_digest({
        "schema": "plan15_exact_grammar_production_v1",
        "kind": kind,
        "goal_pair": None if goal_pair is None else list(goal_pair),
        "terms": [[list(row) for row in entries]
                  for entries in relation_key(terms)],
        "boundary": [list(row) for row in boundary],
    })


def _reverse_terms(
    terms: Sequence[ExactPresentationTerm],
) -> tuple[ExactPresentationTerm, ...]:
    return tuple(sorted((
        term.with_presentation_sign(-term.presentation_sign) for term in terms
    ), key=lambda row: row.canonical_key))


@dataclass(frozen=True, slots=True)
class ExactGrammar:
    productions: tuple[GrammarProduction, ...]
    relevant_production_ids: tuple[str, ...]
    root_terms: tuple[TermKey, ...]
    demanded_terms: tuple[TermKey, ...]
    forward_layers: tuple[tuple[TermKey, ...], ...]
    backward_layers: tuple[tuple[TermKey, ...], ...]
    structurally_reachable_demands: tuple[TermKey, ...]

    @property
    def relevant_productions(self) -> tuple[GrammarProduction, ...]:
        selected = set(self.relevant_production_ids)
        return tuple(row for row in self.productions
                     if row.production_id in selected)

    @property
    def grammar_sha256(self) -> str:
        return stable_digest(self.to_data(include_rows=False))

    def to_data(self, *, include_rows: bool = False) -> dict[str, object]:
        kinds = Counter(row.kind for row in self.productions)
        relevant_kinds = Counter(row.kind for row in self.relevant_productions)
        demand_count = len(self.demanded_terms)
        reached = len(self.structurally_reachable_demands)
        return {
            "kind": "plan15_exact_demand_grammar",
            "status": "complete_bounded_fixed_point",
            "maximum_fixed_point_depth": MAX_FIXED_POINT_DEPTH,
            "production_count": len(self.productions),
            "production_kind_counts": dict(sorted(kinds.items())),
            "relevant_production_count": len(self.relevant_productions),
            "relevant_production_kind_counts": dict(sorted(
                relevant_kinds.items()
            )),
            "root_exact_term_count": len(self.root_terms),
            "root_negative_term_count": sum(
                next(iter(entries))[1] < 0
                for _, entries in self.root_terms
            ),
            "mutable_root_terms_positive_canonical": all(
                next(iter(entries))[1] > 0
                for column, entries in self.root_terms
                if column not in set(fixed_anchor().indices)
            ),
            "demanded_exact_term_count": demand_count,
            "forward_new_term_counts": [len(layer)
                                        for layer in self.forward_layers],
            "backward_new_term_counts": [len(layer)
                                         for layer in self.backward_layers],
            "structurally_reachable_demand_count": reached,
            "structurally_unreachable_demand_count": demand_count - reached,
            "all_demands_structurally_unreachable": reached == 0,
            "early_stop_authority": (
                "complete_bounded_production_closed_endpoint_fixed_point"
                if reached == 0 else "context_sensitive_chart_required"
            ),
            "bulk_plan14_pair_graph_loaded": False,
            "support_only_production_used": False,
            "chart_applicability_claimed": False,
            "production_set_sha256": stable_digest(
                [row.production_id for row in self.productions]
            ),
            "relevant_production_set_sha256": stable_digest(
                list(self.relevant_production_ids)
            ),
            "root_term_set_sha256": stable_digest(self.root_terms),
            "demanded_term_set_sha256": stable_digest(self.demanded_terms),
            "productions": ([row.to_data() for row in self.productions]
                            if include_rows else []),
        }


def _root_terms() -> tuple[TermKey, ...]:
    from plan6_fixtures import block26_u3_fixture

    fixture = block26_u3_fixture()
    output = tuple(sorted(literal_term_key(
        ExactPresentationTerm.from_factors(1, column, term.factors)
    ) for column, term in zip(fixture.indices, fixture.decomposition.terms)))
    _require(len(output) == len(set(output)) == 26,
             "coordinate block does not have 26 distinct exact terms")
    literal_sum = add_sparse(*(entries for _, entries in output))
    from plan14_records import flatten_tensor_entries

    expected = flatten_tensor_entries(fixture.decomposition.expand())
    _require(literal_sum == expected and len(literal_sum) == 27
             and all(coefficient == 1 for _, coefficient in literal_sum),
             "coordinate root lost a literal fixture coefficient")
    anchor = set(fixed_anchor().indices)
    negative = {
        column for column, entries in output
        if next(iter(entries))[1] < 0
    }
    _require(negative == {8_606, 18_414, 22_684}
             and negative <= anchor
             and all(next(iter(entries))[1] > 0
                     for column, entries in output if column not in anchor),
             "mutable coordinate-root slots are not positive canonical tensors")
    return output


@lru_cache(maxsize=1)
def compile_grammar() -> ExactGrammar:
    shell = compile_atom_shell()
    targeted = compile_targeted_signings()
    transports = regenerated_junction_transports()
    candidates: list[GrammarProduction] = []

    for node in shell.all_nodes:
        kind = ("primitive_open" if node.origin == "primitive"
                else "plan14_open_variant")
        pid = _production_id(kind, node.terms, node.boundary_entries,
                             node.goal_pair)
        candidates.append(GrammarProduction(
            pid, kind, node.terms, node.boundary_entries, node.goal_pair, 1,
            (node.node_id,),
        ))
    for transport in transports:
        pid = _production_id(
            "junction_transport", transport.terms,
            transport.boundary_entries, transport.goal_pair,
        )
        candidates.append(GrammarProduction(
            pid, "junction_transport", transport.terms,
            transport.boundary_entries, transport.goal_pair, 1,
            (transport.transport_id,),
        ))
    for relation in targeted.relations:
        for orientation, terms in (
            (1, relation.terms), (-1, _reverse_terms(relation.terms)),
        ):
            pid = _production_id(
                "targeted_zero_relation", terms, (), None,
            )
            candidates.append(GrammarProduction(
                pid, "targeted_zero_relation", terms, (), None, 0,
                (f"{relation.relation_id}:{orientation}",),
            ))

    # Distinct provenance routes may produce the same exact production.
    grouped: dict[str, list[GrammarProduction]] = {}
    for row in candidates:
        grouped.setdefault(row.production_id, []).append(row)
    productions = []
    for pid, rows in sorted(grouped.items()):
        first = rows[0]
        _require(all(
            (row.kind, relation_key(row.terms), row.boundary_entries,
             row.goal_pair, row.molecule_leaf_count)
            == (first.kind, relation_key(first.terms), first.boundary_entries,
                first.goal_pair, first.molecule_leaf_count)
            for row in rows
        ), "one production ID grouped unequal exact presentations")
        productions.append(GrammarProduction(
            pid, first.kind, first.terms, first.boundary_entries,
            first.goal_pair, first.molecule_leaf_count,
            tuple(sorted({value for row in rows for value in row.provenance_ids})),
        ))
    production_tuple = tuple(productions)

    root = _root_terms()
    transport_by_id = {row.transport_id: row for row in transports}
    demand = []
    for transport in transports:
        source_term = next(
            term for term in transport.source_terms
            if term.signed_entries == transport.junction_source_entries
        )
        demand.append(actual_term_key(source_term))
    demanded = tuple(sorted(set(demand)))
    _require(len(demanded) == 96,
             "regenerated transport demand is not 96 exact terms")

    forward_seen = set(root)
    forward_layers = []
    for _ in range(MAX_FIXED_POINT_DEPTH):
        added = {
            value
            for production in production_tuple
            if set(production.required_terms) <= forward_seen
            for value in production.produced_terms
            if value not in forward_seen
        }
        forward_layers.append(tuple(sorted(added)))
        forward_seen |= added
        if not added:
            # Retain the exact number of bounded rounds in the record.
            forward_layers.extend([()] * (
                MAX_FIXED_POINT_DEPTH - len(forward_layers)
            ))
            break

    backward_seen = set(demanded)
    backward_layers = []
    for _ in range(MAX_FIXED_POINT_DEPTH):
        added = {
            value
            for production in production_tuple
            if set(production.produced_terms) & backward_seen
            for value in production.required_terms
            if value not in backward_seen
        }
        backward_layers.append(tuple(sorted(added)))
        backward_seen |= added
        if not added:
            backward_layers.extend([()] * (
                MAX_FIXED_POINT_DEPTH - len(backward_layers)
            ))
            break

    relevant_ids = tuple(sorted(
        production.production_id for production in production_tuple
        if set(production.required_terms) <= forward_seen
        and bool(set(production.produced_terms) & backward_seen)
    ))
    reachable_demands = tuple(sorted(set(demanded) & forward_seen))
    return ExactGrammar(
        production_tuple, relevant_ids, root, demanded,
        tuple(forward_layers), tuple(backward_layers), reachable_demands,
    )


def grammar_report() -> dict[str, object]:
    report = compile_grammar().to_data(include_rows=False)
    targeted = compile_targeted_signings().to_data(include_rows=False)
    report.update({
        "direct_entry_count": targeted["direct_entry_count"],
        "direct_entry_census_complete": targeted[
            "direct_entry_census_complete"
        ],
    })
    report["grammar_sha256"] = stable_digest(report)
    return report


__all__ = [
    "ExactGrammar", "GrammarProduction", "MAX_FIXED_POINT_DEPTH",
    "Plan15GrammarError", "TermKey", "actual_term_key", "literal_term_key",
    "compile_grammar", "grammar_report",
]
