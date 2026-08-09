#!/usr/bin/env python3
"""Plan-5 Phase-6 classification assembly and exact coverage report factory."""

from __future__ import annotations

import argparse
import ctypes
from hashlib import sha256
import json
import os
from pathlib import Path
import secrets
import select
import stat
import struct

from classification_common import (
    LEDGER_SCHEMA, MAX_PHASE6_JSON_BYTES, canonical_sha256, ledger_entry,
    normalize_json, phase6_row_index,
)
from gf2_exhaustion import DEFAULT_CERTIFICATE, verify_certificate
from gf2_tangent_stabilizer import build_report as tangent_report
from k33_reconstruction import build_report as k33_report
from n3_cross_corpus import build_report as n3_cross_report
from n3_degeneration_probe import build_report as n3_degeneration_report
from q_classification_attempts import build_report as q_attempt_report


ROOT = Path(__file__).resolve().parent
TAXONOMY = ROOT / "registry_taxonomy.json"
DEFAULT_COVERAGE = ROOT / "classification_coverage.json"
DEFAULT_REPORT = ROOT / "evidence" / "p5-phase-6-classification-assemblies.json"
_PATH_TYPE = type(Path("."))
_IN_MODIFY = 0x00000002
_IN_ATTRIB = 0x00000004
_IN_CLOSE_WRITE = 0x00000008
_IN_MOVED_FROM = 0x00000040
_IN_MOVED_TO = 0x00000080
_IN_CREATE = 0x00000100
_IN_DELETE = 0x00000200
_IN_DELETE_SELF = 0x00000400
_IN_MOVE_SELF = 0x00000800
_IN_Q_OVERFLOW = 0x00004000
_IN_IGNORED = 0x00008000
_INOTIFY_EVENT = struct.Struct("iIII")
_INSTALL_FATAL_EVENT_MASK = (
    _IN_DELETE_SELF | _IN_MOVE_SELF | _IN_Q_OVERFLOW | _IN_IGNORED
)
_INSTALL_WATCH_MASK = (
    _IN_MODIFY | _IN_ATTRIB | _IN_CLOSE_WRITE | _IN_MOVED_FROM
    | _IN_MOVED_TO | _IN_CREATE | _IN_DELETE | _IN_DELETE_SELF
    | _IN_MOVE_SELF
)
MAX_CACHED_RECOVERY_ATTEMPTS = 3
MAX_PROVISIONAL_INSPECTION_ATTEMPTS = 3


class AssemblyError(ValueError):
    """A Phase-6 assembly, terminal, or coverage ledger is inconsistent."""


