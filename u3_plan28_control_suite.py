"""Bounded positive and negative controls for Plan 28's causal port layer.

This module deliberately performs no search and opens none of the paused
Plan-27 databases.  It composes the genuine Plan-28 families, the established
flexible-lift theorem, and the small checksum-bound corpus teacher into one
deterministic Phase-3 gate.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from typing import Callable

from plan28_port_records import PortFamily, SymbolicRankOneTerm
from u3_branch import stable_digest
from u3_compiler import compile_columns
from u3_flexible_lift import (
    all_flexible_lift, split_nonzero, verify_flexible_lift,
)
from u3_plan28_controls import (
    EXPECTED_PIVOT_CELLS, NONCORNER_NONSCALE_SECTORS,
    block26_control_report, block26_shear_family, corpus_fixed_point_control,
    rectangular_sector_family,
)
from u3_plan14_blocks import (
    coordinate_block26_control, sheared_block26_control, verify_block_control,
)
from u3_plan28_decoder import (
    Plan28DecoderError, decode_observation, scalar_decoder,
    tagged_observation, verify_decoder,
)
from u3_plan28_ports import (
    Plan28PortError, find_profile_column, term_torus_family,
    verify_port_family,
)
from u3_search_check import DIRTY_EXPORT_FIXTURE


class Plan28ControlSuiteError(ValueError):
    """A Phase-3 control no longer establishes its declared exact claim."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28ControlSuiteError(message)


def _localization_contract(family: PortFamily) -> bool:
    """Check that every nonconstant factor denominator is explicitly open.

    The generic 221 term chart contains ``c/a``.  A visible identity pivot for
    ``a,b,c`` does not make that factor reconstruction global: ``a`` must
    remain a declared localization divisor and a nonzero chart condition.
    """

    declared = set(family.gauge_slice.localization_divisors)
    denominators = {
        value.denominator
        for term in family.terms
        for factor in term.factors
        for value in factor
        if not value.denominator.is_constant
    }
    _require(denominators <= declared,
             "a rational factor denominator is absent from the localization")
    _require(declared <= set(family.gauge_slice.nonzero_conditions),
             "a localization divisor is absent from the nonzero chart")
    return True


def _rejected(
    gate: str,
    action: Callable[[], object],
    error: type[BaseException],
    message_fragment: str,
) -> dict[str, object]:
    try:
        action()
    except error as exc:
        _require(message_fragment in str(exc),
                 f"{gate} reached the wrong rejection reason")
        return {
            "gate": gate,
            "rejected": True,
            "outer_id_recomputed": True,
            "exception_type": type(exc).__name__,
            "reason_contains": message_fragment,
        }
    raise Plan28ControlSuiteError(f"{gate} accepted its semantic mutation")


def _flexible_control() -> dict[str, object]:
    # First recover an arbitrary coefficient on a literal flexible 111 slot.
    family = term_torus_family(find_profile_column("111"))
    decoder = scalar_decoder(family)
    point = (Fraction(-7, 3),)
    recovered = decode_observation(
        family, decoder, tagged_observation(family, point),
    )
    _require(recovered == point and decoder.decoder_strength == "unimodular",
             "literal 111 scalar recovery failed")

    # Exercise the proven f=0/1/>=2 cellwise absorption cases directly.
    cases = (
        (Fraction(0), 0),
        (Fraction(5, 3), 1),
        (Fraction(0), 2),
        (Fraction(-1), 3),
    )
    splits = tuple(split_nonzero(total, count) for total, count in cases)
    _require(all(sum(values, start=Fraction(0)) == total
                 and len(values) == count and all(values)
                 for (total, count), values in zip(cases, splits)),
             "flexible nonzero splitting table failed")

    # The repository's established positive regression is overwhelmingly 111
    # (27 of 30 terms) and closes all 729 target coordinates exactly.
    lift = verify_flexible_lift(
        all_flexible_lift(DIRTY_EXPORT_FIXTURE),
        requested_indices=DIRTY_EXPORT_FIXTURE,
        known_terms={},
    )
    profiles = Counter(compile_columns()[index].profile
                       for index in DIRTY_EXPORT_FIXTURE)
    _require(profiles["111"] == 27 and lift.equations_verified == 729,
             "the established flexible absorption regression changed")
    return {
        "literal_profile": "111",
        "literal_column": family.terms[0].dictionary_column,
        "arbitrary_value": [point[0].numerator, point[0].denominator],
        "arbitrary_value_recovered": True,
        "decoder_strength": decoder.decoder_strength,
        "absorption_multiplicities_checked": [0, 1, 2, 3],
        "absorption_table_verified": True,
        "fixture_weight": len(DIRTY_EXPORT_FIXTURE),
        "fixture_111_terms": profiles["111"],
        "fixture_other_flexible_terms": len(DIRTY_EXPORT_FIXTURE)
        - profiles["111"],
        "assigned_occurrences": len(lift.occurrence_values),
        "equations_verified": lift.equations_verified,
        "exact_support_verified": lift.decomposition.is_nonzero_presentation,
        "lift_sha256": lift.lift_sha256,
    }


