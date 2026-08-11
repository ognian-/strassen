"""Exact U3 hit gate and compact, versioned bounded-search result records."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import json
from typing import Callable, Sequence

from brent import check_brent, matrix_multiplication_target
from exact_linalg import BaseRing, Z
from gadget_universe import pop
from tensor_scheme import Decomposition, MatrixFormat
from u3_branch import stable_digest
from u3_completion import BoundedSearchOutcome


RESULT_SCHEMA_VERSION = 1
RESULT_KIND = "u3_bounded_search_result"
GF2 = BaseRing.prime_field(2)


class U3ResultError(ValueError):
    """A candidate gate or compact search result failed exact validation."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise U3ResultError(message)


def _json_data(value: object) -> object:
    """Convert a small typed certificate component to deterministic data."""

    if value is None or type(value) in (str, int, bool):
        return value
    if type(value) in (tuple, list):
        return [_json_data(item) for item in value]
    if type(value) is dict:
        return {str(key): _json_data(item) for key, item in value.items()}
    to_data = getattr(value, "to_data", None)
    if callable(to_data):
        return _json_data(to_data())
    # A charged dependency is commonly represented as a packed bit vector.
    if hasattr(value, "__dict__"):
        return {
            str(key): _json_data(item)
            for key, item in vars(value).items()
            if not str(key).startswith("_")
        }
    raise U3ResultError(f"cannot serialize certificate component {type(value).__name__}")


def _multiplicity_data(indices: Sequence[int]) -> tuple[list[int], int, bool, bool]:
    from u3_search import dictionary

    _, masks, goal, _ = dictionary()
    counts = [0] * 729
    for index in indices:
        value = masks[index]
        while value:
            bit = value & -value
            counts[bit.bit_length() - 1] += 1
            value ^= bit
    goal_clean = all(
        counts[coordinate] == 1
        for coordinate in range(729)
        if (goal >> coordinate) & 1
    )
    junk_clean = all(
        counts[coordinate] in (0, 2)
        for coordinate in range(729)
        if not ((goal >> coordinate) & 1)
    )
    q_goal = sum(
        (counts[coordinate] - 1) // 2
        for coordinate in range(729)
        if (goal >> coordinate) & 1
    )
    return counts, q_goal, goal_clean, junk_clean


def _typed_gf2_verification(indices: tuple[int, ...]) -> Decomposition:
    """Verify a dictionary hit through typed tensor expansion, not bit masks."""

    from u3_search import decomposition_from_indices

    source = decomposition_from_indices(indices, ring=GF2)
    target = matrix_multiplication_target(MatrixFormat(3, 3, 3), GF2)
    check = check_brent(source, target)
    _require(source.slot_count == len(indices) and source.is_nonzero_presentation,
             "typed U3 adapter changed the nonzero term locus")
    _require(check.valid and len(check.failing_coordinates) == 0,
             "candidate failed independent typed 729-coordinate GF(2) verification")
    return source


def _signed_decomposition_from_bits(
    indices: tuple[int, ...], entry_bits: int, entry_count: int
) -> Decomposition:
    from u3_search import decomposition_from_indices

    _require(type(entry_bits) is int and type(entry_count) is int
             and 0 <= entry_bits < (1 << entry_count),
             "clean sign solution entry bits are malformed")
    bits = tuple((entry_bits >> index) & 1 for index in range(entry_count))
    signs = tuple(-1 if value else 1 for value in bits)
    decomposition = decomposition_from_indices(indices, ring=Z, entry_signs=signs)
    check = check_brent(
        decomposition, matrix_multiplication_target(MatrixFormat(3, 3, 3), Z)
    )
    _require(check.valid and not check.failing_coordinates,
             "reconstructed clean signs fail exact 729-coordinate integral verification")
    return decomposition


def _lift_export(source: Decomposition, indices: tuple[int, ...]):
    from u3_lift import export_u3_lift_instance, u3_lift_chart_context

    support_digest = stable_digest({"u3_indices": list(indices)})
    context = u3_lift_chart_context(
        chart_id=f"u3-search-{support_digest[:20]}",
        provenance="canonical sorted U3 cap-two dictionary indices",
        support_cap=2,
        coverage_scope=(
            "one coefficientwise-verified fixed support; no population completeness claim"
        ),
    )
    return export_u3_lift_instance(source, context)


