#!/usr/bin/env python3
"""Producer-free Plan-19 demand atlas and explicit live reconciliation.

The ordinary path decodes :mod:`plan19_fixture_data` and replays its literal
terminal, core, relation, and teacher equalities.  Only
``extract_live_demand_fixture`` scans the 44,113 Plan-18 mathematical products;
even there an exact-term inverted index avoids the 22-million Cartesian scan.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from typing import Mapping, Sequence

from plan14_records import add_sparse, negate_sparse
from plan17_records import TermKey, TermWitness, term_sum
from plan18_records import (
    CoupledTeacherApplication, DirectedExactRelation, SingleSeedTerminal,
)
from plan19_records import (
    EXPECTED_PLAN19_DEMAND_FIXTURE_SHA256, ContextCore,
    CoupledContextDemand, CrossContextDemand, ExactTerminalMacro,
    Plan19DemandFixture,
)
from u3_branch import stable_digest


INHERITED_DIGESTS = (
    ("abstract_one_exchange_summary",
     "414a67ae7745a7b22421eadbe1cd0f75fbf45c6ca24b1a92f47b142990dfdf3a"),
    ("old_coupled_route_gate",
     "6163d898e7a1931f135d4b968e3dcb8cf92c53f578b07781def19aaa587a72b4"),
    ("plan18_terminal_atlas",
     "eb933ce0a98bf340525a43e2d49d5eb645b797cedb6fc793aa40ffaf673da049"),
    ("plan18_terminal_fixture",
     "8c3982e94fe3af42a718bcb3b9a42ce380927162b9479a8e602ded109bf4a7d2"),
    ("retained_cross_projection",
     "317b2f96c848611e8ca9b502314a5a7799ae0a569be70f260fc1ad02742e0751"),
    ("terminal_image_closure",
     "21bc87d7f2dc4b1cfb0e27005f6e46d677f8b94cfb189293bd96ebf69d8ca0c1"),
)


class Plan19DemandError(ValueError):
    """The finite demand fixture or its live extraction changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan19DemandError(message)


def _term_data(value: TermKey) -> list[object]:
    return [value[0], [list(row) for row in value[1]]]


def _normalize(
    rows: Sequence[tuple[TermWitness, tuple[str, ...]]],
) -> tuple[tuple[tuple[TermWitness, tuple[str, ...]], ...], int]:
    """Cancel literal inverses and reject every other support collision."""

    from u3_anchor import fixed_anchor
    anchor_columns = set(fixed_anchor().indices)
    pending: dict[TermKey, tuple[TermWitness, tuple[str, ...]]] = {}
    cancellations = 0
    for witness, owners in rows:
        canonical = tuple(sorted(set(owners)))
        _require(canonical == owners and owners,
                 "a context term has a malformed owner set")
        inverse = (witness.column, negate_sparse(witness.entries))
        if inverse in pending:
            _require(witness.column not in anchor_columns,
                     "a demand attempted to cancel a sealed anchor")
            del pending[inverse]
            cancellations += 1
        else:
            _require(witness.term_key not in pending,
                     "a demand repeats an exact signed occurrence")
            _require(not any(key[0] == witness.column for key in pending),
                     "a demand retains unequal terms in one support column")
            pending[witness.term_key] = (witness, owners)
    result = tuple(sorted(pending.values(), key=lambda row: row[0].term_key))
    return result, cancellations


def _macro_endpoint(
    core: object, macros: Sequence[ExactTerminalMacro],
    root_cache: dict[str, object],
) -> tuple[tuple[TermWitness, tuple[str, ...]], ...]:
    from u3_plan18_cover import reconstruct_root

    core_id = getattr(core, "core_id")
    if core_id not in root_cache:
        root_cache[core_id] = reconstruct_root(core)
    root = root_cache[core_id]
    by_seed = {row.seed_term.column: row for row in macros}
    _require(
        len(by_seed) == len(macros)
        and set(by_seed) <= set(getattr(core, "seed_indices")),
        "terminal macro sources do not inject into the named core",
    )
    rows = []
    for tagged in getattr(root, "terms"):
        macro = by_seed.get(tagged.witness.column)
        if macro is None:
            rows.append((tagged.witness, tagged.owners))
        else:
            rows.extend((witness, tagged.owners)
                        for witness in macro.endpoint_terms)
    normalized, _ = _normalize(rows)
    _require(
        add_sparse(term_sum(tuple(row for row, _ in normalized)),
                   negate_sparse(term_sum(getattr(root, "witnesses")))) == (),
        "direct terminal macros changed the rooted open tensor",
    )
    return normalized