def _disjoint_sector_control() -> dict[str, object]:
    full = block26_shear_family()
    concatenated = scalar_decoder(full)
    mixed = (-2, -1, 1, 2, 3, -3)
    full_terms = {
        term.slot_id: specialized
        for term, specialized in zip(full.terms, full.specialize_terms(mixed))
    }
    local_embeddings = 0
    local_pivots = []
    for ordinal, sector in enumerate(NONCORNER_NONSCALE_SECTORS):
        local = rectangular_sector_family(sector)
        local_decoder = scalar_decoder(local)
        value = (mixed[ordinal],)
        _require(decode_observation(
            local, local_decoder, tagged_observation(local, value),
        ) == tuple(map(Fraction, value)),
                 "a rectangular-sector decoder failed")
        local_address = local_decoder.blocks[0].visible_rows[0][0][0]
        full_address = concatenated.blocks[ordinal].visible_rows[0][0][0]
        _require(local_address == full_address
                 and local_address.cell == EXPECTED_PIVOT_CELLS[sector],
                 "a local decoder window changed under disjoint composition")
        local_terms = local.specialize_terms(value)
        _require(all(full_terms[term.slot_id].factors == specialized.factors
                     for term, specialized in zip(local.terms, local_terms)),
                 "a rectangular family failed its full-block embedding")
        local_embeddings += 1
        local_pivots.append(local_address.cell)

    decoded = decode_observation(
        full, concatenated, tagged_observation(full, mixed),
    )
    _require(decoded == tuple(map(Fraction, mixed))
             and concatenated.interface_width == 1
             and concatenated.decoder_strength == "unimodular",
             "the six disjoint decoder windows did not concatenate")
    return {
        "sector_count": len(NONCORNER_NONSCALE_SECTORS),
        "local_decoder_count": len(NONCORNER_NONSCALE_SECTORS),
        "embedded_specializations_checked": local_embeddings,
        "concatenated_parameter_count": len(full.parameter_names),
        "concatenated_block_count": len(concatenated.blocks),
        "concatenated_interface_width": concatenated.interface_width,
        "concatenated_decoder_strength": concatenated.decoder_strength,
        "pivot_cells": local_pivots,
        "mixed_parameters_recovered": True,
    }


def _corpus_control(cache_dir: str | Path) -> dict[str, object]:
    raw = corpus_fixed_point_control(cache_dir)
    family = raw["family"]
    _require(isinstance(family, PortFamily)
             and verify_port_family(family)
             and raw["canonical_m2_target_verified"],
             "the selected corpus fixed-point teacher failed replay")
    return {
        "family_id": family.family_id,
        "family_sha256": family.family_sha256,
        "entry_id": raw["entry_id"],
        "corner_ordinal": raw["corner_ordinal"],
        "active_slot_count": raw["active_slot_count"],
        "pure_slot_count": raw["pure_slot_count"],
        "leaking_slot_count": raw["leaking_slot_count"],
        "decoder_strength": raw["decoder_strength"],
        "canonical_m2_target_verified": True,
        "exact_fixed_presentation_replayed": True,
        "parent_corpus_payload_sha256": raw["parent_corpus_payload_sha256"],
    }


def _block_controls() -> dict[str, object]:
    report = block26_control_report()
    coordinate = coordinate_block26_control()
    sheared = sheared_block26_control()
    _require(verify_block_control(coordinate)
             and verify_block_control(sheared)
             and coordinate.to_data()["equations_checked"] == 729
             and sheared.to_data()["equations_checked"] == 729,
             "a fixed block-26 endpoint failed exact replay")
    return {
        **report,
        "coordinate_equations_checked": 729,
        "sheared_equations_checked": 729,
    }


