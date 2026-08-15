#!/usr/bin/env python3
"""Small discovery atlases derived from completed Plan-23 populations."""

from __future__ import annotations

from collections import defaultdict
from itertools import combinations
from typing import Iterable, Mapping, Sequence

from plan14_records import add_sparse, negate_sparse
from plan17_records import TermWitness, term_sum
from plan22_records import full_witness_class_id
from u3_branch import stable_digest


class Plan23AnalysisError(ValueError):
    """A residual, ambiguity, or Pareto claim lost literal support."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan23AnalysisError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def residual_companion_atlas(synthesis: object) -> dict[str, object]:
    """Quotient co-minimal exact target relations by residual context."""

    exact_rows = tuple(
        row for row in getattr(synthesis, "candidates", ())
        if getattr(row, "exact_zero", False)
        and getattr(row, "orientation", None) == "toward_target"
        and getattr(row, "match_disposition", None)
        in {"exact_full_witness", "gauge_equivalent"}
    )
    rows = tuple(
        row for row in exact_rows
        if tuple(getattr(row, "missing_from_source", ()))
    )
    candidate_residual_rows = []
    for row in exact_rows:
        missing = tuple(getattr(row, "missing_from_source", ()))
        context_id = stable_digest({
            "schema": "plan23_residual_required_context_v1",
            "required_witness_classes": [
                full_witness_class_id(witness)
                for witness in row.required_terms
            ],
            "source_owner_bindings": [
                binding.to_data() for binding in row.source_present
            ],
        })
        row_payload = {
            "schema": "plan23_candidate_residual_multiset_v1",
            "candidate_id": row.candidate_id,
            "cut_ids": sorted(set(row.cut_ids)),
            "missing_witness_ids": sorted(
                witness.term_sha256 for witness in missing
            ),
            "missing_full_witness_class_ids": sorted(
                full_witness_class_id(witness) for witness in missing
            ),
            "missing_companion_count": len(missing),
            "required_context_id": context_id,
        }
        candidate_residual_rows.append({
            **row_payload, "row_id": stable_digest(row_payload),
        })
    candidate_residual_rows.sort(key=lambda row: row["row_id"])
    minimum = min((len(row.missing_from_source) for row in rows), default=None)
    co_minimal = tuple(
        row for row in rows if len(row.missing_from_source) == minimum
    ) if minimum is not None else ()
    grouped: dict[tuple[str, ...], list[object]] = defaultdict(list)
    for row in co_minimal:
        signature = tuple(sorted(
            full_witness_class_id(witness)
            for witness in row.missing_from_source
        ))
        grouped[signature].append(row)
    classes = []
    candidate_context: dict[str, str] = {}
    candidate_arm_coverage: dict[str, tuple[str, ...]] = {}
    for signature, members in sorted(grouped.items()):
        candidate_ids = tuple(sorted(row.candidate_id for row in members))
        cut_ids = tuple(sorted({cut_id for row in members
                                for cut_id in row.cut_ids}))
        contexts = tuple(sorted({
            stable_digest({
                "schema": "plan23_residual_required_context_v1",
                "required_witness_classes": [
                    full_witness_class_id(witness)
                    for witness in row.required_terms
                ],
                "source_owner_bindings": [
                    binding.to_data() for binding in row.source_present
                ],
            })
            for row in members
        }))
        for row in members:
            candidate_context[row.candidate_id] = stable_digest({
                "schema": "plan23_residual_required_context_v1",
                "required_witness_classes": [
                    full_witness_class_id(witness)
                    for witness in row.required_terms
                ],
                "source_owner_bindings": [
                    binding.to_data() for binding in row.source_present
                ],
            })
            candidate_arm_coverage[row.candidate_id] = tuple(sorted(
                set(row.cut_ids)
            ))
        payload = {
            "schema": "plan23_residual_companion_class_v1",
            "residual_full_witness_class_ids": list(signature),
            "candidate_ids": list(candidate_ids),
            "cut_ids": list(cut_ids),
            "required_context_ids": list(contexts),
        }
        classes.append({**payload, "class_id": stable_digest(payload)})
    class_rows = tuple(sorted(classes, key=lambda row: row["class_id"]))
    context_quotient_count = len({context for row in class_rows
                                  for context in row["required_context_ids"]})
    arm_coverage_quotient_count = len({tuple(row["cut_ids"])
                                       for row in class_rows})
    # A companion *family* is deliberately finer than any one projection.
    # Two candidates share a steering family only when the missing full
    # witness multiset, the literal required source context, and their arm
    # coverage all agree.  This prevents Decision E from declaring a unique
    # next atom merely because one lossy quotient happens to be singleton.
    family_groups: dict[
        tuple[tuple[str, ...], str, tuple[str, ...]], list[str]
    ] = defaultdict(list)
    for row in co_minimal:
        signature = tuple(sorted(
            full_witness_class_id(witness)
            for witness in row.missing_from_source
        ))
        family_groups[(
            signature,
            candidate_context[row.candidate_id],
            candidate_arm_coverage[row.candidate_id],
        )].append(row.candidate_id)
    families = []
    for (signature, context_id, cut_ids), candidate_ids in sorted(
        family_groups.items()
    ):
        family_payload = {
            "schema": "plan23_residual_companion_family_v1",
            "residual_full_witness_class_ids": list(signature),
            "required_context_id": context_id,
            "cut_ids": list(cut_ids),
            "candidate_ids": sorted(candidate_ids),
        }
        families.append({
            **family_payload,
            "family_id": stable_digest(family_payload),
        })
    families.sort(key=lambda row: row["family_id"])
    payload = {
        "schema": "plan23_residual_companion_atlas_v1",
        "synthesis_result_id": getattr(synthesis, "result_id"),
        "synthesis_complete": bool(getattr(synthesis, "complete")),
        "exact_target_candidate_count": len(exact_rows),
        "exact_residual_candidate_count": len(rows),
        "minimum_missing_companion_count": minimum,
        "co_minimal_candidate_count": len(co_minimal),
        "full_witness_quotient_count": len(class_rows),
        "context_quotient_count": context_quotient_count,
        "arm_coverage_quotient_count": arm_coverage_quotient_count,
        "co_minimal_family_count": len(families),
        "classes": list(class_rows),
        "families": families,
        "candidate_residual_rows": candidate_residual_rows,
    }
    return {**payload, "atlas_sha256": stable_digest(payload)}


def _operation_zero(operation: object) -> bool:
    return not add_sparse(
        term_sum(tuple(getattr(operation, "produced_terms"))),
        negate_sparse(term_sum(tuple(getattr(operation, "required_terms")))),
    )


def ambiguity_atlas(routes: object) -> dict[str, object]:
    """Extract a spanning set of exact same-prefix parse ambiguities."""

    bindings = {row.binding_id: row for row in getattr(routes, "bindings", ())}
    groups: dict[tuple[str, str], dict[str, object]] = defaultdict(dict)
    for replay in getattr(routes, "replays", ()):
        if replay.prefix_state_key_id is None:
            continue
        binding = bindings[replay.binding_id]
        groups[(replay.cut_id, replay.prefix_state_key_id)].setdefault(
            binding.supplier_id, binding,
        )
    rows = []
    for (cut_id, state_id), by_supplier in sorted(groups.items()):
        members = tuple(sorted(by_supplier.values(), key=lambda row: row.binding_id))
        if len(members) < 2:
            continue
        leader = members[0]
        for other in members[1:]:
            leader_required = tuple(
                witness
                for operation in leader.operation_sequence
                for witness in operation.required_terms
            )
            leader_produced = tuple(
                witness
                for operation in leader.operation_sequence
                for witness in operation.produced_terms
            )
            other_required = tuple(
                witness
                for operation in other.operation_sequence
                for witness in operation.required_terms
            )
            other_produced = tuple(
                witness
                for operation in other.operation_sequence
                for witness in operation.produced_terms
            )
            # Materialize P_leader - P_other as the literal equality
            #   leader.produced + other.required
            # = leader.required + other.produced.
            # Its zero boundary is recomputed from the actual factor-bearing
            # witnesses; it is not inferred from a stored flag or state ID.
            difference_produced = leader_produced + other_required
            difference_required = leader_required + other_produced
            difference_boundary = add_sparse(
                term_sum(difference_produced),
                negate_sparse(term_sum(difference_required)),
            )
            _require(
                all(_operation_zero(operation)
                    for operation in leader.operation_sequence
                    + other.operation_sequence)
                and not difference_boundary,
                "same-prefix ambiguity has a nonzero literal difference",
            )
            payload = {
                "schema": "plan23_prefix_ambiguity_v1",
                "cut_id": cut_id,
                "prefix_state_key_id": state_id,
                "binding_ids": [leader.binding_id, other.binding_id],
                "supplier_ids": [leader.supplier_id, other.supplier_id],
                "operation_sequences": [
                    [operation.operation_id
                     for operation in binding.operation_sequence]
                    for binding in (leader, other)
                ],
                "difference_required_witness_ids": sorted(
                    witness.term_sha256 for witness in difference_required
                ),
                "difference_produced_witness_ids": sorted(
                    witness.term_sha256 for witness in difference_produced
                ),
                "difference_boundary_nonzero_cell_count": len(
                    difference_boundary
                ),
                "coefficientwise_zero": True,
            }
            rows.append({**payload, "ambiguity_id": stable_digest(payload)})
    rows.sort(key=lambda row: row["ambiguity_id"])
    payload = {
        "schema": "plan23_ambiguity_atlas_v1",
        "route_campaign_id": getattr(routes, "campaign_id"),
        "spanning_relation_count": len(rows),
        "recursive_grammar_feed": False,
        "rows": rows,
    }
    return {**payload, "atlas_sha256": stable_digest(payload)}


def _dominates(left: Sequence[int], right: Sequence[int]) -> bool:
    return all(a <= b for a, b in zip(left, right, strict=True)) and any(
        a < b for a, b in zip(left, right, strict=True)
    )


def route_pareto_atlas(routes: object, cuts: object) -> dict[str, object]:
    """Retain ties within one literal cut/contract/cooutput context."""

    bindings = {row.binding_id: row for row in getattr(routes, "bindings", ())}
    cut_rows = tuple(getattr(cuts, "cuts", cuts))
    cut_by_id = {str(getattr(row, "cut_id")): row for row in cut_rows}
    candidates = []
    for replay in getattr(routes, "replays", ()):
        binding = bindings[replay.binding_id]
        cut_id = str(getattr(binding, "cut_id"))
        contract_id = str(getattr(binding, "contract_id"))
        _require(cut_id in cut_by_id,
                 "Pareto route refers to an unknown entrance cut")
        cut = cut_by_id[cut_id]
        cooutputs = tuple(getattr(cut, "visible_cooutput_terms", ()))
        cooutput_payload = {
            "schema": "plan23_entrance_cooutput_context_v1",
            "cut_id": cut_id,
            "visible_cooutput_witness_ids": sorted(
                row.term_sha256 for row in cooutputs
            ),
            "visible_cooutput_full_witness_class_ids": sorted(
                full_witness_class_id(row) for row in cooutputs
            ),
        }
        cooutput_context_id = stable_digest(cooutput_payload)
        supplier_family_id = str(getattr(binding.operation, "family_id"))
        descriptor = stable_digest({
            "schema": "plan23_route_pareto_context_v1",
            "supplier_family_id": supplier_family_id,
            "cut_id": cut_id,
            "contract_id": contract_id,
            "entrance_cooutput_context_id": cooutput_context_id,
        })
        vector = (
            int(binding.supplier_kind != "existing_service"),
            0,
            int(not replay.prefix_sealed_anchor_preserved),
            int(not replay.prefix_protected_m_preserved),
            len(replay.damaged_v_cells),
            1_000_000 if replay.result_weight is None else replay.result_weight,
            replay.peak_weight,
        )
        candidates.append((
            descriptor, vector, replay, binding, supplier_family_id,
            cut_id, contract_id, cooutput_context_id, cooutput_payload,
        ))
    retained = []
    for (descriptor, vector, replay, binding, supplier_family_id, cut_id,
         contract_id, cooutput_context_id, cooutput_payload) in candidates:
        if any(
            other_descriptor == descriptor and _dominates(other_vector, vector)
            for other_descriptor, other_vector, *_ in candidates
        ):
            continue
        payload = {
            "schema": "plan23_route_pareto_row_v1",
            "binding_id": binding.binding_id,
            "replay_id": replay.replay_id,
            "shell_descriptor": descriptor,
            "supplier_family_id": supplier_family_id,
            "cut_id": cut_id,
            "contract_id": contract_id,
            "entrance_cooutput_context_id": cooutput_context_id,
            "entrance_cooutput_context": cooutput_payload,
            "new_relation_count": vector[0],
            "unresolved_companion_count": vector[1],
            "sealed_anchor_damage": vector[2],
            "protected_m_owner_loss": vector[3],
            "damaged_old_V_count": vector[4],
            "result_weight": replay.result_weight,
            "peak_weight": vector[6],
        }
        retained.append({**payload, "row_id": stable_digest(payload)})
    retained.sort(key=lambda row: row["row_id"])
    payload = {
        "schema": "plan23_route_pareto_atlas_v1",
        "route_campaign_id": getattr(routes, "campaign_id"),
        "input_replay_count": len(candidates),
        "retained_count": len(retained),
        "scientific_ties_retained": True,
        "rows": retained,
    }
    return {**payload, "atlas_sha256": stable_digest(payload)}


__all__ = [
    "Plan23AnalysisError", "ambiguity_atlas", "residual_companion_atlas",
    "route_pareto_atlas",
]