def _relation_endpoint(
    source: Sequence[tuple[TermWitness, tuple[str, ...]]],
    relation: DirectedExactRelation,
) -> tuple[tuple[tuple[TermWitness, tuple[str, ...]], ...], int,
           tuple[tuple[TermKey, tuple[str, ...]], ...]]:
    by_key = {row.term_key: (row, owners) for row, owners in source}
    required = tuple(row.term_key for row in relation.required_terms)
    _require(all(key in by_key for key in required),
             "named demand relation lacks its complete exact source")
    assignment = tuple(sorted((key, by_key[key][1]) for key in required))
    inherited = tuple(sorted({owner for _, owners in assignment
                              for owner in owners}))
    remaining = [value for key, value in by_key.items() if key not in required]
    produced = [(row, inherited) for row in relation.produced_terms]
    result, cancellations = _normalize(remaining + produced)
    _require(
        term_sum(tuple(row for row, _ in source))
        == term_sum(tuple(row for row, _ in result)),
        "named relation changed the exact open tensor",
    )
    return result, cancellations, assignment


def _state_digest(
    core_id: str, rows: Sequence[tuple[TermWitness, tuple[str, ...]]],
) -> str:
    return stable_digest({
        "schema": "plan19_exact_owned_context_state_v1",
        "core": core_id,
        "terms": [[row.term_sha256, list(owners)] for row, owners in rows],
    })


def _cross_demand(
    core: object, proposal: object, terminals: Sequence[SingleSeedTerminal],
    relation: DirectedExactRelation,
    root_cache: dict[str, object],
) -> CrossContextDemand:
    macros = tuple(ExactTerminalMacro.from_terminal(row) for row in terminals)
    source = _macro_endpoint(core, macros, root_cache)
    result, cancellations, owners = _relation_endpoint(source, relation)
    _require(cancellations == 0,
             "live cross-demand projection unexpectedly cancels a term")
    terminal_ids = tuple(sorted(row.terminal_id for row in macros))
    missing = tuple(sorted(row.terminal_id for row in macros
                           if row.old_route_missing))
    source_terms = tuple(row for row, _ in source)
    result_terms = tuple(row for row, _ in result)
    shape = (len(relation.required_terms), len(relation.produced_terms))
    pre_weight = len(source) - shape[0] + shape[1]
    source_digest = _state_digest(getattr(core, "core_id"), source)
    result_digest = _state_digest(getattr(core, "core_id"), result)
    payload = {
        "schema": "plan19_cross_context_demand_v1",
        "core": getattr(core, "core_id"),
        "independent": getattr(proposal, "proposal_id"),
        "terminals": list(terminal_ids),
        "missing": list(missing),
        "relation": relation.directed_id,
        "owners": [[_term_data(key), list(values)] for key, values in owners],
        "source": [row.term_sha256 for row in source_terms],
        "result": [row.term_sha256 for row in result_terms],
        "shape": list(shape),
        "pre_normalization_weight": pre_weight,
        "source_state": source_digest,
        "result_state": result_digest,
    }
    return CrossContextDemand(
        stable_digest(payload), getattr(core, "core_id"), getattr(core, "lane"),
        getattr(proposal, "proposal_id"), terminal_ids, missing,
        relation.directed_id, owners, source_terms, result_terms, shape,
        pre_weight, source_digest, result_digest,
    )