class _CachedRecoveryFailure(AssemblyError):
    """Terminal recovery failed without any currently verified safe state."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssemblyError(message)


TERMINALS = {
    "P5-GENERALIZED-THETA-ONLY/GF2": "THM",
    "P5-GLOBAL-STRASSEN-CLASSIFICATION/GF2": "THM",
    "P5-INTRINSIC-RANK-EXACT-VALUE/GF2": "ENG_COMPLETE",
    "P5-INTRINSIC-RANK7-LOWER-BOUND/GF2": "THM",
    "P5-PROJECTIVE-REALIZATION-RIGIDITY/GF2": "THM",
    "P5-PROJECTIVE-REALIZATION-RIGIDITY/Q-ATTEMPT": "EXP_INCONCLUSIVE",
    "P5-RANK7-CASE-EXHAUSTION/GF2": "THM",
    "P5-RLE6-EXHAUSTIVE-INFEASIBILITY/GF2": "THM",
    "P5-SCALAR-UNIQUENESS-ALL-REALIZATIONS/GF2": "THM",
    "P5-SCALAR-UNIQUENESS-ALL-REALIZATIONS/Q-ATTEMPT": "EXP_INCONCLUSIVE",
    "P5-UNIVERSAL-SUBSTITUTION-ELIMINATION/U2-GF2-RLE6-ESSENTIAL": "THM",
    "P5-UNIVERSAL-SUBSTITUTION-ELIMINATION/U2-Q-THETA-SIGN-CUBE": "THM",
    "RR-FOUNDATION-FULL-STABILIZER/GF2-AMBIENT-POINT": "THM-NEG",
    "RR-FOUNDATION-FULL-STABILIZER/GF2-FAITHFUL-ACTION": "THM",
    "RR-FOUNDATION-GENERAL-LIFTING/N3-CORPUS": "EXP_INCONCLUSIVE",
    "RR-FOUNDATION-INVARIANT-COMPLETENESS/GF2": "THM",
    "RR-P0-CENSUS-MODULI/U2-GF2-FULL-STABILIZER-ORBITS": "THM",
    "RR-P0-SIGNED-GRAM-DESCENT/Q-RECORDED-SANDWICH-ORBIT": "THM-NEG",
    "RR-P2-UNLABELED-K33-RECONSTRUCTION": "THM",
    "RR-P3-GENERAL-FINITE-NORMAL-FORM/GF2K-N2": "EXP_INCONCLUSIVE",
    "RR-P4-USEFUL-DEGENERATIONS/N3-CORPUS-BOUNDED": "EXP_INCONCLUSIVE",
    "RR-P5-TANGENT-STABILIZER-DECOMPOSITION": "THM-NEG",
    "RR-P5-TANGENT-STABILIZER-DECOMPOSITION/GF2-RECOMPUTED-KERNEL": "THM-NEG",
    "RR-P5-TANGENT-STABILIZER-DECOMPOSITION/GF2-PRESENTATION-STABILIZER-KERNEL": "THM",
    "RR-P6-COMPLETE-DEGENERATION-NEIGHBORHOOD/N3-BOUNDED": "EXP_INCONCLUSIVE",
    "RR-P6-RANK23-LANDSCAPE/N3-PINNED-FOUR": "EXP_INCONCLUSIVE",
    "RR-P6-RATIONAL-PAIRWISE-RELATIONS/N3-PINNED-CORPUS": "EXP_INCONCLUSIVE",
    "RR-P6-REMAINING-EXACT-Q-TANGENTS/N3-CORPUS": "EXP_INCONCLUSIVE",
    "RR-P6-STRUCTURED-U3-ISD-LIFT": "EXP_INCONCLUSIVE",
}


EXACT_NEGATIVE_ROWS = {
    "RR-FOUNDATION-FULL-STABILIZER/GF2-AMBIENT-POINT",
    "RR-P0-SIGNED-GRAM-DESCENT/Q-RECORDED-SANDWICH-ORBIT",
    "RR-P5-TANGENT-STABILIZER-DECOMPOSITION",
    "RR-P5-TANGENT-STABILIZER-DECOMPOSITION/GF2-RECOMPUTED-KERNEL",
}


def _ledger_fields(
    row_id: str, branch: str, terminal: str,
    u3_branch: dict[str, object] | None = None,
) -> tuple[str, str | None, list[str], list[str]]:
    if row_id == "RR-P0-CENSUS-MODULI/U2-GF2-FULL-STABILIZER-ORBITS":
        if branch == "R7":
            return "exact-positive", None, ["36 unordered presentations; one faithful-action orbit"], []
        return "exact-positive", None, [f"complete rank-{branch[1:]} census has orbit_count=0"], []
    if row_id == "P5-UNIVERSAL-SUBSTITUTION-ELIMINATION/U2-GF2-RLE6-ESSENTIAL":
        return "exact-positive", None, [f"universal elimination holds vacuously: the complete essential {branch} presentation universe is empty"], []
    if row_id == "RR-P6-STRUCTURED-U3-ISD-LIFT":
        require(type(u3_branch) is dict and u3_branch.get("branch") == branch,
                f"U3 coverage branch {branch} lacks its detailed report binding")
        dumer = u3_branch.get("dumer_p1_trial")
        require(type(dumer) is dict,
                f"U3 coverage branch {branch} lacks its p=1 trial")
        available = dumer.get("birthday_collisions_available")
        checked = dumer.get("birthday_collisions_checked")
        unvisited = dumer.get("birthday_collisions_unvisited")
        visit_cap = dumer.get("birthday_collision_visit_cap")
        cap_reached = dumer.get("birthday_collision_visit_cap_reached")
        require(all(type(value) is int for value in (
                    available, checked, unvisited, visit_cap))
                and type(cap_reached) is bool
                and available == checked + unvisited
                and checked == min(available, visit_cap)
                and cap_reached == (available > visit_cap),
                f"U3 coverage branch {branch} has inconsistent collision accounting")
        accounting = (
            f"p1_collision_accounting available={available} checked={checked} "
            f"unvisited={unvisited} visit_cap={visit_cap} "
            f"cap_reached={'true' if cap_reached else 'false'}"
        )
        if branch == "111-WLE23":
            return "exact-negative", None, [
                "729 coordinate-basis columns force the unique target word of weight 27",
                accounting,
            ], []
        frontier = [
            "mixed-profile source words of weights 3 through 23",
            "Dumer p>=2 and additional information sets",
            "mandatory signed-Q lift for every future hit",
        ]
        if unvisited:
            frontier.insert(0, f"p1_unvisited_collisions={unvisited}")
        return (
            "capped-inconclusive",
            "complete global W1/W2 search plus exactly one p=0 and one deterministic 16-bit-window p=1 Dumer trial; "
            + accounting
            + "; hard ceiling 2^28 Dumer trials and 4 GiB resident memory per branch",
            ["all 91,125 global columns checked at W1/W2; p=0/p=1 best verified weights exceed 23", accounting],
            frontier,
        )
    if row_id in {
        "P5-PROJECTIVE-REALIZATION-RIGIDITY/Q-ATTEMPT",
        "P5-SCALAR-UNIQUENESS-ALL-REALIZATIONS/Q-ATTEMPT",
    }:
        if branch == "EACH-PREREGISTERED-Q-CHART":
            return "exact-positive", None, ["one admitted Strassen chart; 18 circuit blocks/72 scalars; scalar ranks 7/7; identity residual"], []
        return (
            "capped-inconclusive",
            "one preregistered Q chart; at most 384 realization blocks and 448 scalar cells",
            ["admitted chart count 1; uncovered chart count is not known finite"],
            ["every rational projective chart and residual orbit outside the admitted Strassen chart"],
        )
    if row_id == "RR-P0-SIGNED-GRAM-DESCENT/Q-RECORDED-SANDWICH-ORBIT":
        if branch == "CORRELATED-SIGN-GAUGE-CLASSES":
            return "exact-positive", None, ["all 4^7 correlated product-one sign gauges preserve expanded term tensors"], []
        return "exact-negative", None, ["exact same-locus sandwich generator changes the coefficient-overlap Gram; inverse branch returns the mismatch"], []
    if row_id == "RR-P5-TANGENT-STABILIZER-DECOMPOSITION":
        if branch == "AMBIENT-STABILIZER":
            return "exact-positive", None, ["1,296 distinct typed target-fixing action maps; generator closure verified"], []
        if branch == "JACOBIAN-KERNEL":
            return "exact-positive", None, ["original and moved Jacobians both rank/nullity 61/23"], []
        return "exact-negative", None, ["mover sends basis 0 to 0x9d, failing original Jacobian rows 32,35,44,47"], []
    if row_id == "RR-P5-TANGENT-STABILIZER-DECOMPOSITION/GF2-RECOMPUTED-KERNEL":
        return "exact-negative", None, ["the full ambient action transports K_X to K_gX and does not act on one persisted K_X"], []
    if row_id == "RR-FOUNDATION-FULL-STABILIZER/GF2-AMBIENT-POINT":
        return "exact-negative", None, ["the declared 2,592 premise collapses to exactly 1,296 distinct all-64-basis induced maps; the extra order-two descriptor is not a distinct faithful tensor action; all 1,296 maps fix the typed target"], []
    if row_id == "RR-FOUNDATION-GENERAL-LIFTING/N3-CORPUS":
        return (
            "capped-inconclusive",
            "per source: one checksum-bound 23-slot integral payload required; zero payloads available, zero 729-equation parent checks, zero downstream predicate executions",
            [f"source branch {branch} is pinned; exact preregistration declares 2,048 simultaneous subset records/6,147 factor-rank queries, 621 projective scalars, 27 typed coordinate restrictions, 1,656 factor-minor records, 6,619,239 restricted seven-slot direct-summand/theta candidates, one GF(2) sieve, and one exact-Q tangent certificate"],
            ["all 2,048 simultaneous subset records and 6,147 factor-rank queries", "all 621 projective scalars", "all 27 typed coordinate restrictions", "all 1,656 factor-minor records", "all 6,619,239 restricted seven-slot direct-summand/theta candidates", "the one GF(2) sieve and one exact-Q tangent certificate after integral-parent verification"],
        )
    if row_id in {
        "RR-P4-USEFUL-DEGENERATIONS/N3-CORPUS-BOUNDED",
        "RR-P6-COMPLETE-DEGENERATION-NEIGHBORHOOD/N3-BOUNDED",
    }:
        return (
            "capped-inconclusive",
            "four preregistered Laurent shapes and exactly 8,586 parameter branches per source; coefficients/exponents/leading orders in the recorded finite domains; zero executed because zero coefficient payloads are available offline",
            [f"branch {branch}: manifest identity checked; executed parameter branches 0/8,586"],
            ["all 8,586 source-bound Laurent action/limit branches and their negative controls"],
        )
    if row_id == "RR-P6-RANK23-LANDSCAPE/N3-PINNED-FOUR":
        cap = ("four pinned sources; zero offline coefficient payloads" if branch != "ALL-SIX-PAIRS"
               else "six declared pairs; zero source-bound exact comparisons")
        frontier = (["exact per-source factor profiles, projective fingerprint, 27 coordinate restrictions, 1,656 minor records, 6,619,239 restricted direct-summand/theta candidates, GF(2) sieve, and tangent certificate"]
                    if branch != "ALL-SIX-PAIRS" else
                    ["all six exact rational equivalence or separation comparisons"])
        return "capped-inconclusive", cap, [f"manifest branch {branch} is pinned but source-gated"], frontier
    if row_id == "RR-P6-RATIONAL-PAIRWISE-RELATIONS/N3-PINNED-CORPUS":
        return "capped-inconclusive", "six declared source pairs; zero pairs with both coefficient payloads offline", [f"pair {branch} source hashes are pinned"], ["exact Q equivalence or inequivalence witness for this pair"]
    if row_id == "RR-P6-REMAINING-EXACT-Q-TANGENTS/N3-CORPUS":
        return "capped-inconclusive", "four pinned schemes; zero exact-Q tangent certificates recomputed offline; per scheme sparse caps: Jacobian nnz 20,000, echelon nnz 250,000, row/scalar updates 12,000,000/160,000,000, scalar bits 4,096, dependency vectors/nnz/bits 128/100,000/4,096, four named primes", [f"branch {branch} stops at the unavailable coefficient payload before consuming the sparse cap"], ["exact Q Jacobian rank and quotient-tangent certificate under the preregistered cap"]
    if row_id == "RR-P3-GENERAL-FINITE-NORMAL-FORM/GF2K-N2":
        required = "34,992,000" if branch == "K2-GF4" else "263,473,523,712 exhaustive action states"
        return "capped-inconclusive", "250,000 canonicalization-frontier states or 3,600 CPU seconds per field branch; the state preflight fired before enumeration, so zero CPU seconds were consumed and the CPU cap was unused", [f"direct row-action normal-form algorithm requires {required} before row comparisons"], ["every state beyond 250,000 in the exact exhaustive algorithm; the 3,600-second execution branch was not entered after state-cap preflight"]
    if terminal == "EXP_INCONCLUSIVE":
        raise AssemblyError(f"EXP branch lacks an exact ledger factory: {row_id}/{branch}")
    if row_id in EXACT_NEGATIVE_ROWS:
        return "exact-negative", None, [f"exact counterexample/obstruction for {branch}"], []
    exact_evidence = {
        "P5-GENERALIZED-THETA-ONLY/GF2": "all 36 classified presentations pass all three 128-entry theta rank tables",
        "P5-GLOBAL-STRASSEN-CLASSIFICATION/GF2": "rank<=6 empty; rank7 has 36 presentations, one faithful orbit, complete realization/scalar atlas",
        "P5-INTRINSIC-RANK-EXACT-VALUE/GF2": "complete lower certificate and coefficientwise seven-term Strassen upper witness",
        "P5-INTRINSIC-RANK7-LOWER-BOUND/GF2": "flattening plus complete quotient line/plane obstruction certificate",
        "P5-PROJECTIVE-REALIZATION-RIGIDITY/GF2": "36 cases, four pivot charts of sizes 8/4/2/1, and 36 strict residual witness chains",
        "P5-RANK7-CASE-EXHAUSTION/GF2": "all 854,628 residue-spanned candidate quotient three-spaces recorded and checked; exactly 36 are feasible rank-7 solutions",
        "P5-RLE6-EXHAUSTIVE-INFEASIBILITY/GF2": "r<4 flattening; r=4 zero-bucket; complete line/plane histograms for r=5/6",
        "P5-SCALAR-UNIQUENESS-ALL-REALIZATIONS/GF2": "all 36 cases have scalar ranks 7/7 and unique all-one vector; gauge torus order one",
        "P5-UNIVERSAL-SUBSTITUTION-ELIMINATION/U2-Q-THETA-SIGN-CUBE": "2,187 assignments and 15,309 literal restricted-scalar pivot evaluations; every pivot has 729 +1 passes and no 0/-1 pass, while the unique globally compatible assignment is all-one",
        "RR-FOUNDATION-FULL-STABILIZER/GF2-FAITHFUL-ACTION": "1,296 distinct all-64 typed basis maps; target fixing and generator closure",
        "RR-FOUNDATION-INVARIANT-COMPLETENESS/GF2": "the complete 36-presentation universe is one faithful-action orbit; invariant tuple=(rank7, theta triple, unique K3,3, scalar all-one), stabilizer order36; oriented data is not applicable over GF(2)",
        "RR-P2-UNLABELED-K33-RECONSTRUCTION": "36 cases; complete cross-case isomorphisms; 1,296 factor/automorphism transports",
        "RR-P5-TANGENT-STABILIZER-DECOMPOSITION/GF2-PRESENTATION-STABILIZER-KERNEL": "36 distinct kernel maps; homomorphism law; fixed histogram; Burnside 235,112",
    }
    return "exact-positive", None, [exact_evidence.get(row_id, f"exact complete certificate for {branch}")], []


def build_coverage(q_attempts: dict[str, object]) -> dict[str, object]:
    taxonomy = phase6_row_index(TAXONOMY)
    require(set(taxonomy) == set(TERMINALS) and len(taxonomy) == 29,
            "Phase-6 terminal map does not equal the exact 29-row taxonomy domain")
    require(type(q_attempts) is dict
            and type(q_attempts.get("structured_u3_isd_frontier")) is dict
            and type(q_attempts["structured_u3_isd_frontier"].get("branches"))
                is list,
            "Phase-6 coverage lacks the detailed U3 report")
    u3_records = q_attempts["structured_u3_isd_frontier"]["branches"]
    u3_by_branch = {
        record["branch"]: record for record in u3_records
        if type(record) is dict and type(record.get("branch")) is str
    }
    require(len(u3_by_branch) == len(u3_records) == 8,
            "detailed U3 branch report is omitted or duplicated")
    records = []
    for row_id in sorted(taxonomy):
        row = taxonomy[row_id]
        terminal = TERMINALS[row_id]
        require(terminal in row["allowed_terminal_states"],
                f"terminal {terminal} is illegal for {row_id}")
        coverage = row["coverage"]
        branch_ids = coverage["branch_ids"]
        require(type(branch_ids) is list and branch_ids,
                f"taxonomy row {row_id} has no branch domain")
        for branch in branch_ids:
            u3_branch = (u3_by_branch.get(branch)
                         if row_id == "RR-P6-STRUCTURED-U3-ISD-LIFT"
                         else None)
            disposition, cap, evidence, unexplored = _ledger_fields(
                row_id, branch, terminal, u3_branch)
            records.append(ledger_entry(
                row_id=row_id,
                universe_id=coverage["universe_id"],
                branch_id=branch,
                disposition=disposition,
                cap=cap,
                evidence=evidence + [f"terminal={terminal}"],
                unexplored=unexplored,
            ))
    expected_pairs = {
        (row_id, branch)
        for row_id, row in taxonomy.items()
        for branch in row["coverage"]["branch_ids"]
    }
    actual_pairs = {(record["row_id"], record["branch_id"]) for record in records}
    require(actual_pairs == expected_pairs and len(actual_pairs) == len(records),
            "Phase-6 coverage ledger omits, duplicates, or invents a taxonomy branch")
    return {
        "schema": LEDGER_SCHEMA,
        "plan": "plan-5.md",
        "phase": 6,
        "row_count": len(taxonomy),
        "branch_record_count": len(records),
        "terminal_map": dict(sorted(TERMINALS.items())),
        "records": records,
    }


def build_report() -> dict[str, object]:
    gf2 = verify_certificate(DEFAULT_CERTIFICATE)
    tangent = tangent_report()
    k33 = k33_report()
    q_attempts = q_attempt_report()
    n3_cross = n3_cross_report()
    n3_degeneration = n3_degeneration_report()
    coverage = build_coverage(q_attempts)

    require(gf2["rank_at_most_6_presentations"] == 0
            and gf2["rank_7_unordered_presentations"] == 36
            and gf2["rank_7_declared_action_orbits"] == 1,
            "GF(2) classification exhaustion summary changed")
    require(tangent["faithful_target_action_order"] == 1296
            and tangent["faithful_action_distinct_linear_map_count"] == 1296
            and tangent["presentation_stabilizer_order"] == 36
            and tangent["kernel_vector_orbit_count"] == 235_112,
            "GF(2) action/tangent assembly summary changed")
    require(k33["classification_cases"] == 36
            and k33["transport_checks"] == 1296,
            "K3,3 reconstruction coverage changed")
    atlas = q_attempts["gf2_realization_scalar_atlas"]
    require(atlas["presentation_cases"] == 36
            and atlas["pivot_chart_sizes"] == [8, 4, 2, 1]
            and atlas["seven_slot_projective_gauge_torus_order"] == 1,
            "GF(2) realization/scalar atlas summary changed")
    require(q_attempts["q_theta_sign_cube_substitution"]["assignment_pivot_evaluations"]
            == 15_309,
            "Q theta sign-cube coverage changed")
    n3_sources = n3_cross["sources"]
    require(type(n3_sources) is list and len(n3_sources) == 4
            and all(source["preregistered_source_bound_predicates"]
                    ["bounded_simultaneous_factor_rank_profile"]
                    ["factor_rank_queries_declared_total"] == 6_147
                    and source["preregistered_source_bound_predicates"]
                    ["projective_chart_fingerprint"]
                    ["normalized_projective_scalars_declared"] == 621
                    and source["preregistered_source_bound_predicates"]
                    ["coordinate_222_restriction_predicate"]
                    ["cartesian_restriction_records_declared"] == 27
                    and source["preregistered_source_bound_predicates"]
                    ["bounded_factor_matroid_minor_profile"]
                    ["minor_full_ground_rank_records_declared"] == 1_656
                    and source["preregistered_source_bound_predicates"]
                    ["restricted_seven_slot_direct_summand_and_theta"]
                    ["candidate_pairs_declared"] == 6_619_239
                    for source in n3_sources)
            and n3_cross["pair_count"] == 6
            and n3_degeneration["source_payloads_available"] == 0,
            "N3 honest source-gate summary changed")

    payload = {
        "schema_version": 1,
        "schema": "P5-PHASE-6-CLASSIFICATION-ASSEMBLIES-V1",
        "deliverable_id": "P5A-CLASSIFICATION-ASSEMBLIES",
        "phase": 6,
        "state": "in_progress",
        "candidate_for_independent_review": True,
        "generated_on": "2026-08-08",
        "coverage": coverage,
        "assemblies": {
            "gf2_exhaustion": gf2,
            "gf2_action_and_tangent": tangent,
            "gf2_k33_reconstruction": k33,
            "q_and_finite_attempts": q_attempts,
            "n3_cross_corpus": n3_cross,
            "n3_degenerations": n3_degeneration,
        },
        "review_ids": [],
        "aggregate_evidence_created": False,
        "waiver": None,
        "nonclaims": [
            "no maximal parent is closed by a restricted child",
            "no external N3 observation is promoted without redistributable source bytes",
            "no 2,592-element faithful action is asserted",
            "no review, phase aggregate, or completion state is fabricated",
        ],
    }
    payload["payload_sha256_without_self"] = canonical_sha256(payload)
    return payload


def _file_identity(
    metadata: os.stat_result,
) -> tuple[int, int, int, int, int]:
    return (
        metadata.st_dev, metadata.st_ino, metadata.st_size,
        metadata.st_mtime_ns, metadata.st_ctime_ns,
    )


def _directory_entry_status(directory_fd: int, name: str) -> os.stat_result | None:
    try:
        return os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise AssemblyError(f"cannot inspect atomic JSON destination: {exc}") from exc


def _same_file_snapshot(
    left: os.stat_result, right: os.stat_result,
) -> bool:
    return (_file_identity(left) == _file_identity(right)
            and stat.S_ISREG(left.st_mode) and stat.S_ISREG(right.st_mode))


def _inspect_provisional_artifact_once(
    directory_fd: int,
    name: str,
    expected_identity: tuple[int, int] | None,
) -> tuple[str, bool]:
    """Describe a created name without inferring ownership from its spelling."""

    require(type(directory_fd) is int
            and type(name) is str and bool(name)
            and (expected_identity is None
                 or (type(expected_identity) is tuple
                     and len(expected_identity) == 2
                     and all(type(value) is int
                             for value in expected_identity))),
            "provisional atomic JSON artifact inputs are malformed")

    def uninspectable(detail: object) -> tuple[str, bool]:
        return (f"{name}:provisional-uninspectable:{detail}", True)

    try:
        initial = _directory_entry_status(directory_fd, name)
    except (AssemblyError, OSError) as exc:
        return uninspectable(f"{type(exc).__name__}:{exc}")
    if initial is None:
        return (f"{name}:provisional-absent", False)
    initial_detail = (
        f"dev={initial.st_dev}:ino={initial.st_ino}:"
        f"mode={stat.S_IMODE(initial.st_mode):#o}:size={initial.st_size}"
    )
    if not stat.S_ISREG(initial.st_mode):
        return (
            f"{name}:provisional-observed-unverified:{initial_detail}:"
            "sha256=unavailable-nonregular",
            True,
        )

    flags = (os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
             | getattr(os, "O_NOFOLLOW", 0))
    descriptor: int | None = None
    try:
        descriptor = os.open(name, flags, dir_fd=directory_fd)
        opened_before = os.fstat(descriptor)
        named_before = _directory_entry_status(directory_fd, name)
        require(named_before is not None
                and _same_file_snapshot(opened_before, named_before)
                and _same_file_snapshot(named_before, initial),
                "provisional atomic JSON name changed before readback")
        require(opened_before.st_size <= MAX_PHASE6_JSON_BYTES,
                "provisional atomic JSON artifact exceeds its read cap")
        chunks: list[bytes] = []
        remaining = opened_before.st_size
        while remaining > 0:
            requested = min(65_536, remaining)
            chunk = os.read(descriptor, requested)
            require(type(chunk) is bytes and bool(chunk)
                    and len(chunk) <= requested,
                    "provisional atomic JSON read was truncated or malformed")
            chunks.append(chunk)
            remaining -= len(chunk)
        eof = os.read(descriptor, 1)
        require(type(eof) is bytes and eof == b"",
                "provisional atomic JSON read found bytes past declared size")
        opened_after = os.fstat(descriptor)
        named_after = _directory_entry_status(directory_fd, name)
        require(named_after is not None
                and _same_file_snapshot(opened_before, opened_after)
                and _same_file_snapshot(opened_after, named_after),
                "provisional atomic JSON name changed during readback")
        payload = b"".join(chunks)
        require(len(payload) == opened_before.st_size,
                "provisional atomic JSON byte count changed")
        identity = (named_after.st_dev, named_after.st_ino)
        if expected_identity is None:
            classification = "provisional-observed-unverified"
        elif identity == expected_identity:
            classification = "provisional-verified-current"
        else:
            classification = (
                "provisional-identity-name-changed:"
                f"expected_dev={expected_identity[0]}:"
                f"expected_ino={expected_identity[1]}"
            )
        description = (
            f"{name}:{classification}:dev={named_after.st_dev}:"
            f"ino={named_after.st_ino}:"
            f"mode={stat.S_IMODE(named_after.st_mode):#o}:"
            f"size={named_after.st_size}:"
            f"sha256={sha256(payload).hexdigest()}"
        )
    except (AssemblyError, OSError) as exc:
        description, _ = uninspectable(
            f"{type(exc).__name__}:{exc}:{initial_detail}")
        return (description, True)
    finally:
        if descriptor is not None:
            try:
                os.close(descriptor)
            except OSError:
                pass
    return (description, True)


def _inspect_provisional_artifact(
    directory_fd: int,
    name: str,
    expected_identity: tuple[int, int] | None,
) -> tuple[str, bool]:
    """Boundedly retry a read-only provisional-name classification."""

    failures: list[str] = []
    for _ in range(MAX_PROVISIONAL_INSPECTION_ATTEMPTS):
        try:
            description, outstanding = _inspect_provisional_artifact_once(
                directory_fd, name, expected_identity)
        except BaseException as exc:
            description = (
                f"{name}:provisional-uninspectable:"
                f"{type(exc).__name__}:{exc}")
            outstanding = True
        if ":provisional-uninspectable:" not in description:
            return description, outstanding
        failures.append(description)
    return (
        f"{name}:provisional-uninspectable-after-"
        f"{MAX_PROVISIONAL_INSPECTION_ATTEMPTS}:"
        + " | ".join(failures),
        True,
    )


def _require_destination_identity(
    directory_fd: int,
    destination_name: str,
    expected: os.stat_result | None,
) -> os.stat_result | None:
    """Perform the last descriptor-relative identity check before install."""

    current = _directory_entry_status(directory_fd, destination_name)
    if expected is None:
        require(current is None,
                "atomic JSON destination appeared before installation")
        return None
    require(current is not None and _same_file_snapshot(current, expected),
            "atomic JSON destination changed before installation")
    return current


def _require_temporary_snapshot(
    directory_fd: int,
    temporary_name: str,
    expected: os.stat_result,
) -> os.stat_result:
    """Bind the watched install to the complete flushed temporary snapshot."""

    current = _directory_entry_status(directory_fd, temporary_name)
    require(current is not None and _same_file_snapshot(current, expected),
            "atomic JSON temporary changed before publication")
    return current


def _opened_parent_status_for_reconciliation(
    directory_fd: int, boundary: str,
) -> os.stat_result:
    """Read the descriptor half of one named-parent observation."""

    require(type(directory_fd) is int
            and type(boundary) is str and bool(boundary),
            "atomic JSON parent-reconciliation boundary is malformed")
    try:
        return os.fstat(directory_fd)
    except OSError as exc:
        raise AssemblyError(
            f"cannot inspect opened atomic JSON parent at {boundary}: {exc}") \
            from exc


def _require_parent_path_identity(
    parent_path: Path, directory_fd: int, *,
    boundary: str = "intermediate-race-detection",
) -> os.stat_result:
    require(type(parent_path) is _PATH_TYPE and type(directory_fd) is int
            and type(boundary) is str and bool(boundary),
            "atomic JSON parent-reconciliation inputs are malformed")
    try:
        named = parent_path.lstat()
    except OSError as exc:
        raise AssemblyError(
            f"cannot reconcile atomic JSON parent pathname: {exc}") from exc
    opened = _opened_parent_status_for_reconciliation(
        directory_fd, boundary)
    require(stat.S_ISDIR(named.st_mode) and not stat.S_ISLNK(named.st_mode)
            and stat.S_ISDIR(opened.st_mode)
            and (named.st_dev, named.st_ino) == (opened.st_dev, opened.st_ino),
            "atomic JSON parent pathname no longer names the opened directory "
            f"at {boundary}")
    return opened


def _read_install_watch_events(
    watch_fd: int, *, wait_for_events: bool = False,
) -> list[tuple[int, int, int, bytes]]:
    events: list[tuple[int, int, int, bytes]] = []
    if wait_for_events:
        try:
            readable, _, _ = select.select([watch_fd], [], [], 1.0)
        except (OSError, ValueError) as exc:
            raise AssemblyError(
                f"cannot poll atomic replacement event watch: {exc}") from exc
        require(readable == [watch_fd],
                "atomic replacement event watch produced no bounded result")
    while True:
        try:
            raw = os.read(watch_fd, 65_536)
        except BlockingIOError:
            break
        except OSError as exc:
            raise AssemblyError(
                f"cannot read atomic replacement event watch: {exc}") from exc
        require(bool(raw), "atomic replacement event watch closed unexpectedly")
        position = 0
        while position < len(raw):
            require(len(raw) - position >= _INOTIFY_EVENT.size,
                    "atomic replacement event record is truncated")
            watch_id, mask, cookie, name_size = _INOTIFY_EVENT.unpack_from(
                raw, position)
            position += _INOTIFY_EVENT.size
            require(name_size <= len(raw) - position,
                    "atomic replacement event name is truncated")
            encoded_name = raw[position:position + name_size].split(b"\0", 1)[0]
            position += name_size
            events.append((watch_id, mask, cookie, encoded_name))
            require(len(events) <= 256,
                    "atomic replacement event watch exceeded its hard cap")
    return events


def _open_install_watch(
    parent_path: Path, directory_fd: int,
) -> tuple[int, int]:
    """Bind a fail-closed name-event watch to the verified real parent."""

    require(type(parent_path) is _PATH_TYPE and type(directory_fd) is int,
            "atomic replacement event-watch inputs are malformed")
    try:
        named_before = parent_path.lstat()
        opened_before = os.fstat(directory_fd)
    except OSError as exc:
        raise AssemblyError(
            f"cannot inspect atomic replacement event-watch parent: {exc}") from exc
    require(stat.S_ISDIR(named_before.st_mode)
            and not stat.S_ISLNK(named_before.st_mode)
            and stat.S_ISDIR(opened_before.st_mode)
            and (named_before.st_dev, named_before.st_ino)
                == (opened_before.st_dev, opened_before.st_ino),
            "atomic replacement event-watch parent is not the opened directory")
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        initialize = libc.inotify_init1
        add_watch = libc.inotify_add_watch
        initialize.argtypes = [ctypes.c_int]
        initialize.restype = ctypes.c_int
        add_watch.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_uint32]
        add_watch.restype = ctypes.c_int
    except (AttributeError, OSError, TypeError) as exc:
        raise AssemblyError(
            "atomic replacement event watch is unavailable on this platform") from exc
    ctypes.set_errno(0)
    watch_fd = initialize(
        getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_CLOEXEC", 0))
    if watch_fd < 0:
        error = ctypes.get_errno()
        raise AssemblyError(
            "cannot initialize atomic replacement event watch: "
            f"{os.strerror(error)}")
    try:
        ctypes.set_errno(0)
        watch_id = add_watch(
            watch_fd, os.fsencode(parent_path), _INSTALL_WATCH_MASK)
        if watch_id < 0:
            error = ctypes.get_errno()
            raise AssemblyError(
                "cannot bind atomic replacement event watch: "
                f"{os.strerror(error)}")
        try:
            named_after = parent_path.lstat()
            opened_after = os.fstat(directory_fd)
        except OSError as exc:
            raise AssemblyError(
                f"cannot reconcile atomic replacement watch parent: {exc}") from exc
        require(stat.S_ISDIR(named_after.st_mode)
                and not stat.S_ISLNK(named_after.st_mode)
                and stat.S_ISDIR(opened_after.st_mode)
                and (named_after.st_dev, named_after.st_ino)
                    == (opened_after.st_dev, opened_after.st_ino)
                and (opened_after.st_dev, opened_after.st_ino)
                    == (opened_before.st_dev, opened_before.st_ino),
                "atomic replacement event-watch parent changed during binding")
        require(_read_install_watch_events(watch_fd) == [],
                "atomic replacement parent changed while binding its event watch")
        return watch_fd, watch_id
    except BaseException:
        try:
            os.close(watch_fd)
        except OSError:
            pass
        raise


def _require_install_watch_events(
    watch_fd: int,
    watch_id: int,
    temporary_name: str,
    destination_name: str,
) -> None:
    events = _read_install_watch_events(watch_fd, wait_for_events=True)
    require(events
            and all(event_watch_id == watch_id
                    and not event_mask & _INSTALL_FATAL_EVENT_MASK
                    for event_watch_id, event_mask, _, _ in events),
            "atomic replacement event watch failed or overflowed")
    moved_from = [
        (cookie, name) for _, mask, cookie, name in events
        if mask == _IN_MOVED_FROM
    ]
    moved_to = [
        (cookie, name) for _, mask, cookie, name in events
        if mask == _IN_MOVED_TO
    ]
    require(len(moved_from) == len(moved_to) >= 1
            and len(moved_from) + len(moved_to) == len(events)
            and all(cookie > 0 and name == os.fsencode(temporary_name)
                    for cookie, name in moved_from)
            and all(cookie > 0 and name == os.fsencode(destination_name)
                    for cookie, name in moved_to)
            and sorted(cookie for cookie, _ in moved_from)
                == sorted(cookie for cookie, _ in moved_to),
            "atomic replacement observed an intervening directory-name update")


def _require_fresh_install_watch_events(
    watch_fd: int,
    watch_id: int,
    temporary_name: str,
    destination_name: str,
) -> None:
    del temporary_name
    events = _read_install_watch_events(watch_fd, wait_for_events=True)
    expected = [
        (watch_id, _IN_CREATE, 0, os.fsencode(destination_name)),
    ]
    require(events == expected,
            "fresh atomic hardlink publication observed unexpected activity")


def _write_all(descriptor: int, payload: bytes) -> None:
    view = memoryview(payload)
    position = 0
    try:
        while position < len(view):
            written = os.write(descriptor, view[position:])
            if type(written) is not int or written <= 0:
                raise AssemblyError("atomic JSON write made no forward progress")
            position += written
    except OSError as exc:
        raise AssemblyError(f"atomic JSON write failed: {exc}") from exc


def _verified_temporary_snapshot(
    descriptor: int, payload: bytes,
) -> os.stat_result:
    """Establish exact canonical content and return its complete snapshot."""

    require(type(descriptor) is int and type(payload) is bytes
            and len(payload) <= MAX_PHASE6_JSON_BYTES,
            "atomic JSON temporary verification inputs are malformed")
    try:
        before = os.fstat(descriptor)
        require(stat.S_ISREG(before.st_mode)
                and before.st_size == len(payload),
                "atomic JSON temporary is incomplete or nonregular")
        position = os.lseek(descriptor, 0, os.SEEK_SET)
        require(type(position) is int and position == 0,
                "atomic JSON temporary readback seek was inexact")
        chunks: list[bytes] = []
        remaining = len(payload)
        while remaining > 0:
            chunk = os.read(descriptor, min(65_536, remaining))
            require(type(chunk) is bytes and bool(chunk)
                    and len(chunk) <= remaining,
                    "atomic JSON temporary readback was truncated")
            chunks.append(chunk)
            remaining -= len(chunk)
        eof = os.read(descriptor, 1)
        require(type(eof) is bytes and eof == b"",
                "atomic JSON temporary readback found trailing bytes")
        after = os.fstat(descriptor)
    except OSError as exc:
        raise AssemblyError(
            f"cannot verify atomic JSON temporary content: {exc}") from exc
    require(_same_file_snapshot(before, after)
            and after.st_size == len(payload),
            "atomic JSON temporary changed during exact readback")
    require(b"".join(chunks) == payload,
            "atomic JSON temporary content is not canonical")
    return after


def _open_cached_rollback(
    directory_fd: int,
    backup_name: str,
    expected: os.stat_result,
) -> tuple[int, bytes]:
    """Pin and boundedly cache the pre-replacement artifact."""

    flags = (os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
             | getattr(os, "O_NOFOLLOW", 0))
    try:
        descriptor = os.open(backup_name, flags, dir_fd=directory_fd)
    except OSError as exc:
        raise AssemblyError(
            f"cannot open atomic JSON rollback snapshot: {exc}") from exc
    try:
        before = os.fstat(descriptor)
        named_before = _directory_entry_status(directory_fd, backup_name)
        require(named_before is not None
                and _same_file_snapshot(before, named_before)
                and _same_file_snapshot(named_before, expected),
                "atomic JSON rollback snapshot changed while opening")
        chunks: list[bytes] = []
        total = 0
        while total <= MAX_PHASE6_JSON_BYTES:
            chunk = os.read(
                descriptor,
                min(65_536, MAX_PHASE6_JSON_BYTES + 1 - total),
            )
            require(type(chunk) is bytes,
                    "atomic JSON rollback snapshot read is malformed")
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
        require(total <= MAX_PHASE6_JSON_BYTES,
                "previous atomic JSON artifact exceeds its rollback byte cap")
        after = os.fstat(descriptor)
        named_after = _directory_entry_status(directory_fd, backup_name)
        require(named_after is not None
                and _same_file_snapshot(before, after)
                and _same_file_snapshot(after, named_after),
                "atomic JSON rollback snapshot changed while caching")
        return descriptor, b"".join(chunks)
    except OSError as exc:
        try:
            os.close(descriptor)
        except OSError:
            pass
        raise AssemblyError(
            f"cannot cache atomic JSON rollback snapshot: {exc}") from exc
    except BaseException:
        try:
            os.close(descriptor)
        except OSError:
            pass
        raise


def _refresh_open_rollback_snapshot(
    descriptor: int,
) -> tuple[os.stat_result, bytes]:
    """Boundedly refresh a still-pinned old inode after concurrent activity."""

    require(type(descriptor) is int,
            "open atomic JSON rollback descriptor is malformed")
    try:
        before = os.fstat(descriptor)
        require(stat.S_ISREG(before.st_mode),
                "open atomic JSON rollback descriptor is nonregular")
        require(os.lseek(descriptor, 0, os.SEEK_SET) == 0,
                "open atomic JSON rollback refresh seek was inexact")
        chunks: list[bytes] = []
        total = 0
        while total <= MAX_PHASE6_JSON_BYTES:
            chunk = os.read(
                descriptor,
                min(65_536, MAX_PHASE6_JSON_BYTES + 1 - total),
            )
            require(type(chunk) is bytes,
                    "open atomic JSON rollback refresh read is malformed")
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
        require(total <= MAX_PHASE6_JSON_BYTES,
                "refreshed atomic JSON rollback exceeds its byte cap")
        after = os.fstat(descriptor)
    except OSError as exc:
        raise AssemblyError(
            f"cannot refresh open atomic JSON rollback snapshot: {exc}") from exc
    require(_same_file_snapshot(before, after),
            "open atomic JSON rollback changed during bounded refresh")
    return after, b"".join(chunks)


def _close_rollback_snapshot(descriptor: int) -> None:
    """Close the pinned old-byte descriptor after its link is removed."""

    require(type(descriptor) is int,
            "atomic JSON rollback snapshot descriptor is malformed")
    try:
        os.close(descriptor)
    except OSError as exc:
        raise AssemblyError(
            f"cannot close atomic JSON rollback snapshot: {exc}") from exc


def _require_named_recovery_snapshot(
    directory_fd: int,
    recovery_name: str,
    expected: os.stat_result,
) -> os.stat_result:
    """Carry a verified recovery snapshot to its replacement boundary."""

    named = _directory_entry_status(directory_fd, recovery_name)
    require(named is not None and _same_file_snapshot(named, expected)
            and stat.S_IMODE(named.st_mode) == stat.S_IMODE(expected.st_mode),
            "atomic JSON recovery file changed before restoration")
    return named


def _replace_verified_recovery(
    directory_fd: int,
    recovery_name: str,
    destination_name: str,
) -> None:
    """Publish one continuity-verified recovery inode descriptor-relatively."""

    require(type(directory_fd) is int
            and type(recovery_name) is str and bool(recovery_name)
            and type(destination_name) is str and bool(destination_name),
            "atomic JSON recovery replacement inputs are malformed")
    try:
        os.replace(
            recovery_name, destination_name,
            src_dir_fd=directory_fd, dst_dir_fd=directory_fd,
        )
    except OSError as exc:
        raise AssemblyError(
            f"cannot restore cached atomic JSON artifact: {exc}") from exc


def _verified_named_recovery_artifact(
    directory_fd: int,
    recovery_name: str,
    expected_identity: tuple[int, int],
    expected_snapshot: os.stat_result,
    rollback_bytes: bytes,
    rollback_status: os.stat_result,
) -> os.stat_result:
    """Reopen and re-establish a named exact old-byte recovery boundary."""

    require(type(directory_fd) is int
            and type(recovery_name) is str and bool(recovery_name)
            and type(expected_identity) is tuple
            and len(expected_identity) == 2
            and all(type(value) is int for value in expected_identity)
            and type(rollback_bytes) is bytes
            and len(rollback_bytes) <= MAX_PHASE6_JSON_BYTES,
            "named atomic JSON recovery verification inputs are malformed")
    flags = (os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
             | getattr(os, "O_NOFOLLOW", 0))
    try:
        descriptor = os.open(
            recovery_name, flags, dir_fd=directory_fd)
    except OSError as exc:
        raise AssemblyError(
            f"cannot reopen named atomic JSON recovery artifact: {exc}") from exc
    try:
        opened_before = os.fstat(descriptor)
        named_before = _directory_entry_status(directory_fd, recovery_name)
        require(named_before is not None
                and stat.S_ISREG(opened_before.st_mode)
                and stat.S_ISREG(named_before.st_mode)
                and (opened_before.st_dev, opened_before.st_ino)
                    == expected_identity
                and (named_before.st_dev, named_before.st_ino)
                    == expected_identity
                and stat.S_IMODE(opened_before.st_mode)
                    == stat.S_IMODE(rollback_status.st_mode)
                and stat.S_IMODE(named_before.st_mode)
                    == stat.S_IMODE(rollback_status.st_mode)
                and _same_file_snapshot(opened_before, named_before)
                and _same_file_snapshot(opened_before, expected_snapshot),
                "named atomic JSON recovery artifact changed before readback")
        verified = _verified_temporary_snapshot(descriptor, rollback_bytes)
        named_after = _directory_entry_status(directory_fd, recovery_name)
        require(named_after is not None
                and stat.S_ISREG(named_after.st_mode)
                and (named_after.st_dev, named_after.st_ino)
                    == expected_identity
                and stat.S_IMODE(named_after.st_mode)
                    == stat.S_IMODE(rollback_status.st_mode)
                and _same_file_snapshot(opened_before, verified)
                and _same_file_snapshot(verified, named_after),
                "named atomic JSON recovery artifact changed during readback")
    except OSError as exc:
        try:
            os.close(descriptor)
        except OSError:
            pass
        raise AssemblyError(
            f"cannot verify named atomic JSON recovery artifact: {exc}") from exc
    except BaseException:
        try:
            os.close(descriptor)
        except OSError:
            pass
        raise
    try:
        os.close(descriptor)
    except OSError as exc:
        raise AssemblyError(
            f"cannot close named atomic JSON recovery artifact: {exc}") from exc
    return named_after


def _observe_recovery_artifact(
    directory_fd: int,
    recovery_name: str,
    expected_identity: tuple[int, int],
) -> os.stat_result | None:
    """Classify a recovery name without mutating its directory entry."""

    current = _directory_entry_status(directory_fd, recovery_name)
    if current is not None and (current.st_dev, current.st_ino) \
            == expected_identity:
        require(stat.S_ISREG(current.st_mode),
                "writer-owned atomic JSON recovery name is nonregular")
    return current


def _repair_owned_recovery_artifact(
    directory_fd: int,
    recovery_name: str,
    expected_identity: tuple[int, int],
    rollback_bytes: bytes,
    rollback_status: os.stat_result,
) -> os.stat_result:
    """Repair the same owned inode without deleting or renaming any entry."""

    flags = (os.O_RDWR | getattr(os, "O_CLOEXEC", 0)
             | getattr(os, "O_NOFOLLOW", 0))
    try:
        descriptor = os.open(recovery_name, flags, dir_fd=directory_fd)
    except OSError as exc:
        raise AssemblyError(
            f"cannot reopen owned atomic JSON recovery for repair: {exc}") from exc
    try:
        opened_before = os.fstat(descriptor)
        named_before = _observe_recovery_artifact(
            directory_fd, recovery_name, expected_identity)
        require(named_before is not None
                and (opened_before.st_dev, opened_before.st_ino)
                    == expected_identity
                and (named_before.st_dev, named_before.st_ino)
                    == expected_identity
                and _same_file_snapshot(opened_before, named_before),
                "owned atomic JSON recovery changed before repair")
        require(os.lseek(descriptor, 0, os.SEEK_SET) == 0,
                "owned atomic JSON recovery repair seek was inexact")
        _write_all(descriptor, rollback_bytes)
        os.ftruncate(descriptor, len(rollback_bytes))
        os.fchmod(descriptor, stat.S_IMODE(rollback_status.st_mode))
        os.fsync(descriptor)
        verified = _verified_temporary_snapshot(descriptor, rollback_bytes)
        named_after = _directory_entry_status(directory_fd, recovery_name)
        require(named_after is not None
                and (named_after.st_dev, named_after.st_ino)
                    == expected_identity
                and _same_file_snapshot(verified, named_after),
                "owned atomic JSON recovery changed during repair")
    except OSError as exc:
        try:
            os.close(descriptor)
        except OSError:
            pass
        raise AssemblyError(
            f"cannot repair owned atomic JSON recovery artifact: {exc}") from exc
    except BaseException:
        try:
            os.close(descriptor)
        except OSError:
            pass
        raise
    try:
        os.close(descriptor)
    except OSError as exc:
        raise AssemblyError(
            f"cannot close repaired atomic JSON recovery artifact: {exc}") from exc
    return _verified_named_recovery_artifact(
        directory_fd, recovery_name, expected_identity, verified,
        rollback_bytes, rollback_status,
    )


def _restore_cached_rollback(
    directory_fd: int,
    destination_name: str,
    rollback_bytes: bytes,
    rollback_status: os.stat_result,
) -> BaseException | None:
    """Restore cached old bytes through the originally opened directory."""

    require(type(rollback_bytes) is bytes
            and len(rollback_bytes) <= MAX_PHASE6_JSON_BYTES,
            "cached atomic JSON rollback bytes are malformed")
    flags = (os.O_RDWR | os.O_CREAT | os.O_EXCL
             | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0))
    attempt_failures: list[str] = []
    deferred_fatal: BaseException | None = None
    recovery_records: dict[
        str, tuple[tuple[int, int], os.stat_result],
    ] = {}
    recovery_provisionals: dict[str, tuple[int, int] | None] = {}
    active_recovery_name: str | None = None

    def verify_exact_destination() -> os.stat_result:
        current = _directory_entry_status(directory_fd, destination_name)
        require(current is not None and stat.S_ISREG(current.st_mode),
                "cached rollback destination is absent or nonregular")
        verified = _verified_named_recovery_artifact(
            directory_fd, destination_name,
            (current.st_dev, current.st_ino), current,
            rollback_bytes, rollback_status,
        )
        try:
            os.fsync(directory_fd)
        except OSError as exc:
            raise AssemblyError(
                "cannot commit exact cached rollback destination: "
                f"{exc}") from exc
        return verified

    def describe_entry(
        name: str, classification: str, entry: os.stat_result,
    ) -> str:
        return (
            f"{name}:{classification}:dev={entry.st_dev}:ino={entry.st_ino}:"
            f"mode={stat.S_IMODE(entry.st_mode):#o}:size={entry.st_size}"
        )

    def audit_recovery_records() -> tuple[
        list[str], list[str], list[str],
    ]:
        exact_owned: list[str] = []
        untrusted: list[str] = []
        owned_stale: list[str] = []
        for name in sorted(recovery_records):
            identity, expected = recovery_records[name]
            try:
                entry = _directory_entry_status(directory_fd, name)
            except AssemblyError as inspect_error:
                owned_stale.append(
                    f"{name}:uninspectable:{inspect_error}")
                continue
            if entry is None:
                continue
            if (entry.st_dev, entry.st_ino) != identity:
                untrusted.append(describe_entry(name, "untrusted", entry))
                continue
            try:
                verified = _verified_named_recovery_artifact(
                    directory_fd, name, identity, expected,
                    rollback_bytes, rollback_status,
                )
            except (AssemblyError, OSError) as verification_error:
                try:
                    observed = _observe_recovery_artifact(
                        directory_fd, name, identity)
                    require(observed is not None
                            and (observed.st_dev, observed.st_ino) == identity,
                            "owned recovery name changed before repair")
                    verified = _repair_owned_recovery_artifact(
                        directory_fd, name, identity,
                        rollback_bytes, rollback_status,
                    )
                except (AssemblyError, OSError) as repair_error:
                    current = _directory_entry_status(directory_fd, name)
                    if (current is not None
                            and (current.st_dev, current.st_ino) != identity):
                        untrusted.append(
                            describe_entry(name, "untrusted", current))
                    elif current is not None:
                        owned_stale.append(describe_entry(
                            name,
                            "owned-stale-after-"
                            f"{type(verification_error).__name__}-"
                            f"{type(repair_error).__name__}",
                            current,
                        ))
                    else:
                        owned_stale.append(f"{name}:owned-name-absent")
                    continue
            recovery_records[name] = (identity, verified)
            exact_owned.append(name)
        return exact_owned, untrusted, owned_stale

    def audit_provisional_records() -> tuple[list[str], bool]:
        descriptions: list[str] = []
        outstanding = False
        for name in sorted(recovery_provisionals):
            description, present_or_uninspectable = \
                _inspect_provisional_artifact(
                    directory_fd, name, recovery_provisionals[name])
            descriptions.append(description)
            outstanding = outstanding or present_or_uninspectable
        return descriptions, outstanding

    def artifact_summary(
        exact_owned: list[str],
        untrusted: list[str],
        owned_stale: list[str],
        provisional: list[str],
    ) -> str:
        return (
            f"exact_owned_fallbacks={exact_owned}; "
            f"untouched_untrusted_names={untrusted}; "
            f"owned_stale_names={owned_stale}; "
            f"provisional_names={provisional}"
        )

    for attempt in range(1, MAX_CACHED_RECOVERY_ATTEMPTS + 1):
        restore_name = active_recovery_name
        restore_identity: tuple[int, int] | None = None
        verified_status: os.stat_result | None = None
        descriptor: int | None = None
        attempt_succeeded = False
        try:
            if restore_name is not None:
                restore_identity, verified_status = recovery_records[restore_name]
                try:
                    verified_status = _verified_named_recovery_artifact(
                        directory_fd, restore_name, restore_identity,
                        verified_status, rollback_bytes, rollback_status,
                    )
                except (AssemblyError, OSError) as stale_error:
                    attempt_failures.append(
                        f"attempt {attempt}: reusable recovery required "
                        f"repair: {stale_error}")
                    observed = _observe_recovery_artifact(
                        directory_fd, restore_name, restore_identity)
                    if (observed is not None
                            and (observed.st_dev, observed.st_ino)
                                == restore_identity):
                        try:
                            verified_status = _repair_owned_recovery_artifact(
                                directory_fd, restore_name, restore_identity,
                                rollback_bytes, rollback_status,
                            )
                        except (AssemblyError, OSError) as repair_error:
                            attempt_failures.append(
                                f"attempt {attempt}: reusable owned recovery "
                                f"could not be repaired and was retained: "
                                f"{repair_error}")
                            restore_name = None
                            restore_identity = None
                            verified_status = None
                    else:
                        if observed is not None:
                            attempt_failures.append(
                                f"attempt {attempt}: identity-changed recovery "
                                "name was left untouched: "
                                + describe_entry(
                                    restore_name, "untrusted", observed))
                        restore_name = None
                        restore_identity = None
                        verified_status = None
                    active_recovery_name = restore_name

            if restore_name is None:
                for _ in range(64):
                    candidate = (
                        f".p5-phase6-{destination_name}-"
                        f"{secrets.token_hex(16)}.restore"
                    )
                    try:
                        descriptor = os.open(
                            candidate, flags, 0o600, dir_fd=directory_fd)
                    except FileExistsError:
                        continue
                    restore_name = candidate
                    # The name exists after this O_EXCL open, but ownership is
                    # deliberately still unknown until descriptor/name
                    # identity continuity is established below.
                    recovery_provisionals[restore_name] = None
                    break
                require(descriptor is not None and restore_name is not None,
                        "cannot allocate an exclusive atomic JSON recovery file")
                created = os.fstat(descriptor)
                require(stat.S_ISREG(created.st_mode),
                        "atomic JSON recovery file is nonregular")
                restore_identity = (created.st_dev, created.st_ino)
                recovery_provisionals[restore_name] = restore_identity
                named_created = _directory_entry_status(
                    directory_fd, restore_name)
                require(named_created is not None
                        and _same_file_snapshot(created, named_created),
                        "exclusive atomic JSON recovery name changed before "
                        "ownership verification")
                # Only the descriptor/name continuity above promotes this
                # provisional name into the owned recovery state machine.
                recovery_records[restore_name] = (
                    restore_identity, named_created)
                active_recovery_name = restore_name
                _write_all(descriptor, rollback_bytes)
                os.fchmod(descriptor, stat.S_IMODE(rollback_status.st_mode))
                os.fsync(descriptor)
                verified_status = _verified_temporary_snapshot(
                    descriptor, rollback_bytes)
                os.close(descriptor)
                descriptor = None
                recovery_records[restore_name] = (
                    restore_identity, verified_status)

            require(restore_name is not None
                    and restore_identity is not None
                    and verified_status is not None,
                    "atomic JSON recovery state is incomplete")
            _require_named_recovery_snapshot(
                directory_fd, restore_name, verified_status)
            os.fsync(directory_fd)
            _replace_verified_recovery(
                directory_fd, restore_name, destination_name)
            require(_directory_entry_status(
                directory_fd, restore_name) is None,
                "atomic JSON recovery file still exists after restoration")
            recovery_records.pop(restore_name, None)
            active_recovery_name = None
            installed = _directory_entry_status(directory_fd, destination_name)
            require(installed is not None
                    and stat.S_ISREG(installed.st_mode)
                    and (installed.st_dev, installed.st_ino) == restore_identity
                    and installed.st_size == len(rollback_bytes)
                    and stat.S_IMODE(installed.st_mode)
                        == stat.S_IMODE(rollback_status.st_mode),
                    "cached atomic JSON restoration changed identity")
            verification_descriptor, recovered_bytes = _open_cached_rollback(
                directory_fd, destination_name, installed)
            os.close(verification_descriptor)
            require(recovered_bytes == rollback_bytes,
                    "cached atomic JSON restoration changed old bytes")
            os.fsync(directory_fd)
            attempt_succeeded = True
        except (AssemblyError, OSError) as attempt_error:
            attempt_failures.append(
                f"attempt {attempt}: {attempt_error}")
        except BaseException as attempt_error:
            if deferred_fatal is None:
                deferred_fatal = attempt_error
            elif deferred_fatal is not attempt_error:
                deferred_fatal.add_note(
                    "an additional fatal exception occurred during bounded "
                    f"cached recovery: {type(attempt_error).__name__}: "
                    f"{attempt_error}")
            attempt_failures.append(
                f"attempt {attempt}: deferred fatal "
                f"{type(attempt_error).__name__}: {attempt_error}")
        cleanup_error: BaseException | None = None
        if descriptor is not None:
            try:
                os.close(descriptor)
            except OSError as exc:
                cleanup_error = exc
            descriptor = None

        if (restore_name is not None and restore_identity is not None
                and restore_name in recovery_records):
            _, expected_status = recovery_records[restore_name]
            try:
                refreshed = _verified_named_recovery_artifact(
                    directory_fd, restore_name, restore_identity,
                    expected_status, rollback_bytes, rollback_status,
                )
            except (AssemblyError, OSError) as stale_error:
                attempt_failures.append(
                    f"attempt {attempt}: current recovery became stale and "
                    f"was retained without name removal: {stale_error}")
                observed = _observe_recovery_artifact(
                    directory_fd, restore_name, restore_identity)
                if (observed is not None
                        and (observed.st_dev, observed.st_ino)
                            == restore_identity):
                    try:
                        refreshed = _repair_owned_recovery_artifact(
                            directory_fd, restore_name, restore_identity,
                            rollback_bytes, rollback_status,
                        )
                    except (AssemblyError, OSError) as repair_error:
                        attempt_failures.append(
                            f"attempt {attempt}: current owned recovery "
                            f"repair failed; exact name retained for audit: "
                            f"{repair_error}")
                        active_recovery_name = None
                    else:
                        recovery_records[restore_name] = (
                            restore_identity, refreshed)
                        active_recovery_name = restore_name
                else:
                    if observed is not None:
                        attempt_failures.append(
                            f"attempt {attempt}: current recovery name is "
                            "untrusted and untouched: "
                            + describe_entry(
                                restore_name, "untrusted", observed))
                    active_recovery_name = None
            else:
                recovery_records[restore_name] = (
                    restore_identity, refreshed)
                active_recovery_name = restore_name

        if cleanup_error is not None:
            attempt_failures.append(
                f"attempt {attempt}: recovery descriptor cleanup failed: "
                f"{cleanup_error}")
            break

        if attempt_succeeded:
            try:
                verify_exact_destination()
            except (AssemblyError, OSError) as destination_error:
                attempt_failures.append(
                    f"attempt {attempt}: restored destination lost exact "
                    f"continuity: {destination_error}")
                continue
            break

    destination_exact = False
    try:
        verify_exact_destination()
    except (AssemblyError, OSError) as destination_error:
        attempt_failures.append(
            "terminal exact-destination verification failed: "
            f"{destination_error}")
    else:
        destination_exact = True

    exact_owned, untrusted, owned_stale = audit_recovery_records()
    if destination_exact:
        try:
            verify_exact_destination()
        except (AssemblyError, OSError) as destination_error:
            destination_exact = False
            attempt_failures.append(
                "terminal exact destination changed before propagation: "
                f"{destination_error}")
        else:
            provisional, provisional_outstanding = \
                audit_provisional_records()
            summary = artifact_summary(
                exact_owned, untrusted, owned_stale, provisional)
            if deferred_fatal is not None:
                deferred_fatal.add_note(
                    "cached rollback reached an exact durable old-byte "
                    "destination at its terminal verification boundary; "
                    f"{summary}; failures: "
                    + "; ".join(attempt_failures))
                return deferred_fatal
            if (exact_owned or untrusted or owned_stale
                    or provisional_outstanding):
                raise AssemblyError(
                    "cached rollback restored the exact durable old-byte "
                    "destination while retaining explicitly audited "
                    f"exceptional artifacts; {summary}; failures: "
                    + "; ".join(attempt_failures))
            return None

    if exact_owned:
        try:
            os.fsync(directory_fd)
        except OSError as exc:
            attempt_failures.append(
                f"terminal exact recovery directory flush failed: {exc}")
            exact_owned = []
        else:
            still_exact: list[str] = []
            for name in exact_owned:
                identity, expected = recovery_records[name]
                try:
                    verified = _verified_named_recovery_artifact(
                        directory_fd, name, identity, expected,
                        rollback_bytes, rollback_status,
                    )
                except (AssemblyError, OSError) as stale_error:
                    attempt_failures.append(
                        f"terminal exact fallback changed before propagation: "
                        f"{name}: {stale_error}")
                else:
                    recovery_records[name] = (identity, verified)
                    still_exact.append(name)
            exact_owned = still_exact

    provisional, _ = audit_provisional_records()
    summary = artifact_summary(
        exact_owned, untrusted, owned_stale, provisional)
    if exact_owned:
        if deferred_fatal is not None:
            deferred_fatal.add_note(
                "cached rollback could not restore the destination after "
                f"{MAX_CACHED_RECOVERY_ATTEMPTS} bounded attempts; exact "
                "owned old-byte recovery state was reverified at the "
                f"terminal boundary; {summary}; failures: "
                + "; ".join(attempt_failures))
            return deferred_fatal
        raise AssemblyError(
            "cannot restore cached atomic JSON artifact after "
            f"{MAX_CACHED_RECOVERY_ATTEMPTS} bounded attempts; exact owned "
            "mode-preserved old-byte fallback state remains; "
            f"{summary}; failures: " + "; ".join(attempt_failures))

    if deferred_fatal is not None:
        raise _CachedRecoveryFailure(
            "cached atomic JSON recovery exhausted its bounded attempts "
            "without an exact durable old-byte destination or a current "
            "descriptor-relatively verified owned recovery artifact; "
            "the deferred fatal is preserved only as this failure's cause; "
            f"{summary}; failures: "
            + "; ".join(attempt_failures)) from deferred_fatal
    raise AssemblyError(
        "cannot restore cached atomic JSON artifact after "
        f"{MAX_CACHED_RECOVERY_ATTEMPTS} bounded attempts; {summary}; "
        "failures: "
        + "; ".join(attempt_failures))


def _atomic_install_json(
    parent_path: Path,
    directory_fd: int,
    temporary_name: str,
    destination_name: str,
    temporary_status: os.stat_result,
    destination_before: os.stat_result | None,
) -> None:
    if destination_before is None:
        watch_fd, watch_id = _open_install_watch(parent_path, directory_fd)
        try:
            try:
                _require_parent_path_identity(parent_path, directory_fd)
                _require_temporary_snapshot(
                    directory_fd, temporary_name, temporary_status)
                _require_destination_identity(
                    directory_fd, destination_name, destination_before)
                # Fresh publication linearizes at this no-replace hard link.
                # The exact writer-owned source alias is deliberately retained:
                # POSIX has no conditional unlink primitive for its later name.
                os.link(
                    temporary_name, destination_name,
                    src_dir_fd=directory_fd, dst_dir_fd=directory_fd,
                    follow_symlinks=False,
                )
            except OSError as exc:
                raise AssemblyError(
                    f"atomic JSON no-replace install failed: {exc}") from exc
            linked_source = _directory_entry_status(
                directory_fd, temporary_name)
            installed = _directory_entry_status(directory_fd, destination_name)
            require(linked_source is not None and installed is not None
                    and stat.S_ISREG(linked_source.st_mode)
                    and stat.S_ISREG(installed.st_mode)
                    and _file_identity(installed)
                        == _file_identity(linked_source)
                    and (installed.st_dev, installed.st_ino, installed.st_size,
                         installed.st_mtime_ns)
                    == (temporary_status.st_dev, temporary_status.st_ino,
                        temporary_status.st_size, temporary_status.st_mtime_ns),
                    "atomic JSON no-replace install changed identity")
            _require_parent_path_identity(parent_path, directory_fd)
            os.fsync(directory_fd)
            _require_parent_path_identity(parent_path, directory_fd)
            _require_fresh_install_watch_events(
                watch_fd, watch_id, temporary_name, destination_name)
            _require_parent_path_identity(parent_path, directory_fd)
            require(_read_install_watch_events(watch_fd) == [],
                    "fresh atomic publication has trailing parent activity")
            try:
                os.close(watch_fd)
            except OSError as exc:
                raise AssemblyError(
                    f"cannot close fresh publication event watch: {exc}") from exc
            watch_fd = -1
            _require_parent_path_identity(
                parent_path, directory_fd,
                boundary="fresh-final-race-detection",
            )
        except BaseException as transaction_error:
            if watch_fd >= 0:
                try:
                    os.close(watch_fd)
                except OSError:
                    pass
            retained_states: list[str] = []
            for name in (destination_name, temporary_name):
                entry = _directory_entry_status(directory_fd, name)
                if entry is None:
                    continue
                classification = (
                    "writer-owned"
                    if (entry.st_dev, entry.st_ino)
                        == (temporary_status.st_dev, temporary_status.st_ino)
                    else "untrusted"
                )
                retained_states.append(
                    f"{name}:{classification}:dev={entry.st_dev}:"
                    f"ino={entry.st_ino}:mode="
                    f"{stat.S_IMODE(entry.st_mode):#o}:size={entry.st_size}")
            transaction_error.add_note(
                "fresh atomic publication performs no pathname deletion on "
                "failure; retained entries were left untouched: "
                f"{retained_states}")
            raise
        return

    rollback_descriptor: int | None = None
    rollback_bytes: bytes | None = None
    rollback_status = destination_before
    replaced = False
    try:
        rollback_descriptor, rollback_bytes = _open_cached_rollback(
            directory_fd, destination_name, rollback_status)
        _require_parent_path_identity(parent_path, directory_fd)
        watch_fd, watch_id = _open_install_watch(parent_path, directory_fd)
        try:
            _require_parent_path_identity(parent_path, directory_fd)
            _require_temporary_snapshot(
                directory_fd, temporary_name, temporary_status)
            _require_destination_identity(
                directory_fd, destination_name, rollback_status)
            try:
                # Existing-output publication linearizes at this atomic rename
                # inside the already pinned opened directory.
                os.replace(
                    temporary_name, destination_name,
                    src_dir_fd=directory_fd, dst_dir_fd=directory_fd,
                )
            except OSError as exc:
                raise AssemblyError(
                    f"atomic JSON replacement failed: {exc}") from exc
            replaced = True
            installed = _directory_entry_status(directory_fd, destination_name)
            require(installed is not None and stat.S_ISREG(installed.st_mode)
                    and (installed.st_dev, installed.st_ino, installed.st_size,
                         installed.st_mtime_ns)
                    == (temporary_status.st_dev, temporary_status.st_ino,
                        temporary_status.st_size, temporary_status.st_mtime_ns),
                    "atomic JSON installed artifact changed identity")
            _require_install_watch_events(
                watch_fd, watch_id, temporary_name, destination_name)
            _require_parent_path_identity(parent_path, directory_fd)
            require(_read_install_watch_events(watch_fd) == [],
                    "atomic replacement has trailing parent activity")
            _require_parent_path_identity(parent_path, directory_fd)
        except BaseException:
            try:
                os.close(watch_fd)
            except OSError:
                pass
            raise
        else:
            try:
                os.close(watch_fd)
            except OSError as exc:
                raise AssemblyError(
                    f"cannot close atomic replacement event watch: {exc}") from exc
        _require_parent_path_identity(parent_path, directory_fd)
        try:
            os.fsync(directory_fd)
        except OSError as exc:
            raise AssemblyError(
                f"cannot commit replaced atomic JSON directory entry: {exc}") from exc
        _require_parent_path_identity(parent_path, directory_fd)
        _close_rollback_snapshot(rollback_descriptor)
        rollback_descriptor = None
        final_installed = _directory_entry_status(
            directory_fd, destination_name)
        require(final_installed is not None
                and (final_installed.st_dev, final_installed.st_ino,
                     final_installed.st_size, final_installed.st_mtime_ns)
                == (temporary_status.st_dev, temporary_status.st_ino,
                    temporary_status.st_size, temporary_status.st_mtime_ns),
                "atomic JSON installed artifact changed before success")
        _require_parent_path_identity(
            parent_path, directory_fd,
            boundary="existing-final-race-detection",
        )
    except BaseException as transaction_error:
        deferred_recovery_fatal: BaseException | None = None
        try:
            if replaced:
                require(rollback_bytes is not None
                        and rollback_status is not None,
                        "atomic JSON rollback snapshot is unavailable")
                if rollback_descriptor is not None:
                    try:
                        refreshed_status, refreshed_bytes = \
                            _refresh_open_rollback_snapshot(
                                rollback_descriptor)
                    except AssemblyError as refresh_error:
                        transaction_error.add_note(
                            "the pinned rollback inode could not be refreshed; "
                            "recovery uses the last complete cached snapshot: "
                            f"{refresh_error}")
                    else:
                        rollback_status = refreshed_status
                        rollback_bytes = refreshed_bytes
                deferred_recovery_fatal = _restore_cached_rollback(
                    directory_fd, destination_name,
                    rollback_bytes, rollback_status)
        except BaseException as cleanup_error:
            if isinstance(cleanup_error, _CachedRecoveryFailure):
                cleanup_error.add_note(
                    "the original publication transaction also failed: "
                    f"{type(transaction_error).__name__}: "
                    f"{transaction_error}")
                raise
            raise AssemblyError(
                "atomic JSON replacement failed and rollback could not "
                f"complete: {cleanup_error}") from transaction_error
        if deferred_recovery_fatal is not None:
            raise deferred_recovery_fatal
        raise
    finally:
        if rollback_descriptor is not None:
            try:
                os.close(rollback_descriptor)
            except OSError:
                pass


def _write_json(path: Path, value: object) -> None:
    require(type(path) is _PATH_TYPE and bool(path.name),
            "atomic JSON destination must be an exact named Path")
    normalized = normalize_json(value)
    payload = (json.dumps(
        normalized, sort_keys=True, indent=2, ensure_ascii=True,
        allow_nan=False,
    ) + "\n").encode("ascii")
    require(len(payload) <= MAX_PHASE6_JSON_BYTES,
            "atomic JSON payload exceeds its byte cap")
    try:
        parent_before = path.parent.lstat()
    except OSError as exc:
        raise AssemblyError(f"cannot inspect atomic JSON parent: {exc}") from exc
    require(stat.S_ISDIR(parent_before.st_mode)
            and not stat.S_ISLNK(parent_before.st_mode),
            "atomic JSON parent must be a real nonsymlink directory")

    flags = (os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
             | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0))
    try:
        directory_fd = os.open(path.parent, flags)
    except OSError as exc:
        raise AssemblyError(f"cannot safely open atomic JSON parent: {exc}") from exc
    temporary_name: str | None = None
    temporary_identity: tuple[int, int] | None = None
    descriptor: int | None = None

    def annotate_retained_temporary(error: BaseException) -> None:
        if temporary_name is None:
            return
        description, _ = _inspect_provisional_artifact(
            directory_fd, temporary_name, temporary_identity)
        error.add_note(
            "atomic JSON failure performs no temporary-name deletion; "
            "the created name remains provisional until descriptor/name "
            f"continuity is proved; current state: {description}")

    try:
        opened_parent = os.fstat(directory_fd)
        require(stat.S_ISDIR(opened_parent.st_mode)
                and (opened_parent.st_dev, opened_parent.st_ino)
                    == (parent_before.st_dev, parent_before.st_ino),
                "atomic JSON parent changed during safe open")
        destination_before = _directory_entry_status(directory_fd, path.name)
        require(destination_before is None
                or stat.S_ISREG(destination_before.st_mode),
                "atomic JSON destination must be absent or a regular nonsymlink")

        temporary_flags = (
            os.O_RDWR | os.O_CREAT | os.O_EXCL
            | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
        )
        for _ in range(64):
            candidate = f".p5-phase6-{path.name}-{secrets.token_hex(16)}.tmp"
            try:
                descriptor = os.open(
                    candidate, temporary_flags, 0o600, dir_fd=directory_fd)
            except FileExistsError:
                continue
            except OSError as exc:
                raise AssemblyError(
                    f"cannot create exclusive atomic JSON temporary: {exc}") from exc
            temporary_name = candidate
            break
        require(descriptor is not None and temporary_name is not None,
                "cannot allocate an exclusive atomic JSON temporary")
        try:
            created_temporary = os.fstat(descriptor)
        except OSError as exc:
            raise AssemblyError(
                f"cannot inspect exclusive atomic JSON temporary: {exc}") from exc
        require(stat.S_ISREG(created_temporary.st_mode),
                "exclusive atomic JSON temporary is nonregular")
        temporary_identity = (
            created_temporary.st_dev, created_temporary.st_ino)
        named_created_temporary = _directory_entry_status(
            directory_fd, temporary_name)
        require(named_created_temporary is not None
                and _same_file_snapshot(
                    created_temporary, named_created_temporary),
                "exclusive atomic JSON temporary name changed before "
                "ownership verification")
        _write_all(descriptor, payload)
        try:
            os.fsync(descriptor)
        except OSError as exc:
            raise AssemblyError(f"cannot flush atomic JSON temporary: {exc}") from exc
        temporary_status = _verified_temporary_snapshot(descriptor, payload)
        try:
            os.close(descriptor)
        except OSError as exc:
            raise AssemblyError(f"cannot close atomic JSON temporary: {exc}") from exc
        descriptor = None
        named_temporary = _directory_entry_status(directory_fd, temporary_name)
        require(named_temporary is not None
                and _file_identity(named_temporary)
                    == _file_identity(temporary_status),
                "atomic JSON temporary identity changed before install")
        _atomic_install_json(
            path.parent, directory_fd, temporary_name, path.name,
            temporary_status, destination_before,
        )
    except OSError as exc:
        wrapped = AssemblyError(
            f"atomic JSON filesystem operation failed: {exc}")
        annotate_retained_temporary(wrapped)
        raise wrapped from exc
    except BaseException as error:
        annotate_retained_temporary(error)
        raise
    finally:
        if descriptor is not None:
            try:
                os.close(descriptor)
            except OSError:
                pass
        try:
            os.close(directory_fd)
        except OSError:
            pass


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    arguments = parser.parse_args()
    report = build_report()
    if arguments.write:
        _write_json(DEFAULT_COVERAGE, report["coverage"])
        _write_json(DEFAULT_REPORT, report)
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
