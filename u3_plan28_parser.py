#!/usr/bin/env python3
"""Small two-view chart parser for bounded Plan-28 bridge artifacts.

The abstract chart merges exact boundary presentations.  The applicable
chart is populated only from literal materialized replay branches and keeps
owners, resources, occupied columns, and target provenance in its key.
"""

from __future__ import annotations

from collections import Counter
from itertools import combinations, product
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from plan28_bridge_records import (
    BridgePresentation, ChartAmbiguity, ChartPreimage,
    FilteredChartAtlas, FilteredChartItem, witness_counter,
)
from plan28_fixture_data import MAX_LIVE_STATES, MAX_PIVOT_WIDTH
from u3_branch import stable_digest


class Plan28ParserError(ValueError):
    """A filtered chart merge lost an exact or applicable boundary."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28ParserError(message)


def _field(row: object, name: str, default: object = None) -> object:
    return row.get(name, default) if isinstance(row, Mapping) else getattr(
        row, name, default,
    )


def _rows(row: object, *names: str) -> tuple[object, ...]:
    for name in names:
        value = _field(row, name)
        if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
            return tuple(value)
    return ()


def _counter_add(
    left: tuple[tuple[str, int], ...], right: tuple[tuple[str, int], ...],
) -> tuple[tuple[str, int], ...]:
    return tuple(sorted((Counter(dict(left)) + Counter(dict(right))).items()))


def _merge_item(
    left: FilteredChartItem, right: FilteredChartItem,
) -> FilteredChartItem:
    key_left = left.applicable_key if left.applicable else left.abstract_key
    key_right = right.applicable_key if right.applicable else right.abstract_key
    _require(left.applicable == right.applicable and key_left == key_right,
             "attempted to merge unequal filtered chart states")
    preimages = tuple(sorted(
        set(left.preimages + right.preimages), key=lambda row: row.preimage_id,
    ))
    return FilteredChartItem.create(
        consumed_demands=left.consumed_demands,
        required_counter=left.required_counter,
        produced_counter=left.produced_counter,
        interface_type=left.interface_type, deficit=left.deficit,
        # These fields are diagnostic annotations in the abstract view and
        # equality keys in the applicable view.  Unioning is therefore a
        # no-op for equal applicable states, while making an abstract merge
        # independent of presentation insertion/preimage digest order.
        occupied_columns=tuple(sorted(
            set(left.occupied_columns) | set(right.occupied_columns)
        )),
        resource_ids=tuple(sorted(
            set(left.resource_ids) | set(right.resource_ids)
        )),
        collision_columns=tuple(sorted(
            set(left.collision_columns) | set(right.collision_columns)
        )),
        recovered_side_data_ids=left.recovered_side_data_ids,
        decoder_bag=left.decoder_bag, owner_state=left.owner_state,
        target_provenance_ids=tuple(sorted(
            set(left.target_provenance_ids)
            | set(right.target_provenance_ids)
        )),
        applicable=left.applicable, depth=min(left.depth, right.depth),
        preimages=preimages,
    )


def _abstract_terminal(bridge: BridgePresentation) -> FilteredChartItem:
    columns = tuple(sorted({
        witness.column for witness in (
            bridge.external_required_terms + bridge.external_produced_terms
        )
    }))
    return FilteredChartItem.create(
        consumed_demands=(bridge.demand_id,),
        required_counter=witness_counter(bridge.external_required_terms),
        produced_counter=witness_counter(bridge.external_produced_terms),
        interface_type=f"d602:{bridge.demand_id}",
        deficit=(len(bridge.external_required_terms)
                 - len(bridge.external_produced_terms)),
        occupied_columns=columns, resource_ids=bridge.resource_ids,
        collision_columns=bridge.collision_columns,
        recovered_side_data_ids=bridge.decoded_side_data_ids,
        decoder_bag=bridge.unresolved_bag, owner_state=(),
        target_provenance_ids=(bridge.relation_id,), applicable=False,
        depth=1, preimages=(ChartPreimage.terminal(bridge.bridge_id),),
    )


def _materialized_prefixes(replay: object) -> tuple[object, ...]:
    return tuple(row for row in _rows(replay, "prefixes", "prefix_replays")
                 if bool(_field(row, "materialized", False))
                 and _field(row, "checkpoint") is not None)


def _applicable_terminal(
    bridge: BridgePresentation, prefix: object,
) -> FilteredChartItem:
    checkpoint = _field(prefix, "checkpoint")
    occurrences = _rows(checkpoint, "occurrences")
    owner_state = tuple(sorted(
        (str(_field(row, "occurrence_id")),
         str(_field(_field(row, "witness"), "term_sha256")),
         tuple(sorted(str(value) for value in _field(row, "owners", ()))),
         tuple(sorted(str(value) for value in _field(
             row, "parent_occurrence_ids", (),
         ))))
        for row in occurrences
    ))
    target_occurrence_id = str(_field(prefix, "target_occurrence_id", ""))
    target_provenance = tuple(sorted({
        str(_field(row, "producer_id")) for row in occurrences
        if str(_field(row, "occurrence_id")) == target_occurrence_id
    }))
    columns = tuple(sorted({int(_field(_field(row, "witness"), "column"))
                            for row in occurrences}))
    return FilteredChartItem.create(
        consumed_demands=(bridge.demand_id,),
        required_counter=witness_counter(bridge.external_required_terms),
        produced_counter=witness_counter(bridge.external_produced_terms),
        interface_type=f"d602:{bridge.demand_id}",
        deficit=(len(bridge.external_required_terms)
                 - len(bridge.external_produced_terms)),
        occupied_columns=columns,
        resource_ids=tuple(sorted(_field(
            prefix, "supplier_resource_ids", bridge.resource_ids,
        ))),
        collision_columns=tuple(sorted(_field(
            prefix, "collision_columns", (),
        ))),
        recovered_side_data_ids=bridge.decoded_side_data_ids,
        decoder_bag=bridge.unresolved_bag, owner_state=owner_state,
        target_provenance_ids=target_provenance, applicable=True,
        depth=1, preimages=(ChartPreimage.terminal(bridge.bridge_id),),
    )


def _compose(
    left: FilteredChartItem, right: FilteredChartItem,
    *, maximum_preimages: int,
) -> tuple[FilteredChartItem | None, str]:
    _require(left.applicable == right.applicable,
             "chart views cannot be composed across abstraction levels")
    if set(left.consumed_demands) & set(right.consumed_demands):
        return None, "demand_overlap"
    left_endpoints = {identifier for identifier, _count in (
        left.required_counter + left.produced_counter
    )}
    right_endpoints = {identifier for identifier, _count in (
        right.required_counter + right.produced_counter
    )}
    if left_endpoints & right_endpoints:
        # Plan 28 proves disjoint addition.  Cross-interface gluing belongs to
        # the bridge DAG where physical occurrence ports are still present.
        return None, "non_disjoint_endpoint"
    bag = tuple(sorted(left.decoder_bag + right.decoder_bag))
    if len(bag) > MAX_PIVOT_WIDTH:
        return None, "decoder_bag_width"
    if left.applicable:
        if set(left.resource_ids) & set(right.resource_ids):
            return None, "resource_collision"
        if set(left.occupied_columns) & set(right.occupied_columns):
            return None, "occupied_column_collision"
        if ({row[0] for row in left.owner_state}
                & {row[0] for row in right.owner_state}):
            return None, "owner_occurrence_reuse"
    if len(left.preimages) * len(right.preimages) > maximum_preimages:
        # Either admit the complete Cartesian product or expose the bound;
        # never silently retain a preferred derivation.
        return None, "preimage_capacity"
    preimages = tuple(sorted({
        ChartPreimage.compose(left_row, right_row)
        for left_row, right_row in product(left.preimages, right.preimages)
    }, key=lambda row: row.preimage_id))
    interface = "+".join(sorted((left.interface_type, right.interface_type)))
    return FilteredChartItem.create(
        consumed_demands=tuple(sorted(
            left.consumed_demands + right.consumed_demands,
        )),
        required_counter=_counter_add(
            left.required_counter, right.required_counter,
        ),
        produced_counter=_counter_add(
            left.produced_counter, right.produced_counter,
        ),
        interface_type=interface, deficit=left.deficit + right.deficit,
        occupied_columns=tuple(sorted(set(left.occupied_columns)
                                      | set(right.occupied_columns))),
        resource_ids=tuple(sorted(set(left.resource_ids)
                                  | set(right.resource_ids))),
        collision_columns=tuple(sorted(set(left.collision_columns)
                                       | set(right.collision_columns))),
        recovered_side_data_ids=tuple(sorted(
            set(left.recovered_side_data_ids)
            | set(right.recovered_side_data_ids)
        )),
        decoder_bag=bag,
        owner_state=tuple(sorted(left.owner_state + right.owner_state)),
        target_provenance_ids=tuple(sorted(
            set(left.target_provenance_ids)
            | set(right.target_provenance_ids)
        )),
        applicable=left.applicable, depth=1 + max(left.depth, right.depth),
        preimages=preimages,
    ), "applied"


def _insert(
    table: dict[tuple[object, ...], FilteredChartItem],
    item: FilteredChartItem,
) -> tuple[bool, int]:
    key = item.applicable_key if item.applicable else item.abstract_key
    known = table.get(key)
    if known is None:
        table[key] = item
        return True, 0
    merged = _merge_item(known, item)
    added = len(merged.preimages) - len(known.preimages)
    table[key] = merged
    return False, added


def _projected_growth(
    table: Mapping[tuple[object, ...], FilteredChartItem],
    items: Sequence[FilteredChartItem],
) -> tuple[int, int]:
    """Return new semantic states/preimages for an atomic insertion batch."""

    staged: dict[tuple[object, ...], set[str]] = {}
    new_states = 0
    new_preimages = 0
    for item in items:
        key = item.applicable_key if item.applicable else item.abstract_key
        if key not in staged:
            known = table.get(key)
            staged[key] = {
                row.preimage_id for row in (() if known is None
                                            else known.preimages)
            }
            new_states += known is None
        for preimage in item.preimages:
            if preimage.preimage_id not in staged[key]:
                staged[key].add(preimage.preimage_id)
                new_preimages += 1
    return new_states, new_preimages


def _decoded_control_terminal(node: object, ordinal: int) -> FilteredChartItem:
    """Adapt one already-decoded exact sector into the abstract chart."""

    required = tuple(_field(node, "required_terms", ()))
    produced = tuple(_field(node, "produced_terms", ()))
    decoder_id = str(_field(node, "decoder_id", ""))
    node_id = str(_field(node, "node_id", ""))
    _require(
        required and produced and decoder_id and node_id
        and term_sum(required) == term_sum(produced),
        "decoded control terminal lost its exact joint presentation",
    )
    return FilteredChartItem.create(
        consumed_demands=(stable_digest((
            "plan28-parser-sector-control", ordinal,
        )),),
        required_counter=witness_counter(required),
        produced_counter=witness_counter(produced),
        interface_type=f"decoded-sector:{ordinal}",
        deficit=len(required) - len(produced),
        occupied_columns=tuple(sorted({
            row.column for row in (*required, *produced)
        })),
        resource_ids=tuple(_field(node, "resource_ids", ())),
        collision_columns=(), recovered_side_data_ids=(decoder_id,),
        # The parameter has already been recovered by the terminal decoder;
        # it is side data, not an unresolved simultaneous separator bag.
        decoder_bag=(), owner_state=(), target_provenance_ids=(),
        applicable=False, depth=1,
        preimages=(ChartPreimage.terminal(node_id),),
    )


def parser_control_reconstruction(
    controls: Mapping[str, object],
) -> dict[str, object]:
    """Run the positive Phase-3 controls through the parser adapters/kernel."""

    from u3_plan28_catalog import decoded_sector_transition
    from u3_plan28_controls import NONCORNER_NONSCALE_SECTORS

    flexible = _field(controls, "flexible_111_and_absorption", {})
    disjoint = _field(controls, "disjoint_rectangular_decoders", {})
    block = _field(controls, "block26", {})
    corpus = _field(controls, "corpus_fixed_teacher", {})
    _require(
        _field(controls, "complete") is True
        and _field(flexible, "absorption_table_verified") is True
        and int(_field(flexible, "equations_verified", 0)) == 729
        and _field(disjoint, "mixed_parameters_recovered") is True
        and int(_field(disjoint, "sector_count", 0)) == 6
        and all(int(_field(block, name, 0)) == 729 for name in (
            "coordinate_equations_checked", "sheared_equations_checked",
            "mixed_equations_checked",
        ))
        and _field(corpus, "exact_fixed_presentation_replayed") is True,
        "the parser cannot reconstruct an incomplete Phase-3 control",
    )
    decoded_nodes = tuple(
        decoded_sector_transition(sector, 1)
        for sector in NONCORNER_NONSCALE_SECTORS
    )
    terminals = tuple(
        _decoded_control_terminal(node, ordinal)
        for ordinal, node in enumerate(decoded_nodes)
    )
    current = terminals[0]
    applied = 0
    for terminal in terminals[1:]:
        current, reason = _compose(
            current, terminal, maximum_preimages=1,
        )
        _require(current is not None and reason == "applied",
                 "disjoint decoded controls failed the chart composition rule")
        applied += 1
    _require(
        current is not None and len(current.consumed_demands) == 6
        and len(current.preimages) == 1
        and len(current.recovered_side_data_ids) == 6,
        "the composed sector control lost a decoder or expanded preimage",
    )
    terminal_node_ids = tuple(sorted(node.node_id for node in decoded_nodes))
    decoder_ids = tuple(sorted(node.decoder_id for node in decoded_nodes))
    composed_presentation_ids = current.preimages[0].presentation_ids
    payload: dict[str, object] = {
        "schema": "plan28_parser_control_reconstruction_v1",
        "flexible_closing_production": "exact_absorption_table_and_729_replay",
        "decoded_sector_terminal_count": len(terminals),
        "decoded_terminal_node_ids": list(terminal_node_ids),
        "decoded_terminal_node_ids_sha256": stable_digest(terminal_node_ids),
        "decoded_decoder_count": len(decoder_ids),
        "decoded_decoder_ids": list(decoder_ids),
        "decoded_decoder_ids_sha256": stable_digest(decoder_ids),
        "disjoint_compositions_applied": applied,
        "composed_sector_count": len(current.consumed_demands),
        "expanded_preimage_count": len(current.preimages),
        "composed_presentation_count": len(composed_presentation_ids),
        "composed_presentation_ids": list(composed_presentation_ids),
        "composed_presentation_ids_sha256": stable_digest(
            composed_presentation_ids,
        ),
        "recovered_decoder_count": len(current.recovered_side_data_ids),
        "coordinate_block26_replayed": True,
        "sheared_block26_replayed": True,
        "mixed_block26_replayed": True,
        "corpus_fixed_terminal_replayed": True,
        "complete": True,
    }
    payload["report_sha256"] = stable_digest(payload)
    return payload


def _expanded_sides(
    preimage: ChartPreimage,
    bridge_by_id: Mapping[str, BridgePresentation],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    required = tuple(
        witness for identifier in preimage.presentation_ids
        for witness in bridge_by_id[identifier].external_required_terms
    )
    produced = tuple(
        witness for identifier in preimage.presentation_ids
        for witness in bridge_by_id[identifier].external_produced_terms
    )
    return required, produced


def _bridge_order_semantics(bridge: BridgePresentation) -> tuple[object, ...]:
    """Presentation semantics with only the executable node order forgotten."""

    return (
        bridge.demand_id, bridge.relation_id, bridge.selector_ids,
        tuple(sorted(node.node_id for node in bridge.execution_nodes)),
        witness_counter(bridge.external_required_terms),
        witness_counter(bridge.external_produced_terms),
        bridge.missing_source_counter,
    )


def _bridge_provenance_semantics(
    bridge: BridgePresentation,
) -> tuple[object, ...]:
    """Exact mathematical operation shape with identities/provenance forgotten."""

    node_shapes = tuple(sorted((
        node.role, witness_counter(node.required_terms),
        witness_counter(node.produced_terms), node.resource_ids,
        witness_counter(node.physical_cooutput_terms), node.interface_width,
        node.family_id, node.source_parameters, node.target_parameters,
    ) for node in bridge.execution_nodes))
    return (
        bridge.demand_id, node_shapes,
        witness_counter(bridge.external_required_terms),
        witness_counter(bridge.external_produced_terms),
        bridge.missing_source_counter,
    )


def _preimage_semantic_counter(
    preimage: ChartPreimage,
    bridge_by_id: Mapping[str, BridgePresentation],
    key,
) -> Counter[tuple[object, ...]]:
    return Counter(key(bridge_by_id[identifier])
                   for identifier in preimage.presentation_ids)


def _classify_ambiguity(
    left: ChartPreimage, right: ChartPreimage,
    bridge_by_id: Mapping[str, BridgePresentation],
) -> str:
    if _preimage_semantic_counter(
        left, bridge_by_id, _bridge_order_semantics,
    ) == _preimage_semantic_counter(
        right, bridge_by_id, _bridge_order_semantics,
    ):
        return "order_only"
    if _preimage_semantic_counter(
        left, bridge_by_id, _bridge_provenance_semantics,
    ) == _preimage_semantic_counter(
        right, bridge_by_id, _bridge_provenance_semantics,
    ):
        return "provenance_alias"
    return "nontrivial_critical_pair"


def _ambiguities(
    applicable: Iterable[FilteredChartItem],
    bridge_by_id: Mapping[str, BridgePresentation],
    *, maximum: int,
) -> tuple[tuple[ChartAmbiguity, ...], bool]:
    result = []
    exhausted = False
    for item in applicable:
        if len(item.preimages) < 2:
            continue
        for left, right in combinations(item.preimages, 2):
            presentation_ids = tuple(sorted(set(
                left.presentation_ids + right.presentation_ids,
            )))
            if len(presentation_ids) < 2:
                continue
            if len(result) >= maximum:
                exhausted = True
                break
            left_required, left_produced = _expanded_sides(
                left, bridge_by_id,
            )
            right_required, right_produced = _expanded_sides(
                right, bridge_by_id,
            )
            exact = term_sum(left_required + right_produced) == term_sum(
                left_produced + right_required
            )
            _require(exact,
                     "same-state chart preimages have a nonzero exact difference")
            classification = _classify_ambiguity(
                left, right, bridge_by_id,
            )
            result.append(ChartAmbiguity.create(
                item_id=item.item_id,
                left_preimage_id=min(left.preimage_id, right.preimage_id),
                right_preimage_id=max(left.preimage_id, right.preimage_id),
                presentation_ids=presentation_ids,
                classification=classification,
                exact_difference_zero=exact,
            ))
        if exhausted:
            break
    unique = {row.ambiguity_id: row for row in result}
    return tuple(unique[key] for key in sorted(unique)), exhausted


def compile_filtered_chart(
    bridges: Sequence[BridgePresentation] | object, *,
    replays: Sequence[object] = (), max_depth: int = 2,
    state_limit: int = MAX_LIVE_STATES,
) -> FilteredChartAtlas:
    """Build the exact and coordinate-applicable bounded chart views."""

    bridge_rows = tuple(_field(bridges, "bridges", bridges))
    frontier_rows = _rows(bridges, "closest_frontiers")
    outcome_rows = _rows(bridges, "outcomes")
    diagnostic_rows = tuple(
        _field(row, "presentation") for row in frontier_rows
    )
    _require(
        all(type(row) is BridgePresentation
            for row in (*bridge_rows, *diagnostic_rows))
        and type(max_depth) is int and max_depth >= 1
        and type(state_limit) is int and 0 < state_limit <= MAX_LIVE_STATES,
        "filtered chart requires bounded literal bridge rows",
    )
    retained_by_id = {row.bridge_id: row for row in bridge_rows}
    _require(len(retained_by_id) == len(bridge_rows),
             "filtered chart input repeats a retained bridge identity")
    bridge_by_id = {
        row.bridge_id: row for row in (*bridge_rows, *diagnostic_rows)
    }
    if frontier_rows:
        _require(
            len(frontier_rows) == len(outcome_rows)
            and {str(_field(row, "selector_id")) for row in frontier_rows}
            == {str(_field(row, "selector_id")) for row in outcome_rows},
            "filtered chart lacks one diagnostic frontier per selector",
        )
    replay_by_bridge: dict[str, list[object]] = {}
    for replay in replays:
        replay_by_bridge.setdefault(str(_field(replay, "bridge_id")), []).append(
            replay
        )
    abstract: dict[tuple[object, ...], FilteredChartItem] = {}
    applicable: dict[tuple[object, ...], FilteredChartItem] = {}
    rejection = Counter()
    if not bridge_rows:
        rejection["no_retained_bridge_presentations"] = 1
    for frontier in frontier_rows:
        rejection[
            f"closest:{_field(frontier, 'first_failed_gate')}"
        ] += 1
        rejection[
            f"search_exit:{_field(frontier, 'search_exit_kind')}"
        ] += 1
    merged = generated = 0
    retained_preimages = 0
    exhausted = False
    for bridge in sorted(bridge_by_id.values(), key=lambda row: row.bridge_id):
        abstract_batch = (_abstract_terminal(bridge),)
        applicable_batch: tuple[FilteredChartItem, ...] = ()
        if bridge.bridge_id in retained_by_id:
            prefixes = tuple(
                prefix for replay in replay_by_bridge.get(bridge.bridge_id, ())
                for prefix in _materialized_prefixes(replay)
            )
            if not prefixes:
                rejection["literal_replay_absent"] += 1
            applicable_batch = tuple(
                _applicable_terminal(bridge, prefix) for prefix in prefixes
            )
        abstract_states, abstract_preimages = _projected_growth(
            abstract, abstract_batch,
        )
        applicable_states, applicable_preimages = _projected_growth(
            applicable, applicable_batch,
        )
        if (
            len(abstract) + len(applicable)
            + abstract_states + applicable_states > state_limit
            or retained_preimages + abstract_preimages
            + applicable_preimages > state_limit
        ):
            # Do not partially admit a bridge's terminal/preimage population.
            # The explicit budget flag distinguishes this from finite absence.
            rejection["terminal_preimage_capacity"] += 1
            exhausted = True
            break
        for item in abstract_batch:
            _new, added = _insert(abstract, item)
            merged += added
        for item in applicable_batch:
            _new, added = _insert(applicable, item)
            merged += added
        retained_preimages += abstract_preimages + applicable_preimages

    for _layer in range(2, max_depth + 1):
        if exhausted:
            break
        layer_added = False
        for table in (abstract, applicable):
            snapshot = tuple(sorted(table.values(), key=lambda row: row.item_id))
            for left, right in combinations(snapshot, 2):
                if max(left.depth, right.depth) >= _layer:
                    continue
                remaining_preimages = state_limit - retained_preimages
                item, reason = _compose(
                    left, right,
                    maximum_preimages=max(0, remaining_preimages),
                )
                generated += 1
                if item is None:
                    rejection[reason] += 1
                    if reason == "preimage_capacity":
                        exhausted = True
                        break
                    continue
                state_growth, preimage_growth = _projected_growth(
                    table, (item,),
                )
                if (
                    len(abstract) + len(applicable) + state_growth
                    > state_limit
                    or retained_preimages + preimage_growth > state_limit
                ):
                    rejection["preimage_capacity"] += 1
                    exhausted = True
                    break
                is_new, added = _insert(table, item)
                layer_added |= is_new
                merged += added
                retained_preimages += preimage_growth
            if exhausted:
                break
        if not layer_added:
            break

    # Abstract collisions are already useful exact zero-boundary relations;
    # applicable collisions are their stronger coordinate-block instances.
    # Keeping both makes a missing literal replay visible instead of silently
    # deleting the algebraic ambiguity that could teach a future production.
    ambiguity_rows, ambiguity_exhausted = _ambiguities(
        (*abstract.values(), *applicable.values()), bridge_by_id,
        maximum=state_limit,
    )
    if ambiguity_exhausted:
        rejection["ambiguity_capacity"] += 1
    exhausted |= ambiguity_exhausted
    return FilteredChartAtlas.create(
        abstract_items=tuple(sorted(abstract.values(),
                                    key=lambda row: row.item_id)),
        applicable_items=tuple(sorted(applicable.values(),
                                      key=lambda row: row.item_id)),
        ambiguities=ambiguity_rows,
        rejection_counts=tuple(sorted(rejection.items())),
        generated_joins=generated, merged_preimages=merged,
        budget_exhausted=exhausted, state_limit=state_limit,
    )


compile_chart = compile_filtered_chart


__all__ = [
    "Plan28ParserError", "compile_chart", "compile_filtered_chart",
    "parser_control_reconstruction",
]