def _extract_cross_rows(
    composition: object, atlas: object, order: Sequence[object],
    row_by_id: Mapping[str, tuple[object, tuple[SingleSeedTerminal, ...]]],
) -> tuple[CrossContextDemand, ...]:
    relation_by_term: dict[TermKey, list[DirectedExactRelation]] = defaultdict(list)
    for relation in getattr(atlas, "directed_relations"):
        for required in relation.required_terms:
            relation_by_term[required.term_key].append(relation)
    root_cache: dict[str, object] = {}
    output = []
    for proposal in order:
        if getattr(proposal, "lane") != "observed_orbit_triple":
            continue
        core, terminals = row_by_id[getattr(proposal, "proposal_id")]
        macros = tuple(ExactTerminalMacro.from_terminal(row) for row in terminals)
        try:
            source = _macro_endpoint(core, macros, root_cache)
        except Plan19DemandError as exc:
            if str(exc) in {
                "a demand repeats an exact signed occurrence",
                "a demand retains unequal terms in one support column",
            }:
                continue
            raise
        live = {row.term_key: owners for row, owners in source}
        candidates = {
            relation.directed_id: relation
            for key in live for relation in relation_by_term.get(key, ())
        }
        for relation in sorted(candidates.values(),
                               key=lambda row: row.directed_id):
            required = tuple(row.term_key for row in relation.required_terms)
            if not all(key in live for key in required):
                continue
            colors = {owner for key in required for owner in live[key]
                      if owner.startswith("seed:")}
            if len(colors) < 2:
                continue
            output.append(_cross_demand(
                core, proposal, terminals, relation, root_cache,
            ))
    rows = tuple(sorted(
        output,
        key=lambda row: (row.lift_cost, row.missing_terminal_ids,
                         row.core_id, row.independent_proposal_id,
                         row.directed_relation_id, row.demand_id),
    ))
    _require(
        len(rows) == 368
        and Counter(row.lift_cost for row in rows) == Counter({1: 32, 2: 336})
        and Counter(row.relation_shape for row in rows)
        == Counter({(2, 1): 184, (2, 2): 184})
        and Counter(row.source_weight for row in rows)
        == Counter({28: 24, 29: 48, 30: 64, 31: 136, 32: 96})
        and Counter(row.result_weight for row in rows)
        == Counter({28: 48, 29: 48, 30: 80, 31: 192}),
        "optimized live cross-demand extraction changed",
    )
    return rows


def _teacher_relation(
    teacher: CoupledTeacherApplication,
    relations: Sequence[DirectedExactRelation],
) -> DirectedExactRelation:
    matches = tuple(row for row in relations if teacher.move_id in row.move_ids)
    _require(len(matches) == 1,
             "a coupled teacher move does not resolve uniquely in the atlas")
    relation = matches[0]
    _require(
        set(row.term_key for row in relation.required_terms)
        <= set(row.term_key for row in teacher.source_terms)
        and set(row.term_key for row in relation.produced_terms)
        <= set(row.term_key for row in teacher.result_terms),
        "coupled teacher direction differs from its named exact relation",
    )
    return relation