def _negative_controls() -> dict[str, object]:
    family = block26_shear_family()
    decoder = scalar_decoder(family)
    first = decoder.blocks[0]

    def pivot_mutation() -> object:
        bad = replace(first, matrix=(((-first.matrix[0][0]),),))
        mutated = replace(
            decoder, blocks=(bad,) + decoder.blocks[1:],
        )
        _ = mutated.decoder_sha256
        return verify_decoder(family, mutated)

    def orientation_mutation() -> object:
        address, coefficient = first.visible_rows[0][0]
        bad = replace(first, visible_rows=((((address, -coefficient),)),))
        mutated = replace(
            decoder, blocks=(bad,) + decoder.blocks[1:],
        )
        _ = mutated.decoder_sha256
        return verify_decoder(family, mutated)

    def offset_mutation() -> object:
        from plan28_port_records import RationalFunction

        bad = replace(first, corrections=(RationalFunction.constant(6, 1),))
        mutated = replace(
            decoder, blocks=(bad,) + decoder.blocks[1:],
        )
        _ = mutated.decoder_sha256
        return verify_decoder(family, mutated)

    def localization_mutation() -> object:
        source = term_torus_family(find_profile_column("221"))
        # Recompute the complete outer family record after falsely extending
        # its chart across a=0.  Rejection is by factor algebra, not its hash.
        bad_gauge = replace(
            source.gauge_slice,
            nonzero_conditions=source.gauge_slice.nonzero_conditions[1:],
            localization_divisors=(),
        )
        mutated = replace(source, gauge_slice=bad_gauge)
        _ = mutated.family_sha256
        verify_port_family(mutated)
        return _localization_contract(mutated)

    def physical_cooutput_mutation() -> object:
        source = family.terms[0]
        extra = SymbolicRankOneTerm(
            source.slot_id + ":unconsumed-physical-cooutput",
            source.factors,
            None,
        )
        mutated = replace(
            family,
            terms=family.terms + (extra,),
            oriented_slots=family.oriented_slots + ((extra.slot_id, 1),),
            physical_cooutput_slots=(extra.slot_id,),
        )
        _ = mutated.family_sha256
        return verify_port_family(mutated)

    rows = (
        _rejected("pivot_identity", pivot_mutation,
                  Plan28DecoderError, "identity"),
        _rejected("port_orientation", orientation_mutation,
                  Plan28DecoderError, "identity"),
        _rejected("affine_offset", offset_mutation,
                  Plan28DecoderError, "identity"),
        _rejected("localization_condition", localization_mutation,
                  Plan28ControlSuiteError, "denominator"),
        _rejected("physical_cooutput", physical_cooutput_mutation,
                  Plan28PortError, "exact boundary"),
    )
    return {
        "mutation_count": len(rows),
        "rejected_count": sum(bool(row["rejected"]) for row in rows),
        "all_rejected": all(bool(row["rejected"]) for row in rows),
        "rows": list(rows),
    }


def phase3_control_suite_report(
    cache_dir: str | Path = "/tmp/n3-cache",
) -> dict[str, object]:
    """Rebuild the complete bounded Phase-3 control gate."""

    flexible = _flexible_control()
    disjoint = _disjoint_sector_control()
    block = _block_controls()
    corpus = _corpus_control(cache_dir)
    negative = _negative_controls()
    complete = bool(
        flexible["arbitrary_value_recovered"]
        and flexible["absorption_table_verified"]
        and flexible["equations_verified"] == 729
        and disjoint["mixed_parameters_recovered"]
        and disjoint["embedded_specializations_checked"] == 6
        and block["coordinate_specialization_matches"]
        and block["sheared_specialization_matches"]
        and block["coordinate_equations_checked"] == 729
        and block["sheared_equations_checked"] == 729
        and block["mixed_equations_checked"] == 729
        and block["tagged_parameters_recovered"]
        and corpus["exact_fixed_presentation_replayed"]
        and negative["all_rejected"]
        and negative["rejected_count"] == 5
    )
    _require(complete, "Plan-28 Phase-3 control suite is incomplete")
    report: dict[str, object] = {
        "schema": "plan28_phase3_control_suite_v1",
        "bounded": True,
        "opens_plan27_databases": False,
        "flexible_111_and_absorption": flexible,
        "disjoint_rectangular_decoders": disjoint,
        "block26": block,
        "corpus_fixed_teacher": corpus,
        "negative_mutations": negative,
        "positive_729_replay_count": 4,
        "complete": complete,
    }
    report["report_sha256"] = stable_digest(report)
    return report


__all__ = [
    "Plan28ControlSuiteError", "phase3_control_suite_report",
]