def _unit_lift_certificate(export: object, decomposition: Decomposition):
    from u3_lift import U3LiftCertificate, verify_u3_lift_certificate

    factors = tuple(tuple(tuple(int(value) for value in factor)
                          for factor in term.factors)
                    for term in decomposition.terms)
    certificate = U3LiftCertificate(
        export.export_sha256,
        "signed_incidence_exact_unit_reconstruction_v1",
        factors,
        (Fraction(1),) * decomposition.slot_count,
        export.chart_context,
    )
    verification = verify_u3_lift_certificate(export, certificate)
    _require(verification.equations_verified == 729
             and verification.exact_brent_verified,
             "second-path U3 lift-certificate verification was incomplete")
    return certificate, verification


@dataclass(frozen=True)
class CandidateGate:
    """A compact exact result plus optional typed objects for downstream use."""

    record: dict[str, object]
    gf2_source: Decomposition
    exact_realization: Decomposition | None = None
    lift_export: object | None = None

    def to_data(self) -> dict[str, object]:
        # Round-tripping through deterministic JSON also rejects accidental
        # non-serializable analysis objects from the compact result surface.
        return json.loads(json.dumps(
            self.record, sort_keys=True, separators=(",", ":"), ensure_ascii=True
        ))


def gate_candidate(
    indices: Sequence[int],
    *,
    dirty_solver: Callable[[object], object] | None = None,
) -> CandidateGate:
    """Run the exact GF(2) -> clean/dirty -> realization/export gate.

    Every input first passes both the bit-mask verifier and the independent
    typed 729-equation verifier.  Clean supports use the complete linear sign
    engine.  All-flexible dirty supports use their exact cellwise adapter;
    other dirty supports are export-only when no real adapter is supplied.
    Solver absence never becomes UNSAT or rational unliftability.
    """

    from u3_search import candidate_summary

    selected = tuple(indices)
    _require(selected == tuple(sorted(set(selected)))
             and all(type(value) is int and 0 <= value < 91_125 for value in selected),
             "gate indices must be sorted distinct U3 dictionary indices")
    summary = candidate_summary(selected)
    _require(summary["target_equal"] is True,
             "candidate failed complete dictionary-mask syndrome verification")
    source = _typed_gf2_verification(selected)
    counts, q_goal, goal_clean, junk_clean = _multiplicity_data(selected)
    clean = goal_clean and junk_clean
    histogram = Counter(counts)
    support_digest = stable_digest({"kind": "u3_fixed_support", "indices": list(selected)})
    base: dict[str, object] = {
        "schema_version": RESULT_SCHEMA_VERSION,
        "kind": "u3_candidate_gate",
        "support_sha256": support_digest,
        "indices": list(selected),
        "weight": len(selected),
        "rank": len(selected),
        "rank_field_status": "version_1_compatibility_alias_for_weight",
        "gf2_verification": {
            "dictionary_mask_coordinates_verified": 729,
            "typed_Brent_coordinates_verified": 729,
            "target_equal": True,
            "coefficient_field": "GF(2)",
        },
        "incidence": {
            "q_goal": q_goal,
            "goal_clean": goal_clean,
            "junk_clean": junk_clean,
            "clean": clean,
            "multiplicity_histogram": {
                str(key): value for key, value in sorted(histogram.items())
            },
        },
    }

    if clean:
        try:
            from signed_incidence import (
                construct_unit_realization,
                solve_clean_signs,
                system_from_cap2_indices,
                verify_charged_dependency,
            )
        except ImportError as exc:
            raise U3ResultError(
                "clean gate requires the reusable signed_incidence engine"
            ) from exc
        system = system_from_cap2_indices(3, selected)
        solution = solve_clean_signs(system, solver="occurrence")
        feasible = getattr(solution, "feasible", None)
        _require(type(feasible) is bool, "clean sign solver returned no exact verdict")
        common = {
            "solver": "signed_incidence.solve_clean_signs/occurrence",
            "system_digest": getattr(system, "system_digest", getattr(system, "digest", None)),
            "matrix_digest": getattr(solution, "matrix_digest", None),
            "row_order_digest": getattr(solution, "row_order_digest", None),
            "variable_order_digest": getattr(solution, "variable_order_digest", None),
            "linear_rank": getattr(solution, "rank", None),
        }
        if not feasible:
            dependency = getattr(solution, "charged_dependency", None)
            _require(dependency is not None,
                     "infeasible clean support omitted its charged dependency")
            verified = verify_charged_dependency(system, dependency)
            _require(verified is not False,
                     "clean charged dependency failed independent verification")
            common.update({
                "status": "verified_clean_unsignable",
                "charged_dependency": _json_data(dependency),
                "dependency_verified": True,
                "fixed_support_rational_liftable": False,
                "claim_scope": "this exact clean fixed support only",
                "proof_type": "charged_left_dependency_over_GF2",
            })
            base["realization_gate"] = common
            return CandidateGate(base, source)

        entry_bits = getattr(solution, "entry_bits", None)
        _require(type(entry_bits) is int and 0 <= entry_bits < (1 << system.E_dimension),
                 "feasible clean solution omitted canonical entry bits")
        signed = _signed_decomposition_from_bits(
            selected, entry_bits, system.E_dimension
        )
        # Exercise the generic constructor too; this is an API consistency
        # check, while the adapter reconstruction above is the independent
        # coefficientwise verification path retained in the result.
        constructed = construct_unit_realization(
            system, solution=solution, matrix_format=MatrixFormat(3, 3, 3)
        )
        _require(isinstance(constructed, Decomposition),
                 "unit realization constructor returned no typed decomposition")
        constructed_check = check_brent(
            constructed,
            matrix_multiplication_target(MatrixFormat(3, 3, 3), constructed.space.ring),
        )
        _require(constructed_check.valid,
                 "generic unit realization failed exact Brent verification")
        export = _lift_export(source, selected)
        certificate, verification = _unit_lift_certificate(export, signed)
        common.update({
            "status": "verified_clean_unit_realization",
            "entry_bits_hex": hex(entry_bits),
            "entry_variable_count": system.E_dimension,
            "entry_bit_order": "term_then_factor_A_B_C_then_sorted_support_entry",
            "integral_Brent_coordinates_verified": 729,
            "unit_magnitude": True,
            "fixed_support_rational_liftable": True,
            "lift_export_sha256": export.export_sha256,
            "lift_certificate_sha256": certificate.certificate_sha256,
            "lift_certificate_coordinates_verified": verification.equations_verified,
            "tensor_rank_claimed_exact": False,
        })
        base["realization_gate"] = common
        return CandidateGate(base, source, signed, export)

    # Flexible boxes carry no cross-cell Segre relation.  This exact adapter
    # closes the formerly export-only all-flexible dirty locus without making
    # any claim about dirty words containing a curvature-core term.
    from u3_compiler import compile_columns
    from u3_flexible_lift import FLEXIBLE_PROFILES, all_flexible_lift

    records = compile_columns()
    if all(records[index].profile in FLEXIBLE_PROFILES for index in selected):
        lifted = all_flexible_lift(selected)
        base["realization_gate"] = {
            "status": "verified_dirty_flexible_realization",
            "lane": "deterministic_cellwise_flexible_absorption",
            "lift_sha256": lifted.lift_sha256,
            "exact_rational_Brent_coordinates_verified": 729,
            "unit_coefficients": lifted.unit_coefficients,
            "fixed_support_rational_liftable": True,
            "general_dirty_lift_proved": False,
            "claim_scope": "this all-flexible fixed support word",
        }
        return CandidateGate(base, source, lifted.decomposition)

    # Dirty words retain nonlinear magnitude equations.  The current typed
    # exporter is deliberately positive-certificate-only.
    from u3_lift import U3LiftVerification, run_u3_lift

    export = _lift_export(source, selected)
    result = run_u3_lift(export, solver=dirty_solver)
    if isinstance(result, U3LiftVerification):
        realization_data = {
            "status": "verified_dirty_fixed_locus_realization",
            "lane": "named_adapter_positive_certificate",
            "solver_id": result.certificate.solver_id,
            "lift_export_sha256": export.export_sha256,
            "lift_certificate_sha256": result.certificate.certificate_sha256,
            "exact_rational_Brent_coordinates_verified": result.equations_verified,
            "unsat_proved": False,
            "general_rational_lift_proved": False,
            "claim_scope": "the current fixed signed-factor/rational-term-scalar locus",
        }
    else:
        absence = result.to_data()
        realization_data = {
            "status": "export_only",
            "lane": "dirty_fixed_locus_export_only",
            "lift_export_sha256": export.export_sha256,
            "source_sha256": export.source_sha256,
            "solver_id": None,
            "solver_unavailable": True,
            "unsat_proved": False,
            "rational_liftability": "unknown",
            "general_rational_lift_proved": False,
            "claim_scope": "the current fixed signed-factor/rational-term-scalar locus",
            "resource_usage": absence["resource_usage"],
            "replay": "rebuild canonical export from these sorted indices",
        }
    base["realization_gate"] = realization_data
    return CandidateGate(base, source, None, export)