def _extract_coupled_rows(
    composition: object, atlas: object,
) -> tuple[CoupledContextDemand, ...]:
    terminal_by_route = {
        route.route_id: terminal
        for terminal in getattr(atlas, "terminals") for route in terminal.routes
    }
    root_cache: dict[str, object] = {}
    output = []
    observed_cores = tuple(core for core in getattr(composition, "cores")
                           if core.lane == "observed_orbit_triple")
    for teacher in getattr(atlas, "coupled_applications"):
        terminals = tuple(terminal_by_route[row]
                          for row in teacher.source_route_ids)
        _require(len({row.terminal_id for row in terminals}) == 2,
                 "coupled teacher route binding repeated a terminal")
        macros = tuple(ExactTerminalMacro.from_terminal(row) for row in terminals)
        relation = _teacher_relation(teacher, getattr(atlas,
                                                      "directed_relations"))
        seed_columns = {row.seed_term.column for row in macros}
        compatible = tuple(core for core in observed_cores
                           if seed_columns <= set(core.seed_indices))
        _require(len(compatible) == 12,
                 "coupled teacher compatible-core incidence changed")
        for core in compatible:
            source = _macro_endpoint(core, macros, root_cache)
            local_source = {row.term_key for row in teacher.source_terms}
            _require(local_source <= {row.term_key for row, _ in source},
                     "coupled teacher local source is absent from direct macros")
            result, cancellations, _ = _relation_endpoint(source, relation)
            _require(cancellations == 0,
                     "coupled teacher placement unexpectedly cancels a term")
            # The named relation must reproduce the complete stored local
            # teacher endpoint, not merely an equal-cost context.
            remaining_local = local_source - {
                row.term_key for row in relation.required_terms
            }
            expected_local = remaining_local | {
                row.term_key for row in relation.produced_terms
            }
            _require(expected_local == {
                row.term_key for row in teacher.result_terms
            }, "coupled teacher local result does not replay its move")
            terminal_ids = tuple(sorted(row.terminal_id for row in macros))
            missing = tuple(sorted(row.terminal_id for row in macros
                                   if row.old_route_missing))
            source_weight = len(source)
            result_weight = len(result)
            source_digest = _state_digest(core.core_id, source)
            result_digest = _state_digest(core.core_id, result)
            payload = {
                "schema": "plan19_coupled_context_demand_v1",
                "application": teacher.application_id,
                "move": teacher.move_id,
                "relation": relation.directed_id,
                "core": core.core_id,
                "source_terminals": list(terminal_ids),
                "missing": list(missing),
                "weights": [source_weight, result_weight],
                "source_state": source_digest,
                "result_state": result_digest,
            }
            output.append(CoupledContextDemand(
                stable_digest(payload), teacher.application_id,
                teacher.move_id, relation.directed_id, core.core_id,
                terminal_ids, missing, source_weight, result_weight,
                source_digest, result_digest,
            ))
    rows = tuple(sorted(output,
                        key=lambda row: (row.application_id, row.core_id,
                                         row.placement_id)))
    _require(
        len(rows) == 288
        and len({row.application_id for row in rows}) == 24
        and len({row.core_id for row in rows}) == 72
        and Counter((row.source_weight, row.result_weight) for row in rows)
        == Counter({(28, 28): 144, (29, 28): 144}),
        "optimized live coupled incidence changed",
    )
    return rows


def extract_live_demand_fixture() -> Plan19DemandFixture:
    """Explicitly rederive the complete incident fixture from Plan 17/18."""

    from u3_plan18_search import _foundation

    composition, atlas, order, row_by_id, _, _ = _foundation()
    cross = _extract_cross_rows(composition, atlas, order, row_by_id)
    coupled = _extract_coupled_rows(composition, atlas)
    terminal_ids = {
        terminal_id for row in cross for terminal_id in row.terminal_ids
    } | {
        terminal_id for row in coupled for terminal_id in row.source_terminal_ids
    }
    terminal_index = {row.terminal_id: row for row in atlas.terminals}
    macros = tuple(ExactTerminalMacro.from_terminal(terminal_index[row])
                   for row in sorted(terminal_ids))
    core_ids = {row.core_id for row in cross} | {row.core_id for row in coupled}
    core_index = {row.core_id: row for row in composition.cores}
    cores = tuple(ContextCore.from_core(core_index[row])
                  for row in sorted(core_ids))
    return Plan19DemandFixture.build(
        macros, cores, cross, coupled, INHERITED_DIGESTS,
    )


def _load_fixture() -> Plan19DemandFixture:
    from plan19_fixture_data import fixture_data
    fixture = Plan19DemandFixture.from_data(fixture_data())
    _require(
        EXPECTED_PLAN19_DEMAND_FIXTURE_SHA256 == "TO_BE_EXTRACTED"
        or fixture.fixture_sha256 == EXPECTED_PLAN19_DEMAND_FIXTURE_SHA256,
        "compact Plan-19 fixture is not the accepted payload",
    )
    return fixture


