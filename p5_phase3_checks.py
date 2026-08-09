#!/usr/bin/env python3
"""Optimization-safe acceptance gates for Plan-5 Phase 3."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import subprocess
from tempfile import TemporaryDirectory

import transition_presentation as transition_module
from relation_bridges import (
    RelationBridgeError, bridge_records, relation_bridge_report,
    verify_bridge_record,
)
from transition_presentation import (
    LiftOccurrence, SignedVariant, TransitionVerificationError,
    integral_coverage_ledger, run_all_certificates, signed_lift_certificate,
    transition_bundle, verify_signed_lift_certificate, verify_transition_bundle,
)
from validate_claims import (
    validate_evidence_registry, validate_finding_domains,
    validate_registry_taxonomy, validate_review_registry, validate_status,
)
from p5_phase7_checks import (
    EXPECTED_NORMATIVE_ROWS_SHA256 as PHASE7_TAXONOMY_ROWS_SHA256,
    validate_live_unsigned_phase7_successor,
)
from verification import require, require_rejected


ROOT = Path(__file__).resolve().parent
TRANSITION_REPORT_PATH = ROOT / "evidence" / "p5-phase-3-transition-presentation.json"
BRIDGE_REPORT_PATH = ROOT / "evidence" / "p5-phase-3-relation-bridges.json"
AGGREGATE_EVIDENCE_PATH = ROOT / "evidence" / "p5-phase-3.json"
TRANSITION_REPORT_SHA256 = (
    "5e42c8ed346ef68b43773af4c17be03fcdba022497240972c25af8521f857b25"
)
BRIDGE_REPORT_SHA256 = (
    "e088fe223d7851018500cbbb358a48ceecbc0b02ee0057a0de0f2ef285315748"
)
MAX_PHASE3_REPORT_BYTES = 131_072
MAX_JSON_INTEGER_DIGITS = 32
MAX_REPORT_DEPTH = 32
MAX_REPORT_NODES = 10_000


class Phase3VerificationError(ValueError):
    """A Phase-3 report or lifecycle record is malformed."""


class _HostileEquality:
    """Fixture that must be rejected by exact type checks before equality."""

    def __eq__(self, other: object) -> bool:
        raise RuntimeError("hostile equality escaped the verifier boundary")

    def __hash__(self) -> int:
        raise RuntimeError("hostile hashing escaped the verifier boundary")


class _CountingAtomIterator:
    """Caller-controlled iterator used to prove zero pre-admission pulls."""

    def __init__(self, limit: int | None) -> None:
        self.limit = limit
        self.pulls = 0

    def __iter__(self) -> "_CountingAtomIterator":
        return self

    def __next__(self) -> tuple[int, int, int]:
        if self.limit is not None and self.pulls >= self.limit:
            raise StopIteration
        self.pulls += 1
        if self.pulls > transition_module.MOVE_ATOM_COUNT:
            raise RuntimeError("iterator was consumed beyond the declared cap")
        return (0, 1, 2)


def _p3_require(condition: bool, message: str) -> None:
    if not condition:
        raise Phase3VerificationError(message)


def _bounded_report_bytes(path: Path) -> bytes:
    try:
        before = path.lstat()
    except OSError as exc:
        raise Phase3VerificationError("Phase-3 report is missing") from exc
    _p3_require(stat.S_ISREG(before.st_mode) and not stat.S_ISLNK(before.st_mode),
                "Phase-3 report must be a regular non-symlink file")
    _p3_require(before.st_size <= MAX_PHASE3_REPORT_BYTES,
                "Phase-3 report exceeds its hard byte cap")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise Phase3VerificationError("Phase-3 report cannot be opened") from exc
    try:
        opened = os.fstat(descriptor)
        _p3_require(stat.S_ISREG(opened.st_mode)
                    and (opened.st_dev, opened.st_ino)
                        == (before.st_dev, before.st_ino)
                    and opened.st_size <= MAX_PHASE3_REPORT_BYTES,
                    "Phase-3 report changed during safe open")
        chunks: list[bytes] = []
        remaining = MAX_PHASE3_REPORT_BYTES + 1
        while remaining:
            chunk = os.read(descriptor, min(65_536, remaining))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        payload = b"".join(chunks)
    except OSError as exc:
        raise Phase3VerificationError("Phase-3 report cannot be read") from exc
    finally:
        os.close(descriptor)
    _p3_require(len(payload) <= MAX_PHASE3_REPORT_BYTES,
                "Phase-3 report exceeds its hard byte cap")
    return payload


def _strict_json(payload: bytes) -> object:
    def pairs(values: list[tuple[str, object]]) -> dict[str, object]:
        output: dict[str, object] = {}
        for key, value in values:
            if type(key) is not str or key in output:
                raise Phase3VerificationError("report has a duplicate/non-string key")
            output[key] = value
        return output

    def integer(token: str) -> int:
        digits = token[1:] if token.startswith("-") else token
        if len(digits) > MAX_JSON_INTEGER_DIGITS:
            raise Phase3VerificationError("report integer exceeds its digit cap")
        return int(token)

    try:
        return json.loads(
            payload.decode("utf-8"), object_pairs_hook=pairs, parse_int=integer,
            parse_float=lambda _: (_ for _ in ()).throw(
                Phase3VerificationError("report contains a float")
            ),
            parse_constant=lambda _: (_ for _ in ()).throw(
                Phase3VerificationError("report contains a nonfinite value")
            ),
        )
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise Phase3VerificationError("report is not strict UTF-8 JSON") from exc


def _exact_match(
    actual: object,
    expected: object,
    path: str = "report",
    *,
    _depth: int = 0,
    _nodes: list[int] | None = None,
) -> None:
    if _nodes is None:
        _nodes = [0]
    _nodes[0] += 1
    _p3_require(_depth <= MAX_REPORT_DEPTH,
                "report exceeds its structural depth cap")
    _p3_require(_nodes[0] <= MAX_REPORT_NODES,
                "report exceeds its structural node cap")
    _p3_require(type(actual) is type(expected), f"{path} has the wrong exact type")
    if type(expected) is dict:
        _p3_require(set(actual) == set(expected), f"{path} has missing/extra keys")  # type: ignore[arg-type]
        for key in expected:  # type: ignore[union-attr]
            _exact_match(
                actual[key], expected[key], f"{path}.{key}",  # type: ignore[index]
                _depth=_depth + 1, _nodes=_nodes,
            )
    elif type(expected) is list:
        _p3_require(len(actual) == len(expected), f"{path} has the wrong length")  # type: ignore[arg-type]
        for index, (left, right) in enumerate(zip(actual, expected)):  # type: ignore[arg-type]
            _exact_match(
                left, right, f"{path}[{index}]",
                _depth=_depth + 1, _nodes=_nodes,
            )
    else:
        _p3_require(actual == expected, f"{path} has the wrong scalar value")


def load_exact_report(path: Path, expected: dict[str, object], digest: str) -> dict[str, object]:
    payload = _bounded_report_bytes(path)
    _p3_require(sha256(payload).hexdigest() == digest,
                "Phase-3 report digest changed")
    document = _strict_json(payload)
    _p3_require(type(document) is dict, "Phase-3 report root is not an object")
    _exact_match(document, expected)
    return document


def _coverage(
    row_id: str, universe_id: str, branches: tuple[str, ...], evidence: str,
) -> list[dict[str, object]]:
    return [{
        "row_id": row_id,
        "universe_id": universe_id,
        "branch_id": branch,
        "disposition": "exact-positive",
        "cap": None,
        "evidence": evidence,
        "unexplored": [],
    } for branch in branches]


def expected_transition_report() -> dict[str, object]:
    report = run_all_certificates()
    report["terminal_records"] = [{
        "row_id": "RR-P5-TRANSITION-PRESENTATION",
        "terminal": "THM",
        "statement": "fixed pair-groupoid, injective relation-cell, and cost-coboundary theorem",
        "parent_promotion": False,
    }, {
        "row_id": "RR-P5-TRANSITION-PRESENTATION/U2-GF2",
        "terminal": "THM",
        "statement": "fixed boundary span, complete kernel basis, and faithfulness",
        "parent_promotion": False,
    }, {
        "row_id": "RR-P5-TRANSITION-2-GROUP/U2-GF2",
        "terminal": "ENG_COMPLETE",
        "statement": "fixed Picard groupoid of i:K->A with H1 dimension 936 and H2 dimension 0",
        "parent_promotion": False,
    }, {
        "row_id": "RR-P4-BOUNDED-LOCAL-GENERATION/U2-GF2",
        "terminal": "THM",
        "statement": "every fixed binary kernel element factors through weight-three atoms",
        "parent_promotion": False,
    }, {
        "row_id": "RR-P5-EXACT-WORD-DISTANCE-DSTAR/UPPER-11",
        "terminal": "THM",
        "statement": "the pinned endpoints are connected by eleven registered atoms",
        "parent_promotion": False,
    }, {
        "row_id": "RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION",
        "terminal": "EXP_INCONCLUSIVE",
        "statement": "all signed lifts verified; exact integer algebra stopped at its declared column cap",
        "parent_promotion": False,
    }]
    report["transition_coverage_ledger"] = (
        _coverage(
            "RR-P5-TRANSITION-PRESENTATION",
            "RR-P5-TRANSITION-PRESENTATION-UNIVERSE",
            ("PAIR-GROUPOID", "RELATION-CELL-PICARD-GROUPOID",
             "COST-COBOUNDARY"),
            "transition_presentation.md plus independent primary certificates",
        )
        + _coverage(
            "RR-P5-TRANSITION-PRESENTATION/U2-GF2",
            "RR-P5-TRANSITION-PRESENTATION/U2-GF2-UNIVERSE",
            ("BOUNDARY-SPAN", "KERNEL-BASIS", "FAITHFULNESS"),
            "936 pivots, 33,564 unique-nonpivot relators, quotient proof",
        )
        + _coverage(
            "RR-P5-TRANSITION-2-GROUP/U2-GF2",
            "RR-P5-TRANSITION-2-GROUP/U2-GF2-UNIVERSE",
            ("ONE-CELL-QUOTIENT", "TWO-CELL-ISOTROPY",
             "RELATION-CELL-BASIS"),
            "identity nonpivot projection proves rank(i), quotient, and zero kernel",
        )
        + _coverage(
            "RR-P4-BOUNDED-LOCAL-GENERATION/U2-GF2",
            "RR-P4-BOUNDED-LOCAL-GENERATION/U2-GF2-UNIVERSE",
            ("936-PIVOT-BASIS-VECTORS",),
            "weight-three boundary rank 936",
        )
        + _coverage(
            "RR-P5-EXACT-WORD-DISTANCE-DSTAR/UPPER-11",
            "RR-P5-EXACT-WORD-DISTANCE-DSTAR/UPPER-11-UNIVERSE",
            ("PINNED-11-MOVE-WITNESS",),
            "safe inert decode and endpoint XOR verification",
        )
    )
    report["open_boundaries"] = [
        "RR-P4-PROP-KERNEL-COMPLETENESS",
        "RR-P4-MINIMAL-HIGHER-RESOLUTION",
        "RR-P4-BOUNDED-LOCAL-GENERATION",
        "RR-P5-EXACT-WORD-DISTANCE-DSTAR",
        "RR-P5-EXACT-WORD-DISTANCE-DSTAR/EXACT-MINIMUM",
        "RR-P7-SIGNED-INTEGRAL-KERNELS",
        "RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION",
    ]
    return report


def _check_transition_mutations(
    expected: dict[str, object],
) -> None:
    bundle = transition_bundle()
    verified = verify_transition_bundle(bundle)
    require(verified == expected["bundle"],
            "fresh transition bundle differs from the exact report")

    # One gadget-coordinate bit is added to the first atom support.
    bad_atoms = list(bundle.atoms)
    first_boundary = sum(1 << value for value in bad_atoms[0]) ^ (1 << 2)
    bad_atoms[0] = tuple(index for index in range(1_000)
                         if (first_boundary >> index) & 1)
    require_rejected(
        lambda: verify_transition_bundle(replace(bundle, atoms=tuple(bad_atoms))),
        label="one-bit atom fixture mutation",
        error=TransitionVerificationError,
    )
    masks = list(bundle.nonpivot_reconstruction_masks)
    masks[0] ^= 1
    require_rejected(
        lambda: verify_transition_bundle(replace(
            bundle, nonpivot_reconstruction_masks=tuple(masks)
        )),
        label="one-bit compact kernel mutation",
        error=TransitionVerificationError,
    )
    words = list(bundle.path_words)
    words[0] ^= 1
    require_rejected(
        lambda: verify_transition_bundle(replace(bundle, path_words=tuple(words))),
        label="one-bit path witness mutation",
        error=TransitionVerificationError,
    )

    # Complete nested trust-boundary probes: exact types precede every value
    # operation, so neither Boolean aliases nor hostile equality can escape.
    for label, bad_coordinate in (
        ("Boolean atom coordinate", True),
        ("hostile-equality atom coordinate", _HostileEquality()),
    ):
        bad_atoms = list(bundle.atoms)
        bad_atoms[0] = (bad_coordinate,) + bad_atoms[0][1:]  # type: ignore[assignment]
        require_rejected(
            lambda bad_atoms=bad_atoms: verify_transition_bundle(replace(
                bundle, atoms=tuple(bad_atoms)
            )),
            label=label, error=TransitionVerificationError,
        )
    for label, bad_pivot in (
        ("Boolean compact-kernel pivot", True),
        ("hostile-equality compact-kernel pivot", _HostileEquality()),
    ):
        pivots = list(bundle.pivot_atom_indices)
        pivots[0] = bad_pivot  # type: ignore[assignment]
        require_rejected(
            lambda pivots=pivots: verify_transition_bundle(replace(
                bundle, pivot_atom_indices=tuple(pivots)
            )),
            label=label, error=TransitionVerificationError,
        )
    for label, bad_mask in (
        ("Boolean compact-kernel mask", False),
        ("hostile-equality compact-kernel mask", _HostileEquality()),
    ):
        masks = list(bundle.nonpivot_reconstruction_masks)
        masks[0] = bad_mask  # type: ignore[assignment]
        require_rejected(
            lambda masks=masks: verify_transition_bundle(replace(
                bundle, nonpivot_reconstruction_masks=tuple(masks)
            )),
            label=label, error=TransitionVerificationError,
        )
    for label, bad_word in (
        ("Boolean path word", True),
        ("hostile-equality path word", _HostileEquality()),
    ):
        words = list(bundle.path_words)
        words[0] = bad_word  # type: ignore[assignment]
        require_rejected(
            lambda words=words: verify_transition_bundle(replace(
                bundle, path_words=tuple(words)
            )),
            label=label, error=TransitionVerificationError,
        )
    masks = list(bundle.nonpivot_reconstruction_masks)
    masks[0] = 1 << transition_module.ATOM_BOUNDARY_RANK
    require_rejected(
        lambda: verify_transition_bundle(replace(
            bundle, nonpivot_reconstruction_masks=tuple(masks)
        )),
        label="out-of-range relation-cell reconstruction mask",
        error=TransitionVerificationError,
    )
    nonpivots = list(bundle.nonpivot_atom_indices)
    nonpivots[0] = nonpivots[1]
    require_rejected(
        lambda: verify_transition_bundle(replace(
            bundle, nonpivot_atom_indices=tuple(nonpivots)
        )),
        label="noninjective relation-cell nonpivot projection",
        error=TransitionVerificationError,
    )

    integral = signed_lift_certificate()
    integral_report = verify_signed_lift_certificate(integral)
    require(integral_report == expected["integral_attempt"],
            "fresh integral attempt differs from the exact report")

    variants = list(integral.variants)
    variants[0] = SignedVariant(0, 1, 0)
    require_rejected(
        lambda: verify_signed_lift_certificate(replace(
            integral, variants=tuple(variants)
        )),
        label="signed-variant identity mutation",
        error=TransitionVerificationError,
    )

    for label, bad_row_id in (
        ("Boolean signed-variant row identity", True),
        ("hostile-equality signed-variant row identity", _HostileEquality()),
    ):
        variants = list(integral.variants)
        variants[0] = SignedVariant(
            bad_row_id, variants[0].gadget_index, variants[0].pattern  # type: ignore[arg-type]
        )
        require_rejected(
            lambda variants=variants: verify_signed_lift_certificate(replace(
                integral, variants=tuple(variants)
            )),
            label=label, error=TransitionVerificationError,
        )

    lifts = list(integral.lifted_atoms)
    first = lifts[0]
    changed_occurrences = list(first.occurrences)
    changed_occurrences[0] = LiftOccurrence(
        changed_occurrences[0].row_id, -changed_occurrences[0].coefficient
    )
    lifts[0] = replace(first, occurrences=tuple(changed_occurrences))
    refreshed = transition_module._lift_payload_hash(
        lifts, integral.total_row_xors
    )
    require_rejected(
        lambda: verify_signed_lift_certificate(replace(
            integral, lifted_atoms=tuple(lifts), payload_sha256=refreshed
        )),
        label="refreshed signed occurrence mutation",
        error=TransitionVerificationError,
    )

    for label, bad_occurrence_row in (
        ("Boolean lift-occurrence row identity", True),
        ("hostile-equality lift-occurrence row identity", _HostileEquality()),
    ):
        lifts = list(integral.lifted_atoms)
        first = lifts[0]
        occurrences = list(first.occurrences)
        occurrences[0] = LiftOccurrence(
            bad_occurrence_row, occurrences[0].coefficient  # type: ignore[arg-type]
        )
        lifts[0] = replace(first, occurrences=tuple(occurrences))
        require_rejected(
            lambda lifts=lifts: verify_signed_lift_certificate(replace(
                integral, lifted_atoms=tuple(lifts)
            )),
            label=label, error=TransitionVerificationError,
        )

    for label, bad_work in (
        ("Boolean lifted-atom work metadata", True),
        ("hostile-equality lifted-atom work metadata", _HostileEquality()),
    ):
        lifts = list(integral.lifted_atoms)
        lifts[0] = replace(lifts[0], row_xors=bad_work)  # type: ignore[arg-type]
        require_rejected(
            lambda lifts=lifts: verify_signed_lift_certificate(replace(
                integral, lifted_atoms=tuple(lifts)
            )),
            label=label, error=TransitionVerificationError,
        )
    require_rejected(
        lambda: verify_signed_lift_certificate(replace(
            integral, total_row_xors=True
        )),
        label="Boolean aggregate signed-lift work metadata",
        error=TransitionVerificationError,
    )

    oversized = _CountingAtomIterator(transition_module.MOVE_ATOM_COUNT + 1)
    require_rejected(
        lambda: signed_lift_certificate(oversized),  # type: ignore[arg-type]
        label="oversized caller-controlled atom iterator",
        error=TransitionVerificationError,
    )
    require(oversized.pulls == 0,
            "oversized atom iterator was pulled before tuple admission")
    infinite = _CountingAtomIterator(None)
    require_rejected(
        lambda: signed_lift_certificate(infinite),  # type: ignore[arg-type]
        label="infinite sentinel atom iterator",
        error=TransitionVerificationError,
    )
    require(infinite.pulls == 0,
            "infinite atom iterator was pulled before tuple admission")

    lifts = list(integral.lifted_atoms)
    lifts[0] = replace(lifts[0], row_xors=lifts[0].row_xors + 1)
    refreshed = transition_module._lift_payload_hash(
        lifts, integral.total_row_xors
    )
    require_rejected(
        lambda: verify_signed_lift_certificate(replace(
            integral, lifted_atoms=tuple(lifts), payload_sha256=refreshed
        )),
        label="refreshed per-atom work metadata mutation",
        error=TransitionVerificationError,
    )
    refreshed_total = integral.total_row_xors + 1
    refreshed = transition_module._lift_payload_hash(
        integral.lifted_atoms, refreshed_total
    )
    require_rejected(
        lambda: verify_signed_lift_certificate(replace(
            integral, total_row_xors=refreshed_total,
            payload_sha256=refreshed,
        )),
        label="refreshed aggregate work metadata mutation",
        error=TransitionVerificationError,
    )


def _check_bridge_mutations(expected: dict[str, object]) -> None:
    records = bridge_records()
    verified = [verify_bridge_record(record) for record in records]
    require(verified == expected["records"],
            "fresh bridge records differ from the exact report")
    require_rejected(
        lambda: verify_bridge_record(replace(
            records[0], declared_relation_kind="isotropy_equivalence"
        )),
        label="bridge relation-kind mismatch",
        error=RelationBridgeError,
    )
    require_rejected(
        lambda: verify_bridge_record(replace(records[0], branch_id="ISOTROPY")),
        label="bridge semantic-branch mismatch",
        error=RelationBridgeError,
    )
    require_rejected(
        lambda: verify_bridge_record(replace(
            records[5], operation_certificate=records[6].operation_certificate
        )),
        label="orbit witness with border operation certificate",
        error=RelationBridgeError,
    )
    registered = tuple(
        sum(1 << coordinate for coordinate in support)
        for support in transition_module.load_primary_atoms()
    )
    registered_set = frozenset(registered)
    reversible = records[2]
    directed = records[3]
    require_rejected(
        lambda: verify_bridge_record(replace(reversible, atom_word=(0,))),
        label="zero bridge atom word", error=RelationBridgeError,
    )
    require_rejected(
        lambda: verify_bridge_record(replace(
            directed, atom_word=(1 << transition_module.GADGET_MODULE_DIMENSION,)
        )),
        label="out-of-range bridge atom word", error=RelationBridgeError,
    )
    unregistered = 1
    require(unregistered not in registered_set,
            "unregistered bridge mutation unexpectedly names a primary atom")
    require_rejected(
        lambda: verify_bridge_record(replace(
            reversible, atom_word=(unregistered,)
        )),
        label="unregistered in-range bridge atom word", error=RelationBridgeError,
    )
    wrong_registered = next(
        word for word in registered if word != reversible.atom_word[0]
    )
    require_rejected(
        lambda: verify_bridge_record(replace(
            reversible, atom_word=(wrong_registered,)
        )),
        label="registered bridge atom with wrong endpoint", error=RelationBridgeError,
    )
    require_rejected(
        lambda: verify_bridge_record(replace(
            reversible,
            atom_word=(reversible.atom_word[0], wrong_registered),
        )),
        label="multiword registered bridge word with wrong XOR",
        error=RelationBridgeError,
    )


def _check_document_and_scope(
    transition_report: dict[str, object], bridge_report: dict[str, object],
) -> None:
    text = (ROOT / "transition_presentation.md").read_text(encoding="utf-8")
    normalized = " ".join(text.split())
    for required in (
        "GF(2), support cap two, `n=2`", "acting group is **S**, not the ambient",
        "R1 (involution)", "R2 (commutation)", "R3 (linear relators)",
        "pair groupoid", "Faithfulness", "one-categorical isotropy",
        "`i : K -> A`", "identity matrix", "`rank(i)=33,564`",
        "H1 = coker(i) = A / K ~= S", "H2 = ker(i) = 0",
        "`pi0 = A/K ~= S`", "`pi1 = ker(i) = 0`",
        "classifying 2-type", "`pi1 ~= S`", "`pi2 = 0`",
        "not a surviving homotopy group",
        "coboundary", "8, 10, 13, 13, 15, 13, 11, 13, 11, 11, 9, 7",
        "source `naive`", "explicitly **non-proof**", "unique nonpivot coordinate",
        "every element of this fixed GF(2) kernel", "general-field parent remains **OPEN**",
        "all 4,096 canonical", "4096 x 34500", "capped inconclusive",
    ):
        require(required in normalized,
                f"transition theorem document omitted {required!r}")
    lowered = text.lower()
    require("homotopy group at `x` is the kernel module" not in lowered
            and "cost norm" not in lowered
            and "pi1 = ker(partial)" not in lowered
            and "pi1_dimension\": 33564" not in lowered
            and "dimensions 936, 33564, 0" not in lowered,
            "transition theorem contains a forbidden false formulation")
    for production_path in (
        "plan-5.md", "transition_presentation.py", "claims_registry.json",
        "registry_taxonomy.json", "research-registry.md",
    ):
        production = (ROOT / production_path).read_text(encoding="utf-8").lower()
        require("pi1 = ker(partial)" not in production
                and "π1 = ker ∂" not in production
                and "pi1_dimension\": 33564" not in production
                and "dimensions 936, 33564, 0" not in production,
                f"{production_path} retains stale relation-cell homotopy wording")
    forbidden = re.compile(r"\b(minimal|universal|Reidemeister)\b|free resolution",
                           re.IGNORECASE)
    nonclaim_offset = text.index("[NON-CLAIM]")
    require(all(match.start() >= nonclaim_offset
                for match in forbidden.finditer(text)),
            "forbidden promotion word occurs outside a flagged non-claim")

    taxonomy = json.loads((ROOT / "registry_taxonomy.json").read_text(encoding="utf-8"))
    rows = {row["id"]: row for row in taxonomy["normative_rows"]}
    phase3_scope = {
        "RR-P5-TRANSITION-PRESENTATION": "THM",
        "RR-P5-TRANSITION-PRESENTATION/U2-GF2": "THM",
        "RR-P5-TRANSITION-2-GROUP/U2-GF2": "ENG_COMPLETE",
        "RR-FOUNDATION-RELATION-BRIDGES": "OPEN",
        "RR-FOUNDATION-RELATION-BRIDGES/U2-GF2": "THM",
        "RR-P4-BOUNDED-LOCAL-GENERATION": "OPEN",
        "RR-P4-BOUNDED-LOCAL-GENERATION/U2-GF2": "THM",
        "RR-P5-EXACT-WORD-DISTANCE-DSTAR": "OPEN",
        "RR-P5-EXACT-WORD-DISTANCE-DSTAR/EXACT-MINIMUM":
            "EXP_INCONCLUSIVE",
        "RR-P5-EXACT-WORD-DISTANCE-DSTAR/UPPER-11": "THM",
        "RR-P7-SIGNED-INTEGRAL-KERNELS": "OPEN",
        "RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION":
            "EXP_INCONCLUSIVE",
    }
    if taxonomy["normative_rows_sha256"] == PHASE7_TAXONOMY_ROWS_SHA256:
        validate_live_unsigned_phase7_successor(taxonomy)
        require(all(rows[row_id]["status"] == terminal
                    for row_id, terminal in phase3_scope.items()),
                "Phase-7 reconciliation changed a Phase-3 terminal boundary")
    else:
        require(all(rows[row_id]["status"] == "OPEN"
                    for row_id in phase3_scope),
                "normative Phase-3 taxonomy row was prematurely promoted")
    require(transition_report["bundle"]["exact_word_distance_claimed"] is False
            and "RR-P5-EXACT-WORD-DISTANCE-DSTAR/EXACT-MINIMUM"
                in transition_report["open_boundaries"]
            and bridge_report["open_parent"]
                == "RR-FOUNDATION-RELATION-BRIDGES",
            "fixed child result promoted an OPEN parent")


def _check_report_loader_mutations(
    expected: dict[str, object], canonical: Path, digest: str,
) -> None:
    load_exact_report(canonical, expected, digest)
    payload = canonical.read_bytes()
    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        duplicate = root / "duplicate.json"
        duplicate.write_bytes(b'{"schema_version":1,"schema_version":1}')
        require_rejected(
            lambda: _strict_json(duplicate.read_bytes()),
            label="duplicate report key", error=Phase3VerificationError,
        )
        floating = root / "float.json"
        floating.write_bytes(b'{"x":1.0}')
        require_rejected(
            lambda: _strict_json(floating.read_bytes()),
            label="floating report scalar", error=Phase3VerificationError,
        )
        oversized = root / "oversized.json"
        with oversized.open("wb") as stream:
            stream.truncate(MAX_PHASE3_REPORT_BYTES + 1)
        require_rejected(
            lambda: _bounded_report_bytes(oversized),
            label="oversized report", error=Phase3VerificationError,
        )
        if hasattr(os, "symlink"):
            link = root / "link.json"
            os.symlink(canonical, link)
            require_rejected(
                lambda: _bounded_report_bytes(link),
                label="symlink report", error=Phase3VerificationError,
            )
        changed = deepcopy(expected)
        changed["schema_version"] = True
        require_rejected(
            lambda: _exact_match(changed, expected),
            label="Boolean-for-integer report mutation",
            error=Phase3VerificationError,
        )
        _p3_require(len(payload) <= MAX_PHASE3_REPORT_BYTES,
                    "canonical report exceeds its declared cap")


def _validate_post_phase3_progress(status: object, reviews: object) -> None:
    """Durable monotone lifecycle gate for every phase after signed Phase 3."""
    validate_status(status, review_data=reviews)
    rows = {row["id"]: row for row in status["deliverables"]}
    later_ids = (
        "P5A-SYNDROME-CENSUS", "P5A-DIAGRAM-MATROID",
        "P5A-CLASSIFICATION-ASSEMBLIES", "P5A-INTEGRATION",
    )
    for position, row_id in enumerate(later_ids):
        row = rows[row_id]
        prior = [rows[prior_id] for prior_id in later_ids[:position]]
        if row["state"] == "pending":
            require(row["artifacts"] == [] and row["evidence"] == []
                    and row["review_ids"] == [] and row["waiver"] is None,
                    f"pending post-Phase-3 row carries started metadata: {row_id}")
        elif row["state"] == "in_progress":
            require(bool(row["artifacts"]) and row["evidence"] == []
                    and row["review_ids"] == [] and row["waiver"] is None,
                    f"in-progress post-Phase-3 row is signed or lacks artifacts: {row_id}")
        else:
            require(row["state"] == "complete" and bool(row["evidence"])
                    and len(row["review_ids"]) >= 2,
                    f"completed post-Phase-3 row lacks signed evidence: {row_id}")
        if row["state"] != "pending":
            require(all(prior_row["state"] == "complete" for prior_row in prior),
                    f"post-Phase-3 row skipped a prerequisite: {row_id}")


def _check_lifecycle() -> None:
    status = json.loads((ROOT / "implementation_status.json").read_text(encoding="utf-8"))
    reviews = json.loads((ROOT / "reviews/reviews.json").read_text(encoding="utf-8"))
    finding_domains = json.loads(
        (ROOT / "reviews/finding-domains.json").read_text(encoding="utf-8")
    )
    rows = {row["id"]: row for row in status["deliverables"]}
    phase2 = rows["P5A-PROP-SIGNATURE"]
    require(phase2["state"] == "complete"
            and phase2["review_ids"] == ["P5A-P2-MATH-3", "P5A-P2-ENG-3"]
            and phase2["evidence"] == ["evidence/p5-phase-2.json"],
            "Phase 3 did not preserve the signed Phase-2 prerequisite")
    phase3 = rows["P5A-TRANSITION-PRESENTATION"]
    require(phase3 == {
        "id": "P5A-TRANSITION-PRESENTATION", "phase": 3,
        "required": True, "state": "complete",
        "artifacts": [
            "transition_presentation.py", "transition_presentation.md",
            "relation_bridges.py", "p5_phase3_checks.py",
            "evidence/p5-phase-3-transition-presentation.json",
            "evidence/p5-phase-3-relation-bridges.json",
            "claims_registry.json", "registry_taxonomy.json",
            "research-registry.md", "implementation_status.json",
            "historical_threads.json", "validate_claims.py", "verify_all.py",
            "reviews/p5-phase-3-math-1.md",
            "reviews/p5-phase-3-eng-1.md",
            "reviews/p5-phase-3-math-2.md",
            "reviews/p5-phase-3-eng-2.md",
            "reviews/reviews.json", "reviews/finding-domains.json",
            "evidence/p5-phase-3.json",
        ],
        "acceptance": ["python p5_phase3_checks.py", "python -O p5_phase3_checks.py"],
        "evidence": ["evidence/p5-phase-3.json"],
        "review_ids": ["P5A-P3-MATH-2", "P5A-P3-ENG-2"],
        "waiver": None,
    }, "Phase-3 signed status row is not exact")
    # Once Phase 3 is independently signed, later sequential phases may
    # legitimately start; the durable gate below still forbids unsigned
    # completion, premature evidence/reviews, and skipped prerequisites.
    review_index = validate_review_registry(reviews)
    require(review_index["P5A-P3-MATH-1"] == {
        "id": "P5A-P3-MATH-1", "phase": 3,
        "role": "mathematics_scope", "reviewer": "/root/phase3_math_review",
        "outcome": "not_clear",
        "counts": {"blockers": 1, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
        "findings": ["P5A3-MATH-001"], "closes": [],
    } and review_index["P5A-P3-ENG-1"] == {
        "id": "P5A-P3-ENG-1", "phase": 3,
        "role": "engineering", "reviewer": "/root/phase3_math_review",
        "outcome": "not_clear",
        "counts": {"blockers": 0, "majors": 3, "minors": 0},
        "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
        "findings": ["P5A3-ENG-001", "P5A3-ENG-002", "P5A3-ENG-003"],
        "closes": [],
    }, "Phase-3 round-1 NOT CLEAR reviews are not registered exactly")
    require(review_index["P5A-P3-MATH-2"] == {
        "id": "P5A-P3-MATH-2", "phase": 3,
        "role": "mathematics_scope", "reviewer": "/root/phase3_math_review",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
        "findings": [], "closes": ["P5A3-MATH-001"],
    } and review_index["P5A-P3-ENG-2"] == {
        "id": "P5A-P3-ENG-2", "phase": 3,
        "role": "engineering", "reviewer": "/root/phase3_eng_review",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
        "findings": [],
        "closes": ["P5A3-ENG-001", "P5A3-ENG-002", "P5A3-ENG-003"],
    }, "Phase-3 round-2 CLEAR reviews are not registered exactly")
    event_index = {
        event["sequence"]: event for event in finding_domains["events"]
    }
    expected_phase3_events = [{
        "sequence": 47, "event": "opened", "phase": 3,
        "role": "mathematics_scope",
        "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
        "review_id": "P5A-P3-MATH-1",
        "finding_ids": ["P5A3-MATH-001"], "disposition": "open",
    }, {
        "sequence": 48, "event": "opened", "phase": 3,
        "role": "engineering",
        "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
        "review_id": "P5A-P3-ENG-1",
        "finding_ids": ["P5A3-ENG-001", "P5A3-ENG-002", "P5A3-ENG-003"],
        "disposition": "open",
    }, {
        "sequence": 49, "event": "closed", "phase": 3,
        "role": "mathematics_scope",
        "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
        "review_id": "P5A-P3-MATH-2",
        "finding_ids": ["P5A3-MATH-001"], "disposition": "closed",
    }, {
        "sequence": 50, "event": "closed", "phase": 3,
        "role": "engineering",
        "reviewed_deliverables": ["P5A-TRANSITION-PRESENTATION"],
        "review_id": "P5A-P3-ENG-2",
        "finding_ids": ["P5A3-ENG-001", "P5A3-ENG-002", "P5A3-ENG-003"],
        "disposition": "closed",
    }]
    require([event_index[sequence] for sequence in range(47, 51)]
            == expected_phase3_events,
            "Phase-3 finding-domain events 47--50 are not exact")
    opened_phase3 = {
        finding_id
        for event in finding_domains["events"]
        if event["phase"] == 3 and event["event"] == "opened"
        for finding_id in event["finding_ids"]
    }
    closed_phase3 = {
        finding_id
        for event in finding_domains["events"]
        if event["phase"] == 3 and event["event"] == "closed"
        for finding_id in event["finding_ids"]
    }
    require(opened_phase3 == closed_phase3 == {
        "P5A3-MATH-001", "P5A3-ENG-001", "P5A3-ENG-002", "P5A3-ENG-003",
    }, "Phase-3 review findings are not exactly and completely closed")
    validate_finding_domains(finding_domains, reviews, maximum_phase=3)

    aggregate = json.loads(AGGREGATE_EVIDENCE_PATH.read_text(encoding="utf-8"))
    require(aggregate == {
        "schema_version": 1,
        "records": [{
            "deliverable_id": "P5A-TRANSITION-PRESENTATION",
            "date": "2026-08-07",
            "result": "pass",
            "commands": [
                {"command": "python p5_phase3_checks.py", "result": "pass"},
                {"command": "python -O p5_phase3_checks.py", "result": "pass"},
            ],
            "frozen_reports": [{
                "path": "evidence/p5-phase-3-transition-presentation.json",
                "sha256": TRANSITION_REPORT_SHA256,
            }, {
                "path": "evidence/p5-phase-3-relation-bridges.json",
                "sha256": BRIDGE_REPORT_SHA256,
            }],
            "review_ids": ["P5A-P3-MATH-2", "P5A-P3-ENG-2"],
        }],
    }, "Phase-3 aggregate evidence is not exact")
    evidence_index = validate_evidence_registry(
        aggregate, "evidence/p5-phase-3.json"
    )
    require(evidence_index["P5A-TRANSITION-PRESENTATION"]
            == aggregate["records"][0],
            "Phase-3 aggregate evidence binding was not validated")
    mutated_aggregate = deepcopy(aggregate)
    mutated_aggregate["records"][0]["frozen_reports"][0]["sha256"] = "0" * 64
    require_rejected(
        lambda: validate_evidence_registry(
            mutated_aggregate, "mutated evidence/p5-phase-3.json"
        ),
        label="aggregate evidence with wrong transition-report digest",
    )
    _validate_post_phase3_progress(status, reviews)
    mutated_progress = deepcopy(status)
    next(row for row in mutated_progress["deliverables"]
         if row["id"] == "P5A-SYNDROME-CENSUS")["review_ids"] = [
             "P5A-P3-MATH-2"
         ]
    require_rejected(
        lambda: _validate_post_phase3_progress(mutated_progress, reviews),
        label="in-progress Phase 4 carrying premature review metadata",
    )
    registry = json.loads((ROOT / "claims_registry.json").read_text(encoding="utf-8"))
    taxonomy = json.loads((ROOT / "registry_taxonomy.json").read_text(encoding="utf-8"))
    plan = (ROOT / "plan-5.md").read_text(encoding="utf-8")
    research = (ROOT / "research-registry.md").read_text(encoding="utf-8")
    validate_registry_taxonomy(taxonomy, registry, plan, reviews, research, status)


def _run(command: list[str], marker: str) -> None:
    completed = subprocess.run(
        command, cwd=ROOT, check=False, capture_output=True, text=True,
        timeout=180,
    )
    require(completed.returncode == 0 and marker in completed.stdout,
            f"regression failed: {' '.join(command)}\n"
            f"stdout:\n{completed.stdout}\nstderr:\n{completed.stderr}")


def main() -> None:
    transition_expected = expected_transition_report()
    bridge_expected = relation_bridge_report()
    _check_transition_mutations(transition_expected)
    print("phase3 transition and faithfulness mutations [ok]")
    bundle_report = transition_expected["bundle"]
    tier_2 = transition_expected["tier_2"]
    require(bundle_report["relation_cell_module_dimension"] == 33_564
            and bundle_report["relation_cell_inclusion_rank"] == 33_564
            and bundle_report["relation_cell_inclusion_kernel_dimension"] == 0
            and bundle_report["one_cell_quotient_dimension"] == 936
            and tier_2["inclusion_rank"]
                == bundle_report["relation_cell_inclusion_rank"]
            and tier_2["homology_h1_dimension"] == 936
            and tier_2["homology_h2_dimension"] == 0
            and tier_2["picard_groupoid_pi0_dimension"] == 936
            and tier_2["picard_groupoid_pi1_dimension"] == 0
            and tier_2["classifying_two_type_pi1_dimension"] == 936
            and tier_2["classifying_two_type_pi2_dimension"] == 0
            and tier_2["relation_cell_module_survives_as_homotopy"] is False,
            "relation-cell inclusion rank/quotient homology gate changed")
    print("phase3 relation-cell inclusion and quotient arithmetic [ok]")
    _check_bridge_mutations(bridge_expected)
    print("phase3 typed relation bridge mutations [ok]")
    require(transition_expected["bundle"]["weight3_span_rank"] == 936
            and transition_expected["bundle"]["greedy_weight3_basis_size"] == 936,
            "bounded local generation lost its exact spanning fact")
    print("phase3 bounded local generation mutations [ok]")
    require(transition_expected["bundle"]["path_length"] == 11
            and transition_expected["bundle"]["path_total_cost_effect"] == -1
            and transition_expected["bundle"]["exact_word_distance_claimed"] is False,
            "upper-11 result or exact-distance OPEN boundary changed")
    print("phase3 upper-11 path mutations [ok]")
    _check_document_and_scope(transition_expected, bridge_expected)
    print("phase3 theorem assembly and OPEN-boundary gates [ok]")
    _check_report_loader_mutations(
        transition_expected, TRANSITION_REPORT_PATH, TRANSITION_REPORT_SHA256
    )
    _check_report_loader_mutations(
        bridge_expected, BRIDGE_REPORT_PATH, BRIDGE_REPORT_SHA256
    )
    print("phase3 exact bounded report gates [ok]")
    _check_lifecycle()
    print("phase3 signed lifecycle and prior-phase gates [ok]")
    for command, marker in (
        (["python", "phase4_checks.py"], "PHASE 4 CHECKS PASS"),
        (["python", "-O", "phase4_checks.py"], "PHASE 4 CHECKS PASS"),
        (["python", "validate_claims.py"], "claims/status/manifest: PASS"),
        (["python", "-O", "validate_claims.py"], "claims/status/manifest: PASS"),
    ):
        _run(command, marker)
    print("phase3 Phase-4 and registry normal/-O regressions [ok]")
    print("P5 PHASE 3 CHECKS PASS")


if __name__ == "__main__":
    main()