@dataclass(frozen=True)
class SearchResultRecord:
    """Compact versioned record for one bounded structural search interval."""

    outcome: BoundedSearchOutcome
    gates: tuple[CandidateGate, ...]

    def __post_init__(self) -> None:
        _require(type(self.outcome) is BoundedSearchOutcome,
                 "search record requires a bounded search outcome")
        _require(type(self.gates) is tuple
                 and all(type(value) is CandidateGate for value in self.gates),
                 "search record gates must be exact CandidateGate values")
        expected = self.outcome.hits
        actual = tuple(tuple(gate.record["indices"]) for gate in self.gates)
        _require(actual == expected,
                 "search record gates do not match the exact returned hit order")

    def _payload(self) -> dict[str, object]:
        outcome = self.outcome.to_data()
        full_domain = bool(outcome["candidate_domain"]["full_dictionary"])
        no_hits = not self.gates
        completed_suffix = self.outcome.completed
        completed_whole_branch = self.outcome.completed_declared_branch_and_domain
        branch_exclusion = completed_whole_branch and full_domain and no_hits
        return {
            "schema_version": RESULT_SCHEMA_VERSION,
            "kind": RESULT_KIND,
            "branch": outcome["branch"],
            "candidate_domain": outcome["candidate_domain"],
            "work_interval": outcome["work_interval"],
            "pruning_counts": outcome["pruning_counts"],
            "pruning_scope": outcome["pruning_scope"],
            "hits": [gate.to_data() for gate in self.gates],
            "hit_count": len(self.gates),
            "unvisited_frontier": outcome["unvisited_frontier"],
            "claims": {
                "completed_declared_branch_and_domain": completed_whole_branch,
                "completed_remaining_suffix_from_start_cursor": completed_suffix,
                "branch_exclusion": branch_exclusion,
                "branch_exclusion_scope": (
                    self.outcome.branch.proof_scope if branch_exclusion else None
                ),
                "bounded_negative_experiment": no_hits and not branch_exclusion,
                "weight_exclusion_in_cap_two_chart": False,
                "weight_at_most_exclusion_in_cap_two_chart": False,
                "unrestricted_rational_rank_lower_bound": False,
                "tensor_rank_exactness_from_any_hit": False,
            },
        }

    @property
    def record_id(self) -> str:
        return stable_digest(self._payload())

    def to_data(self) -> dict[str, object]:
        data = self._payload()
        data["record_id"] = self.record_id
        return data

    def to_json(self) -> str:
        return json.dumps(
            self.to_data(), sort_keys=True, separators=(",", ":"), ensure_ascii=True
        )


def build_search_result(
    outcome: BoundedSearchOutcome,
    *,
    dirty_solver: Callable[[object], object] | None = None,
) -> SearchResultRecord:
    """Gate every bounded-search hit and construct its compact result record."""

    gates = tuple(gate_candidate(hit, dirty_solver=dirty_solver) for hit in outcome.hits)
    return SearchResultRecord(outcome, gates)


__all__ = [
    "RESULT_KIND",
    "RESULT_SCHEMA_VERSION",
    "CandidateGate",
    "SearchResultRecord",
    "U3ResultError",
    "build_search_result",
    "gate_candidate",
]