def _replay_fixture(fixture: Plan19DemandFixture) -> None:
    from u3_plan18_terminals import compile_terminal_atlas

    atlas = compile_terminal_atlas()
    terminal_by_id = {row.terminal_id: row for row in atlas.terminals}
    relation_by_id = {row.directed_id: row for row in atlas.directed_relations}
    teacher_by_id = {row.application_id: row
                     for row in atlas.coupled_applications}
    macros = {row.terminal_id: row for row in fixture.macros}
    cores = {row.core_id: row.as_three_seed_core() for row in fixture.cores}
    root_cache: dict[str, object] = {}
    for macro in fixture.macros:
        _require(
            ExactTerminalMacro.from_terminal(terminal_by_id[macro.terminal_id])
            == macro, "fixture macro differs from the compact Plan-18 atlas",
        )
    for demand in fixture.cross_demands:
        selected = tuple(macros[row] for row in demand.terminal_ids)
        _require(
            demand.missing_terminal_ids == tuple(sorted(
                row.terminal_id for row in selected if row.old_route_missing
            )), "cross demand old-route annotation changed",
        )
        source = _macro_endpoint(cores[demand.core_id], selected, root_cache)
        result, cancellations, assignment = _relation_endpoint(
            source, relation_by_id[demand.directed_relation_id],
        )
        _require(
            cancellations == 0 and assignment == demand.owner_assignment
            and tuple(row for row, _ in source) == demand.source_terms
            and tuple(row for row, _ in result) == demand.result_terms
            and _state_digest(demand.core_id, source)
            == demand.source_state_sha256
            and _state_digest(demand.core_id, result)
            == demand.result_state_sha256,
            "cross demand literal replay differs from its fixture row",
        )
    for demand in fixture.coupled_demands:
        teacher = teacher_by_id[demand.application_id]
        relation = _teacher_relation(teacher, atlas.directed_relations)
        _require(relation.directed_id == demand.directed_relation_id
                 and teacher.move_id == demand.move_id,
                 "coupled demand teacher/relation binding changed")
        selected = tuple(macros[row] for row in demand.source_terminal_ids)
        source = _macro_endpoint(cores[demand.core_id], selected, root_cache)
        result, cancellations, _ = _relation_endpoint(source, relation)
        _require(
            cancellations == 0 and len(source) == demand.source_weight
            and len(result) == demand.result_weight
            and _state_digest(demand.core_id, source)
            == demand.source_state_sha256
            and _state_digest(demand.core_id, result)
            == demand.result_state_sha256,
            "coupled context literal replay differs from its fixture row",
        )


@dataclass(frozen=True, slots=True)
class ContextDemandAtlas:
    fixture: Plan19DemandFixture

    @property
    def macros(self) -> tuple[ExactTerminalMacro, ...]:
        return self.fixture.macros

    @property
    def cross_demands(self) -> tuple[CrossContextDemand, ...]:
        return self.fixture.cross_demands

    @property
    def coupled_demands(self) -> tuple[CoupledContextDemand, ...]:
        return self.fixture.coupled_demands

    @property
    def terminal_by_id(self) -> Mapping[str, ExactTerminalMacro]:
        return {row.terminal_id: row for row in self.macros}

    @property
    def core_by_id(self) -> Mapping[str, object]:
        return {row.core_id: row.as_three_seed_core()
                for row in self.fixture.cores}


@lru_cache(maxsize=1)
def compile_context_demands(*, reconcile_live: bool = False) -> ContextDemandAtlas:
    fixture = _load_fixture()
    _replay_fixture(fixture)
    if reconcile_live:
        reconcile_demand_fixture(fixture)
    return ContextDemandAtlas(fixture)


def demand_core_index() -> Mapping[str, object]:
    """Return the exact compact-fixture core objects without Plan-17 census."""

    return compile_context_demands().core_by_id


def reconcile_demand_fixture(
    fixture: Plan19DemandFixture | None = None,
) -> dict[str, object]:
    """Compare every ordered literal row with one optimized live extraction."""

    compact = _load_fixture() if fixture is None else fixture
    live = extract_live_demand_fixture()
    _require(compact.to_data() == live.to_data(),
             "compact demand fixture differs from optimized live extraction")
    payload = {
        "kind": "plan19_context_demand_live_reconciliation",
        "fixture_sha256": compact.fixture_sha256,
        "cross_ordering_sha256": stable_digest([
            row.demand_id for row in compact.cross_demands
        ]),
        "coupled_ordering_sha256": stable_digest([
            row.placement_id for row in compact.coupled_demands
        ]),
        "literal_rows_equal": True,
    }
    payload["reconciliation_sha256"] = stable_digest(payload)
    return payload


