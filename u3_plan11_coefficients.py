"""Plan-11 routing for literal ``8 nonlinear + 5 flexible`` words.

The algebraic machinery is shared with :mod:`u3_core_coefficients`; this
module supplies the strict Plan-11 partition, route order, and compact
concrete-preimage binding.  An affine separator is an exact negative only for
the one literal word/chart compiled here.  Finite sign or rational-grid misses
remain ``unknown``.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Sequence

from plan11_records import (
    Plan11CoefficientStatus,
    Plan11Manifest,
    Plan11SupportWitnessAddress,
)
from u3_anchor import anchored_roots, fixed_anchor
from u3_branch import stable_digest
from u3_compiler import compile_columns, raw_dictionary
from u3_core_coefficients import (
    CoefficientProbeResult,
    CoreCoefficientError,
    CoreCoefficientProblem,
    affine_separator_gate,
    all_one_gate,
    bounded_rational_probe,
    finite_sign_gate,
    verify_coefficient_problem,
)
from u3_j1m6 import core_at, problem_from_root
from u3_j1m8_factors import (
    PROFILE_ORDER,
    buffer_pair_factor,
    five_flexible_factor,
    profile_multiset,
    replay_flexible_witness,
)
from u3_j1m8_two_buffer import flexible_witness_at
from u3_plan11_core import Plan11CoreBucket
from u3_flexible_lift import verify_flexible_lift


PLAN11_NONLINEAR_COUNT = 8
PLAN11_FLEXIBLE_COUNT = 5
PLAN11_PARTITION = (PLAN11_NONLINEAR_COUNT, PLAN11_FLEXIBLE_COUNT)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise CoreCoefficientError(message)


def _is_digest(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def run_plan11_coefficient_routes(
    problem: CoreCoefficientProblem,
    *,
    maximum_rational_assignments: int = 100_000,
    allow_unsupported_control: bool = False,
) -> tuple[CoefficientProbeResult, ...]:
    """Run the ordered Plan-11 route bundle on one literal support word.

    Exact affine inconsistency is terminal.  Otherwise all-one absorption,
    the complete normalized sign slice, and the bounded exact rational grid
    are attempted in order.  A positive is also terminal; no later probe is
    needed to authenticate an already replayed 729-equation lift.
    """

    _require(
        type(problem) is CoreCoefficientProblem
        and problem.completion_partition == PLAN11_PARTITION,
        "Plan-11 coefficient routing requires the frozen 8+5 partition",
    )
    _require(
        type(allow_unsupported_control) is bool
        and (problem.support_verified or allow_unsupported_control),
        "Plan-11 coefficient routing requires a 729-bit support replay",
    )
    _require(
        type(maximum_rational_assignments) is int
        and maximum_rational_assignments > 0,
        "Plan-11 rational-probe cap must be positive",
    )

    affine = affine_separator_gate(problem)
    if affine.outcome == "negative":
        return (affine,)
    output = [affine]
    probes = (
        lambda: all_one_gate(problem),
        lambda: finite_sign_gate(problem),
        lambda: bounded_rational_probe(
            problem, maximum_assignments=maximum_rational_assignments
        ),
    )
    for probe in probes:
        result = probe()
        output.append(result)
        if result.outcome == "positive":
            break
    return tuple(output)


def plan11_coefficient_outcome(
    results: Sequence[CoefficientProbeResult],
) -> str:
    """Collapse a valid route prefix to ``positive/negative/unknown``."""

    typed = tuple(results)
    _require(
        typed and all(type(item) is CoefficientProbeResult for item in typed),
        "Plan-11 coefficient results are empty or untyped",
    )
    routes = tuple(item.route for item in typed)
    full_order = (
        "affine_separator",
        "all_one",
        "finite_sign",
        "rational_probe",
    )
    _require(routes == full_order[: len(routes)],
             "Plan-11 coefficient routes are reordered or have a gap")
    positives = tuple(item for item in typed if item.outcome == "positive")
    negatives = tuple(item for item in typed if item.outcome == "negative")
    _require(len(positives) <= 1 and len(negatives) <= 1,
             "Plan-11 coefficient bundle has conflicting terminal results")
    if negatives:
        _require(len(typed) == 1 and negatives[0].route == "affine_separator",
                 "only the leading affine separator may be terminal negative")
        return "negative"
    if positives:
        _require(typed[-1] is positives[0]
                 and positives[0].lift is not None
                 and positives[0].lift.equations_verified == 729,
                 "Plan-11 positive is not the terminal replayed route")
        return "positive"
    _require(routes == full_order,
             "a nonterminal route prefix cannot be reported unknown")
    return "unknown"


def plan11_attempt_data(
    problem: CoreCoefficientProblem,
    results: Sequence[CoefficientProbeResult],
    *,
    manifest_id: str,
    support_witness_sha256: str,
    concrete_preimage_sha256: str,
    root_sha256: str,
    allow_unsupported_control: bool = False,
) -> dict[str, object]:
    """Bind one route bundle to one word and one concrete compressed preimage."""

    _require(
        type(problem) is CoreCoefficientProblem
        and problem.completion_partition == PLAN11_PARTITION,
        "Plan-11 attempt record requires an 8+5 coefficient problem",
    )
    verify_coefficient_problem(problem)
    _require(
        type(allow_unsupported_control) is bool
        and (problem.support_verified or allow_unsupported_control),
        "scientific Plan-11 attempts require verified GF(2) support",
    )
    for label, value in (
        ("manifest", manifest_id),
        ("support witness", support_witness_sha256),
        ("concrete preimage", concrete_preimage_sha256),
        ("root", root_sha256),
    ):
        _require(_is_digest(value), f"Plan-11 {label} digest is malformed")

    typed = tuple(results)
    outcome = plan11_coefficient_outcome(typed)
    positive = next((item for item in typed if item.outcome == "positive"), None)
    affine = problem.affine
    payload: dict[str, object] = {
        "schema": "plan11_coefficient_attempt_v1",
        "manifest_id": manifest_id,
        "support_witness_sha256": support_witness_sha256,
        "concrete_preimage_sha256": concrete_preimage_sha256,
        "root_sha256": root_sha256,
        "word": list(problem.word),
        "nonlinear_indices": list(problem.nonlinear_indices),
        "flexible_indices": list(problem.flexible_indices),
        "completion_partition": list(PLAN11_PARTITION),
        "ratio_count": problem.ratio_count,
        "support_verified": problem.support_verified,
        "unsupported_control": not problem.support_verified,
        "affine": {
            "row_count": len(affine.rows),
            "column_count": len(affine.occurrence_order),
            "rank": affine.solution.rank,
            "consistent": affine.solution.consistent,
            "kernel_dimension": len(affine.solution.kernel),
            "f1_cell_count": len(affine.f1_cells),
            "separator_present": affine.solution.separator is not None,
        },
        "routes": [
            {
                "route": result.route,
                "outcome": result.outcome,
                "reason": result.reason,
                "assignments_tested": result.assignments_tested,
                "grid_exhausted": result.grid_exhausted,
                "lift_sha256": (
                    None if result.lift is None else result.lift.lift_sha256
                ),
                "equations_verified": (
                    0 if result.lift is None else result.lift.equations_verified
                ),
            }
            for result in typed
        ],
        "outcome": outcome,
        "positive_lift_sha256": (
            None if positive is None or positive.lift is None
            else positive.lift.lift_sha256
        ),
        # One affine separator can exclude this literal chart.  It says
        # nothing about other concrete core/pair preimages in the same binary
        # mask bucket.
        "negative_scope": (
            "one_literal_concrete_preimage_chart"
            if outcome == "negative" and problem.support_verified else None
        ),
        "general_rational_unsat_claimed": (
            outcome == "negative" and problem.support_verified
        ),
    }
    payload["attempt_id"] = stable_digest(payload)
    return payload


def _fraction_data(value: Fraction) -> list[int]:
    return [value.numerator, value.denominator]


def replay_plan11_coefficient_binding(
    witness: Plan11SupportWitnessAddress,
    problem: CoreCoefficientProblem,
    *,
    maximum_flexible_transitions: int = 100_000_000,
) -> bool:
    """Replay a persisted C/Z/F address into its literal ``8+5`` problem.

    The bridge reconstructs the core ordinal, compressed bucket, pair cursor,
    flexible cursor, word, and 729-bit target from the live dictionaries.  A
    digest is checked only after these literal objects have been rebuilt.
    """

    _require(type(witness) is Plan11SupportWitnessAddress
             and type(problem) is CoreCoefficientProblem,
             "coefficient binding needs a typed witness and problem")
    _require(type(maximum_flexible_transitions) is int
             and maximum_flexible_transitions > 0,
             "coefficient binding transition cap must be positive")
    root = anchored_roots()[witness.root_ordinal]
    compiled = problem_from_root(root)
    _require(
        witness.root_sha256 == root.root_sha256
        and witness.problem_sha256 == compiled.problem_sha256
        and witness.fixed_columns
        == tuple(sorted(fixed_anchor().indices + root.seed_indices)),
        "coefficient witness is foreign to the live anchored root",
    )
    _require(
        problem.word == witness.word
        and problem.fixed.anchor_indices == fixed_anchor().indices
        and problem.fixed.seed_indices == root.seed_indices
        and problem.nonlinear_indices
        == tuple(sorted(witness.port_columns + witness.buffer_columns))
        and problem.flexible_indices == tuple(sorted(witness.flexible_columns))
        and problem.completion_partition == PLAN11_PARTITION
        and problem.support_verified,
        "coefficient problem is not the witness's verified literal 8+5 chart",
    )
    verify_coefficient_problem(problem)

    core = core_at(compiled, witness.core_ordinal)
    _require(
        core.columns == witness.port_columns
        and core.goals == witness.port_goals
        and core.rho_mask == witness.rho_mask
        and witness.core_preimage_index == 0,
        "coefficient witness core cursor no longer reconstructs its tuple",
    )
    bucket = Plan11CoreBucket(
        core.problem_sha256, core.root_ordinal, tuple(sorted(core.goals)),
        core.rho_mask, core.rho_mask.bit_count(), core.nu_222,
        tuple(choice.profile for choice in core.choices),
        witness.core_bucket_multiplicity, core.ordinal, core.columns,
        core.goals, core.core_sha256,
    )
    _require(bucket.bucket_sha256 == witness.core_bucket_sha256,
             "coefficient witness core bucket digest does not replay")

    pair_factor = buffer_pair_factor(compiled.root_ordinal, witness.buffer_goals)
    selected = []
    for goal, column, mask in zip(
        witness.buffer_goals, witness.buffer_columns, witness.buffer_masks
    ):
        domain = (pair_factor.left_buffers if goal == pair_factor.goals[0]
                  else pair_factor.right_buffers)
        item = next((candidate for candidate in domain
                     if candidate.column == column), None)
        _require(item is not None and item.junk_mask == mask,
                 "coefficient witness buffer is absent from its literal factor")
        selected.append(item)
    profiles = profile_multiset(item.profile for item in selected)
    nu_222 = profiles[PROFILE_ORDER.index("222")]
    pair_rows = pair_factor.query(
        witness.pair_xor_mask, nu_222=nu_222, profiles=profiles,
    )
    pair_count = sum(row.multiplicity for row in pair_rows)
    _require(pair_count == witness.pair_bucket_multiplicity,
             "coefficient witness pair multiplicity changed")
    concrete_pairs = tuple(
        pair
        for row in pair_rows
        for pair in pair_factor.iter_concrete_pairs(
            row.key, max_pairs=row.multiplicity,
        )
    )
    _require(
        witness.pair_preimage_index < len(concrete_pairs)
        and tuple(item.column for item in concrete_pairs[
            witness.pair_preimage_index
        ]) == witness.buffer_columns,
        "coefficient witness pair cursor reconstructs another preimage",
    )

    flexible = five_flexible_factor(compiled, witness.flexible_goals)
    coefficient = flexible.query(witness.flexible_syndrome_mask)
    _require(
        coefficient is not None
        and coefficient.solution_count == witness.flexible_solution_count,
        "coefficient witness flexible coefficient changed",
    )
    reconstructed_flexible = flexible_witness_at(
        flexible, witness.flexible_syndrome_mask,
        witness.flexible_preimage_index,
        max_transitions=maximum_flexible_transitions,
    )
    _require(reconstructed_flexible == witness.flexible_columns,
             "coefficient witness flexible cursor reconstructs another tuple")
    replay_flexible_witness(
        flexible.domains, witness.flexible_syndrome_mask,
        witness.flexible_columns,
    )

    records = compile_columns()
    expansion = 0
    for column in witness.word:
        expansion ^= records[column].expansion_mask
    _, _, target, _ = raw_dictionary()
    replay_sha256 = stable_digest({
        "schema": "plan11_campaign_target_replay_v1",
        "word": list(witness.word),
        "target_cells": [cell for cell in range(729)
                         if target & (1 << cell)],
    })
    _require(expansion == target
             and replay_sha256 == witness.target_replay_sha256,
             "coefficient witness failed its literal 729-bit target replay")
    return True


def coefficient_status_from_routes(
    manifest: Plan11Manifest,
    witness: Plan11SupportWitnessAddress,
    problem: CoreCoefficientProblem,
    results: Sequence[CoefficientProbeResult],
    *,
    maximum_flexible_transitions: int = 100_000_000,
) -> Plan11CoefficientStatus:
    """Construct an atlas status only after exact support-preimage replay."""

    _require(type(manifest) is Plan11Manifest,
             "coefficient status needs the live Plan-11 manifest")
    replay_plan11_coefficient_binding(
        witness, problem,
        maximum_flexible_transitions=maximum_flexible_transitions,
    )
    typed = tuple(results)
    outcome = plan11_coefficient_outcome(typed)
    terminal = typed[-1]
    assignments = sum(item.assignments_tested for item in typed)
    if outcome == "positive":
        _require(terminal.lift is not None,
                 "positive coefficient route lost its lift")
        _require(terminal.lift.indices == witness.word,
                 "positive coefficient lift belongs to another support word")
        _require(
            tuple(column for column, _ in terminal.core_terms)
            == problem.nonlinear_indices,
            "positive coefficient route does not cover the nonlinear chart",
        )
        known_terms = dict(problem.fixed.term_map)
        known_terms.update(terminal.core_terms)
        verify_flexible_lift(
            terminal.lift,
            requested_indices=problem.word,
            known_terms=known_terms,
        )
        proof_sha256 = terminal.lift.lift_sha256
        reason = None
        equations_verified = terminal.lift.equations_verified
        scope_complete = False
        localization_complete = False
    elif outcome == "negative":
        affine = problem.affine
        separator = affine.solution.separator
        _require(separator is not None,
                 "negative coefficient route lost its charged separator")
        proof_sha256 = stable_digest({
            "schema": "plan11_literal_affine_separator_v1",
            "manifest_id": manifest.manifest_id,
            "witness_id": witness.witness_id,
            "concrete_preimage_sha256": witness.concrete_preimage_sha256,
            "word": list(problem.word),
            "occurrence_order": [list(row) for row in affine.occurrence_order],
            "equation_cells": list(affine.equation_cells),
            "rows": [[_fraction_data(value) for value in row]
                     for row in affine.rows],
            "rhs": [_fraction_data(value) for value in affine.rhs],
            "f1_cells": list(affine.f1_cells),
            "localization_rows": [
                [_fraction_data(value) for value in row]
                for row in affine.localization_rows
            ],
            "localization_rhs": [
                _fraction_data(value) for value in affine.localization_rhs
            ],
            "separator": [_fraction_data(value) for value in separator],
        })
        reason = terminal.reason
        equations_verified = 0
        # The equality system is necessary before localization.  Its charged
        # inconsistency therefore excludes this entire normalized concrete
        # chart, not a finite sample of it.
        scope_complete = True
        localization_complete = True
    else:
        proof_sha256 = None
        reason = terminal.reason
        equations_verified = 0
        scope_complete = False
        localization_complete = False
    return Plan11CoefficientStatus(
        witness.witness_id,
        witness.support_word_sha256,
        witness.concrete_preimage_sha256,
        outcome,
        terminal.route,
        reason,
        proof_sha256,
        equations_verified,
        assignments,
        scope_complete,
        localization_complete,
    )


__all__ = [
    "PLAN11_FLEXIBLE_COUNT",
    "PLAN11_NONLINEAR_COUNT",
    "PLAN11_PARTITION",
    "coefficient_status_from_routes",
    "plan11_attempt_data",
    "plan11_coefficient_outcome",
    "replay_plan11_coefficient_binding",
    "run_plan11_coefficient_routes",
]