def demand_fixture_report(*, reconcile_live: bool = False) -> dict[str, object]:
    atlas = compile_context_demands(reconcile_live=reconcile_live)
    fixture = atlas.fixture
    cross = fixture.cross_demands
    coupled = fixture.coupled_demands
    cross_terminal_ids = {value for row in cross for value in row.terminal_ids}
    missing_ids = {value for row in cross for value in row.missing_terminal_ids}
    teacher_terminal_ids = {
        value for row in coupled for value in row.source_terminal_ids
    }
    missing_sets = Counter(row.missing_terminal_ids for row in cross)
    singleton_usage = Counter(value for row in cross
                              if row.lift_cost == 1
                              for value in row.missing_terminal_ids)
    pair_usage = Counter(row.missing_terminal_ids for row in cross
                         if row.lift_cost == 2)
    report: dict[str, object] = {
        "kind": "plan19_context_demand_foundation",
        "fixture_sha256": fixture.fixture_sha256,
        "macro_union_count": len(fixture.macros),
        "context_core_count": len(fixture.cores),
        "cross_demand_count": len(cross),
        "cross_representative_core_count": len({row.core_id for row in cross}),
        "cross_relation_count": len({row.directed_relation_id for row in cross}),
        "cross_terminal_count": len(cross_terminal_ids),
        "cross_missing_terminal_count": len(missing_ids),
        "lift_cost_histogram": dict(sorted(Counter(
            row.lift_cost for row in cross
        ).items())),
        "relation_shape_histogram": {
            f"{left}->{right}": count for (left, right), count in sorted(
                Counter(row.relation_shape for row in cross).items()
            )
        },
        "source_weight_histogram": dict(sorted(Counter(
            row.source_weight for row in cross
        ).items())),
        "result_weight_histogram": dict(sorted(Counter(
            row.result_weight for row in cross
        ).items())),
        "unique_cross_source_state_count": len({
            row.source_state_sha256 for row in cross
        }),
        "unique_cross_result_state_count": len({
            row.result_state_sha256 for row in cross
        }),
        "unique_missing_set_count": len(missing_sets),
        "singleton_missing_vertex_count": len(singleton_usage),
        "singleton_missing_usage_histogram": dict(sorted(Counter(
            singleton_usage.values()
        ).items())),
        "pair_missing_edge_count": len(pair_usage),
        "pair_missing_usage_histogram": dict(sorted(Counter(
            pair_usage.values()
        ).items())),
        "teacher_count": len({row.application_id for row in coupled}),
        "coupled_placement_count": len(coupled),
        "coupled_raw_core_count": len({row.core_id for row in coupled}),
        "teacher_terminal_count": len(teacher_terminal_ids),
        "teacher_cross_terminal_overlap_count": len(
            teacher_terminal_ids & cross_terminal_ids
        ),
        "teacher_missing_cross_overlap_count": len(
            teacher_terminal_ids & missing_ids
        ),
        "coupled_weight_histogram": {
            f"{left}->{right}": count for (left, right), count in sorted(
                Counter((row.source_weight, row.result_weight)
                        for row in coupled).items()
            )
        },
        "unique_coupled_source_state_count": len({
            row.source_state_sha256 for row in coupled
        }),
        "unique_coupled_result_state_count": len({
            row.result_state_sha256 for row in coupled
        }),
        "cross_ordering_sha256": stable_digest([
            row.demand_id for row in cross
        ]),
        "cross_payload_sha256": stable_digest([
            row.to_data() for row in cross
        ]),
        "coupled_ordering_sha256": stable_digest([
            row.placement_id for row in coupled
        ]),
        "coupled_payload_sha256": stable_digest([
            row.to_data() for row in coupled
        ]),
        "terminal_union_sha256": stable_digest(sorted(
            cross_terminal_ids | teacher_terminal_ids
        )),
        "normal_path_plan18_product_scan_used": False,
        "historical_route_authority_used": False,
        "literal_macro_authority": "direct_coordinate_macro",
    }
    report["report_sha256"] = stable_digest(report)
    return report


__all__ = [
    "ContextDemandAtlas", "INHERITED_DIGESTS", "Plan19DemandError",
    "compile_context_demands", "demand_core_index", "demand_fixture_report",
    "extract_live_demand_fixture", "reconcile_demand_fixture",
]
