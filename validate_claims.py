#!/usr/bin/env python3
"""Validate the versioned live-claim registry without third-party packages."""

from __future__ import annotations

import json
import importlib.util
import os
import re
import shlex
import stat
from dataclasses import replace
from datetime import date
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from verification import VerificationError, require, require_rejected


ROOT = Path(__file__).resolve().parent
CONTEXT_KEYS = {
    "base_ring", "characteristic", "rank_kind", "matrix_format",
    "coefficient_locus", "support_locus", "term_locus",
    "equivalence_group", "relation_kind",
}
REGISTRY_KEYS = {"schema_version", "scope", "claims"}
CLAIM_KEYS = {"id", "statement", "status", "context", "descent", "artifacts", "verification"}
DESCENT_KEYS = {"kind", "scope"}
VERIFICATION_KEYS = {"normal", "optimized", "negative_fixture"}
NEGATIVE_KEYS = {"description", "command", "expected_output"}
STATUS_KEYS = {"schema_version", "goal", "deliverables"}
STATUS_ROW_KEYS = {
    "id", "phase", "required", "state", "artifacts", "acceptance",
    "evidence", "review_ids", "waiver",
}
STATUSES = {"comp", "comp_chart", "comp_negative", "lit", "empirical", "open"}
DESCENT_KINDS = {"proof", "counterexample", "chart_only", "not_applicable", "open"}
DELIVERABLE_STATES = {"pending", "in_progress", "complete", "open"}
ID_PATTERN = re.compile(r"^[A-Z0-9-]+$")
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
REVIEWER_PATTERN = re.compile(r"^/root/[a-z][a-z0-9_]*(?:/[a-z][a-z0-9_]*)*$")
SAFE_COMMAND_TOKEN_PATTERN = re.compile(r"^[A-Za-z0-9_./=:+-]+$")
SHELL_CONTROL_CHARS = frozenset(";&|<>")
REVIEW_ROOT_KEYS = {"schema_version", "reviews"}
REVIEW_KEYS = {
    "id", "phase", "role", "reviewer", "outcome", "counts",
    "reviewed_deliverables", "findings", "closes",
}
REVIEW_COUNT_KEYS = {"blockers", "majors", "minors"}
EVIDENCE_ROOT_KEYS = {"schema_version", "records"}
EVIDENCE_KEYS = {"deliverable_id", "date", "result", "commands", "review_ids"}
EVIDENCE_COMMAND_KEYS = {"command", "result"}
REVIEW_ROLES = {
    "architecture", "mathematics_scope", "engineering",
    "adversarial_certificate",
}
EXPECTED_DELIVERABLE_DOMAIN = {
    "P0-PLAN": (0, True), "P0-ERRATA": (0, True),
    "P0-CLAIMS": (0, True), "P0-STATUS": (0, True),
    "P0-VERIFY": (0, True), "P0-DOCS": (0, True),
    "P0-LIVE-REPORTS": (0, True), "P0-HISTORICAL-REPORTS": (0, True),
    "P1-CORE": (1, True), "P2-INTRINSIC": (2, True),
    "P3-FINITE-NF": (3, True), "P3-DEFORMATION": (3, True),
    "P4-RELATIONS": (4, True), "P4-HIGHER": (4, True),
    "P4-PROP": (4, True), "P5-ENCODERS": (5, True),
    "P5-THEOREMS": (5, False), "P6-N3": (6, True),
    "P7-CHART-CONTEXT": (7, True), "P7-U3-LIFT": (7, True),
    "P7-BOUNDED-INTERFACES": (7, True), "P7-VISUALIZATION": (7, True),
    "P7-RESEARCH": (7, True), "P8-INTEGRATION": (8, True),
}
EXPECTED_STATUS_IDS = frozenset(EXPECTED_DELIVERABLE_DOMAIN)
PHASE_GATE_DELIVERABLE_IDS = frozenset({
    "P1-CORE", "P2-INTRINSIC", "P3-FINITE-NF", "P3-DEFORMATION",
    "P4-RELATIONS", "P4-HIGHER", "P4-PROP", "P5-ENCODERS", "P6-N3",
    "P7-CHART-CONTEXT", "P7-U3-LIFT", "P7-BOUNDED-INTERFACES",
    "P7-VISUALIZATION", "P7-RESEARCH",
})
PHASE5_THEOREM_NODES = (
    "P5-RANK7-CASE-EXHAUSTION", "P5-GENERALIZED-THETA-ONLY",
    "P5-PROJECTIVE-REALIZATION-RIGIDITY",
    "P5-SCALAR-UNIQUENESS-ALL-REALIZATIONS",
    "P5-RLE6-EXHAUSTIVE-INFEASIBILITY",
    "P5-UNIVERSAL-SUBSTITUTION-ELIMINATION",
    "P5-INTRINSIC-RANK7-LOWER-BOUND", "P5-SUPPORT-CAP2-EXACT-VALUE",
    "P5-GLOBAL-STRASSEN-CLASSIFICATION",
)
P8_ACCEPTANCE = ["python verify_all.py --suite full --mode both"]
P8_REQUIRED_ARTIFACTS = frozenset({
    "implementation_status.json", "verify_all.py", "validate_claims.py",
    "claims_registry.json", "research-registry.md", "phase7_checks.py",
    "reviews/reviews.json", "reviews/finding-domains.json",
})
P5_OPEN_WAIVER = (
    "Open theorem work is explicitly not a finite engineering completion gate."
)
EXPECTED_PHASE_MARKERS = {
    "phase1_checks.py": ("PHASE 1 CHECKS PASS",),
    "phase2_checks.py": ("PHASE 2 CHECKS PASS",),
    "phase3_checks.py": ("PHASE 3 CHECKS PASS",),
    "phase4_checks.py": ("PHASE 4 CHECKS PASS",),
    "phase5_checks.py": ("PHASE 5 CHECKS PASS",),
    "phase6_checks.py": ("phase6 checks: PASS",),
    "phase7_checks.py": ("PHASE 7 CHECKS PASS",),
}
EXPECTED_REUSABLE_MODULES = (
    "exact_linalg", "tensor_scheme", "brent", "equivalence", "scheme_io",
    "intrinsic", "chart_statistics", "intrinsic_report",
    "finite_normal_form", "deformation", "realization",
    "relations", "operations", "laurent", "secondary_syzygies",
    "gadget_prop", "operad_dp",
    "u2_classification", "u2_lower_bound", "substitution_checker",
    "support_filtration",
    "n3_corpus", "n3_sparse_tangent", "n3_experiment",
    "chart_context", "u3_lift", "legacy_interfaces", "support_gram",
)
SCRIPT_ARGUMENT_ALLOWLIST = {
    "audit1_factor_matroids.py": {()}, "delsarte_lp.py": {()},
    "gadget_isotropy.py": {()}, "laderman_link.py": {()},
    "phase1_checks.py": {()}, "phase2_checks.py": {()},
    "phase3_checks.py": {()}, "phase4_checks.py": {()},
    "phase5_checks.py": {()}, "phase6_checks.py": {()},
    "phase7_checks.py": {()}, "syzygy_basis.py": {()},
    "validate_claims.py": {()},
    "verify_all.py": {
        ("--suite", "fast", "--mode", "both"),
        ("--suite", "full", "--mode", "both"),
    },
}
REQUIRED_RESEARCH_ENDPOINTS = frozenset({
    "RR-P2-UNLABELED-K33-RECONSTRUCTION",
})
REQUIRED_RESEARCH_ENDPOINT_MARKERS = (
    "isomorphism class of an unlabeled simultaneous factor-matroid triple",
    "distinguished element", "three induced colored matchings",
    "colored `K_{3,3}`", "every simultaneous ground-set isomorphism",
    "every legal factor permutation",
    "exact counterexample or automorphism obstruction",
    "complete rank-oracle and isomorphism inputs",
    "all relevant isomorphisms and automorphisms", "mutation fixture",
    "named or labeled Strassen fixture", "preselected `M1` or labels",
    "already-theta-shaped data", "selected automorphism samples",
)
FINDING_DOMAIN_ROOT_KEYS = {"schema_version", "events"}
FINDING_DOMAIN_EVENT_KEYS = {
    "sequence", "event", "phase", "role", "reviewed_deliverables",
    "review_id", "finding_ids", "disposition",
}
FINDING_DOMAIN_PATH = "reviews/finding-domains.json"
FINDING_DOMAIN_PINNED_PREFIX_LENGTH = 24
FINDING_DOMAIN_PINNED_PREFIX_SHA256 = (
    "11648b4c06449f9e4e10a49045042c33fcade3aa68ee5df6e8aa1968fa3b7ffb"
)


def nonempty_text(value: object, label: str) -> str:
    require(type(value) is str and bool(value.strip()),
            f"{label} must be nonempty strict text")
    return value


def validate_repository_file(
    value: object,
    label: str,
    *,
    root: Path = ROOT,
    suffix: str | None = None,
) -> Path:
    text = nonempty_text(value, label)
    require(text == text.strip() and "\\" not in text,
            f"{label} must use normalized POSIX spelling")
    path = Path(text)
    require(not path.is_absolute() and path.parts
            and all(part not in {"", ".", ".."}
                    and re.fullmatch(r"[A-Za-z0-9_.-]+", part)
                    for part in path.parts)
            and path.as_posix() == text,
            f"{label} must be a normalized root-relative path")
    if suffix is not None:
        require(type(suffix) is str and path.suffix == suffix,
                f"{label} must end in {suffix}")
    cursor = root.resolve(strict=True)
    require(cursor.is_dir() and not cursor.is_symlink(),
            f"{label} root is not a real directory")
    for index, part in enumerate(path.parts):
        cursor = cursor / part
        try:
            metadata = cursor.lstat()
        except OSError as exc:
            raise VerificationError(f"{label} cannot be inspected: {exc}") from exc
        require(not stat.S_ISLNK(metadata.st_mode),
                f"{label} cannot traverse or name a symlink")
        if index + 1 < len(path.parts):
            require(stat.S_ISDIR(metadata.st_mode),
                    f"{label} has a non-directory parent component")
        else:
            require(stat.S_ISREG(metadata.st_mode),
                    f"{label} must name a regular file")
    return cursor


def validate_repository_file_list(
    value: object,
    label: str,
    *,
    root: Path = ROOT,
    nonempty: bool = False,
) -> list[str]:
    values = validate_string_list(value, label, nonempty=nonempty)
    for index, item in enumerate(values):
        validate_repository_file(item, f"{label}[{index}]", root=root)
    return values


def _split_python_command(command: object, label: str) -> tuple[str, ...]:
    text = nonempty_text(command, label)
    require(not any(char in text for char in SHELL_CONTROL_CHARS)
            and "\r" not in text and "\n" not in text
            and "`" not in text and "$" not in text,
            f"{label} contains shell control syntax")
    try:
        parts = tuple(shlex.split(text))
    except (TypeError, ValueError) as exc:
        raise VerificationError(f"{label} is not a valid command: {exc}") from exc
    require(all(SAFE_COMMAND_TOKEN_PATTERN.fullmatch(token) for token in parts),
            f"{label} contains a non-allowlisted command token")
    require(parts and parts[0] == "python", f"{label} must invoke python")
    return parts


def _validate_python_command(
    command: object,
    label: str,
    *,
    allow_arguments: bool,
) -> tuple[str, ...]:
    parts = _split_python_command(command, label)
    index = 2 if len(parts) > 1 and parts[1] == "-O" else 1
    require(len(parts) > index, f"{label} is incomplete")
    if parts[index] == "-m":
        require(index == 1 and parts == ("python", "-m", "compileall", "-q", "."),
                f"{label} module invocation is not allowlisted")
        try:
            specification = importlib.util.find_spec("compileall")
        except Exception as exc:
            raise VerificationError(
                f"{label} module lookup failed: {exc}") from exc
        require(specification is not None,
                f"{label} names unavailable module 'compileall'")
        return parts
    script = parts[index]
    validate_repository_file(script, f"{label}.script", suffix=".py")
    arguments = parts[index + 1:]
    require(script in SCRIPT_ARGUMENT_ALLOWLIST,
            f"{label} script is not allowlisted: {script}")
    allowed_arguments = SCRIPT_ARGUMENT_ALLOWLIST[script]
    require(arguments in allowed_arguments,
            f"{label} arguments are not allowlisted for {script}")
    require(allow_arguments or not arguments,
            f"{label} live-claim verifier cannot take arguments")
    return parts


def validate_command(command: object, label: str) -> tuple[str, ...]:
    return _validate_python_command(command, label, allow_arguments=False)


def validate_acceptance_command(command: object, label: str) -> None:
    _validate_python_command(command, label, allow_arguments=True)


def read_json_file(relative_path: str, label: str) -> object:
    path = validate_repository_file(relative_path, label, suffix=".json")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise VerificationError(f"{label} cannot be read as JSON: {exc}") from exc


def validate_string_list(value: object, label: str, *, nonempty: bool = False) -> list[str]:
    require(type(value) is list, f"{label} must be a strict list")
    require(not nonempty or bool(value), f"{label} must be nonempty")
    require(all(type(item) is str and item.strip() and item == item.strip()
                for item in value),
            f"{label} entries must be nonempty stripped strings")
    require(len(value) == len(set(value)), f"{label} contains duplicates")
    return value


def validate_review_registry(data: object) -> dict[str, dict]:
    require(type(data) is dict and set(data) == REVIEW_ROOT_KEYS,
            "review registry has missing or extra properties")
    require(type(data["schema_version"]) is int and data["schema_version"] == 1,
            "unsupported review-registry version")
    reviews = data["reviews"]
    require(type(reviews) is list and reviews,
            "review registry must contain reviews")
    index: dict[str, dict] = {}
    for review in reviews:
        require(type(review) is dict and set(review) == REVIEW_KEYS,
                "review record has missing or extra properties")
        review_id = review["id"]
        require(type(review_id) is str and ID_PATTERN.fullmatch(review_id)
                and review_id not in index,
                f"invalid or duplicate review id {review_id!r}")
        require(type(review["phase"]) is int
                and 0 <= review["phase"] <= 8,
                f"{review_id}: invalid phase")
        require(type(review["role"]) is str and review["role"] in REVIEW_ROLES,
                f"{review_id}: invalid review role")
        reviewer = nonempty_text(review["reviewer"], f"{review_id}.reviewer")
        require(reviewer == reviewer.strip() and REVIEWER_PATTERN.fullmatch(reviewer),
                f"{review_id}: reviewer must be a canonical subagent identity")
        require(type(review["outcome"]) is str
                and review["outcome"] in {"clear", "not_clear"},
                f"{review_id}: invalid outcome")
        counts = review["counts"]
        require(type(counts) is dict and set(counts) == REVIEW_COUNT_KEYS,
                f"{review_id}: invalid finding counts")
        require(all(type(count) is int and count >= 0
                    for count in counts.values()),
                f"{review_id}: finding counts must be nonnegative integers")
        total = sum(counts.values())
        require((review["outcome"] == "clear") == (total == 0),
                f"{review_id}: outcome and finding counts disagree")
        validate_string_list(review["reviewed_deliverables"],
                             f"{review_id}.reviewed_deliverables", nonempty=True)
        require(all(ID_PATTERN.fullmatch(deliverable_id)
                    for deliverable_id in review["reviewed_deliverables"]),
                f"{review_id}: malformed reviewed deliverable ID")
        findings = validate_string_list(review["findings"], f"{review_id}.findings")
        require(all(ID_PATTERN.fullmatch(finding_id) for finding_id in findings),
                f"{review_id}: malformed finding ID")
        require(review["outcome"] != "clear" or not findings,
                f"{review_id}: clear review retains findings")
        require(review["outcome"] != "not_clear" or len(findings) == total,
                f"{review_id}: not-clear finding IDs and severity counts disagree")
        closes = validate_string_list(review["closes"], f"{review_id}.closes")
        require(all(ID_PATTERN.fullmatch(finding_id) for finding_id in closes),
                f"{review_id}: malformed closed finding ID")
        index[review_id] = review
    return index


def _canonical_json_sha256(value: object) -> str:
    encoded = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode("ascii")
    return sha256(encoded).hexdigest()


def validate_finding_domains(
    data: object,
    review_data: object,
    *,
    maximum_phase: int | None = None,
) -> None:
    """Validate the immutable finding lifecycle and, optionally, closure.

    The pinned prefix makes the historical close domain and both retained
    Phase-8 NOT CLEAR reviews non-erasable.  Later ``closed`` events must bind
    each retained finding to a later clear review in the same phase and role
    whose reviewed-deliverable domain overlaps the originating review.
    """
    review_index = validate_review_registry(review_data)
    reviews = review_data["reviews"]
    review_positions = {
        review["id"]: position for position, review in enumerate(reviews)
    }
    require(type(data) is dict and set(data) == FINDING_DOMAIN_ROOT_KEYS,
            "finding-domain registry has missing or extra properties")
    require(type(data["schema_version"]) is int
            and data["schema_version"] == 1,
            "unsupported finding-domain version")
    events = data["events"]
    require(type(events) is list
            and len(events) >= FINDING_DOMAIN_PINNED_PREFIX_LENGTH,
            "finding-domain registry lost its pinned event prefix")
    require(_canonical_json_sha256(
        events[:FINDING_DOMAIN_PINNED_PREFIX_LENGTH]
    ) == FINDING_DOMAIN_PINNED_PREFIX_SHA256,
            "finding-domain registry changed its authoritative pinned prefix")
    if maximum_phase is not None:
        require(type(maximum_phase) is int and 0 <= maximum_phase <= 8,
                "maximum review-closure phase must be an integer in [0, 8]")

    opened: dict[tuple[int, str, str], tuple[dict, dict]] = {}
    closed: set[tuple[int, str, str]] = set()
    accounted_review_findings: set[tuple[str, str, str]] = set()
    for position, event in enumerate(events):
        require(type(event) is dict and set(event) == FINDING_DOMAIN_EVENT_KEYS,
                "finding-domain event has missing or extra properties")
        require(type(event["sequence"]) is int
                and event["sequence"] == position,
                "finding-domain event sequence is not contiguous")
        require(type(event["event"]) is str
                and event["event"] in {"legacy_closed", "opened", "closed"},
                f"finding-domain event {position} has an invalid event type")
        require(type(event["phase"]) is int and 0 <= event["phase"] <= 8,
                f"finding-domain event {position} has an invalid phase")
        require(type(event["role"]) is str
                and event["role"] in REVIEW_ROLES,
                f"finding-domain event {position} has an invalid role")
        deliverables = validate_string_list(
            event["reviewed_deliverables"],
            f"finding-domain event {position}.reviewed_deliverables",
            nonempty=True,
        )
        require(all(deliverable_id in EXPECTED_STATUS_IDS
                    for deliverable_id in deliverables),
                f"finding-domain event {position} names an unknown deliverable")
        review_id = nonempty_text(
            event["review_id"], f"finding-domain event {position}.review_id")
        require(ID_PATTERN.fullmatch(review_id) and review_id in review_index,
                f"finding-domain event {position} names an unknown review")
        finding_ids = validate_string_list(
            event["finding_ids"],
            f"finding-domain event {position}.finding_ids",
            nonempty=True,
        )
        require(all(ID_PATTERN.fullmatch(finding_id)
                    for finding_id in finding_ids),
                f"finding-domain event {position} has malformed finding IDs")
        require(type(event["disposition"]) is str,
                f"finding-domain event {position} has a non-string disposition")

        review = review_index[review_id]
        require(event["phase"] == review["phase"]
                and event["role"] == review["role"]
                and deliverables == review["reviewed_deliverables"],
                f"finding-domain event {position} differs from its bound review")
        event_type = event["event"]
        if event_type == "legacy_closed":
            require(event["disposition"] == "closed"
                    and review["outcome"] == "clear"
                    and finding_ids == review["closes"],
                    f"legacy finding event {position} is not an exact clear close")
            for finding_id in finding_ids:
                marker = (review_id, "closed", finding_id)
                require(marker not in accounted_review_findings,
                        f"finding close is accounted more than once: {finding_id}")
                accounted_review_findings.add(marker)
            continue

        if event_type == "opened":
            require(event["disposition"] == "open"
                    and review["outcome"] == "not_clear"
                    and finding_ids == review["findings"],
                    f"opened finding event {position} is not an exact NOT CLEAR record")
            for finding_id in finding_ids:
                key = (event["phase"], event["role"], finding_id)
                require(key not in opened,
                        f"finding has more than one authoritative origin: {finding_id}")
                opened[key] = (event, review)
                marker = (review_id, "opened", finding_id)
                require(marker not in accounted_review_findings,
                        f"finding opening is accounted more than once: {finding_id}")
                accounted_review_findings.add(marker)
            continue

        require(event["disposition"] == "closed"
                and review["outcome"] == "clear"
                and finding_ids == review["closes"],
                f"closing finding event {position} is not an exact clear close")
        for finding_id in finding_ids:
            key = (event["phase"], event["role"], finding_id)
            require(key in opened,
                    f"finding close has no authoritative origin: {finding_id}")
            origin_event, origin_review = opened[key]
            require(origin_event["sequence"] < event["sequence"]
                    and review_positions[origin_review["id"]]
                    < review_positions[review_id],
                    f"finding was closed before its review origin: {finding_id}")
            require(set(origin_review["reviewed_deliverables"])
                    & set(review["reviewed_deliverables"]),
                    f"finding close crosses reviewed-deliverable domains: {finding_id}")
            require(key not in closed,
                    f"finding was closed more than once: {finding_id}")
            closed.add(key)
            marker = (review_id, "closed", finding_id)
            require(marker not in accounted_review_findings,
                    f"finding close is accounted more than once: {finding_id}")
            accounted_review_findings.add(marker)

    expected_review_findings: set[tuple[str, str, str]] = set()
    for review in reviews:
        if review["outcome"] == "not_clear":
            expected_review_findings.update(
                (review["id"], "opened", finding_id)
                for finding_id in review["findings"]
            )
        else:
            expected_review_findings.update(
                (review["id"], "closed", finding_id)
                for finding_id in review["closes"]
            )
    require(accounted_review_findings == expected_review_findings,
            "review findings and authoritative finding-domain events differ")

    if maximum_phase is not None:
        for key, (_, origin_review) in opened.items():
            if origin_review["phase"] <= maximum_phase:
                require(key in closed,
                        f"recorded finding remains unclosed: {key[2]}")


def validate_evidence_registry(data: object, source: str) -> dict[str, dict]:
    require(type(data) is dict and set(data) == EVIDENCE_ROOT_KEYS,
            f"{source}: evidence registry has missing or extra properties")
    require(type(data["schema_version"]) is int and data["schema_version"] == 1,
            f"{source}: unsupported evidence-registry version")
    records = data["records"]
    require(type(records) is list and records,
            f"{source}: evidence registry must contain records")
    index: dict[str, dict] = {}
    for record in records:
        require(type(record) is dict and set(record) == EVIDENCE_KEYS,
                f"{source}: evidence record has missing or extra properties")
        deliverable_id = record["deliverable_id"]
        require(type(deliverable_id) is str and ID_PATTERN.fullmatch(deliverable_id)
                and deliverable_id not in index,
                f"{source}: invalid or duplicate deliverable id {deliverable_id!r}")
        date_text = record["date"]
        require(type(date_text) is str and DATE_PATTERN.fullmatch(date_text),
                f"{deliverable_id}: invalid evidence date")
        try:
            date.fromisoformat(date_text)
        except ValueError as exc:
            raise VerificationError(
                f"{deliverable_id}: invalid evidence date: {date_text}") from exc
        require(type(record["result"]) is str
                and record["result"] in {"pass", "fail"},
                f"{deliverable_id}: invalid evidence result")
        commands = record["commands"]
        require(type(commands) is list and commands,
                f"{deliverable_id}: evidence commands must be nonempty")
        seen_commands: set[str] = set()
        for command_record in commands:
            require(type(command_record) is dict
                    and set(command_record) == EVIDENCE_COMMAND_KEYS,
                    f"{deliverable_id}: malformed command evidence")
            command = nonempty_text(command_record["command"],
                                    f"{deliverable_id}.evidence.command")
            require(command not in seen_commands,
                    f"{deliverable_id}: duplicate evidence command")
            seen_commands.add(command)
            validate_acceptance_command(command, f"{deliverable_id}.evidence.command")
            require(type(command_record["result"]) is str
                    and command_record["result"] in {"pass", "fail"},
                    f"{deliverable_id}: invalid command result")
        validate_string_list(record["review_ids"],
                             f"{deliverable_id}.evidence.review_ids", nonempty=True)
        index[deliverable_id] = record
    return index


def validate_registry(data: object, *, check_files: bool = True) -> None:
    require(type(data) is dict, "registry root must be a strict object")
    require(set(data) == REGISTRY_KEYS, "registry has missing or extra properties")
    require(type(data.get("schema_version")) is int
            and data["schema_version"] == 1,
            "unsupported registry schema version")
    require(type(data.get("scope")) is str and data["scope"].strip(),
            "registry scope must be a nonempty string")
    claims = data.get("claims")
    require(type(claims) is list and claims, "claims must be a nonempty array")
    seen: set[str] = set()
    for claim in claims:
        require(type(claim) is dict, "each claim must be a strict object")
        require(set(claim) == CLAIM_KEYS, "claim has missing or extra properties")
        claim_id = claim["id"]
        require(type(claim_id) is str and ID_PATTERN.fullmatch(claim_id)
                and claim_id not in seen,
                f"invalid or duplicate claim id {claim_id!r}")
        seen.add(claim_id)
        require(type(claim["status"]) is str and claim["status"] in STATUSES,
                f"{claim_id}: invalid status")
        require(type(claim["statement"]) is str and claim["statement"].strip(),
                f"{claim_id}: empty statement")
        context = claim["context"]
        require(type(context) is dict and set(context) == CONTEXT_KEYS,
                f"{claim_id}: incomplete analysis context")
        for key, value in context.items():
            if key == "characteristic" and type(value) is int:
                continue
            nonempty_text(value, f"{claim_id}.context.{key}")
        descent = claim["descent"]
        require(type(descent) is dict
                and set(descent) == DESCENT_KEYS
                and type(descent.get("kind")) is str
                and descent["kind"] in DESCENT_KINDS
                and type(descent.get("scope")) is str
                and bool(descent["scope"].strip()),
                f"{claim_id}: invalid descent record")
        artifacts = validate_string_list(
            claim["artifacts"], f"{claim_id}.artifacts", nonempty=True)
        if check_files:
            for index, artifact in enumerate(artifacts):
                validate_repository_file(
                    artifact, f"{claim_id}.artifacts[{index}]")
        verification = claim["verification"]
        require(type(verification) is dict
                and set(verification) == VERIFICATION_KEYS,
                f"{claim_id}: incomplete verification record")
        for mode in ("normal", "optimized"):
            if verification[mode] is not None:
                validate_command(verification[mode], f"{claim_id}.{mode}")
        if claim["status"].startswith("comp"):
            require(type(verification["normal"]) is str
                    and type(verification["optimized"]) is str,
                    f"{claim_id}: computational claim lacks normal/-O command")
            require(" -O " in f" {verification['optimized']} ",
                    f"{claim_id}: optimized command does not use -O")
            negative = verification["negative_fixture"]
            require(type(negative) is dict and set(negative) == NEGATIVE_KEYS,
                    f"{claim_id}: live computational claim lacks a negative fixture")
            nonempty_text(negative["description"], f"{claim_id}.negative.description")
            validate_command(negative["command"], f"{claim_id}.negative.command")
            nonempty_text(negative["expected_output"], f"{claim_id}.negative.expected_output")
        else:
            require(verification["negative_fixture"] is None,
                    f"{claim_id}: non-computational claim has an unbound negative fixture")
        if claim["status"] == "comp_chart":
            require(descent["kind"] in {"chart_only", "counterexample", "proof"},
                    f"{claim_id}: chart claim has inconsistent descent status")


def validate_status(
    data: object,
    *,
    check_files: bool = True,
    review_data: object | None = None,
    evidence_overrides: dict[str, object] | None = None,
) -> None:
    require(type(data) is dict, "status ledger root must be a strict object")
    require(set(data) == STATUS_KEYS, "status ledger has missing or extra properties")
    require(type(data.get("schema_version")) is int
            and data["schema_version"] == 1,
            "unsupported status-ledger version")
    require(type(data.get("goal")) is str and data["goal"].strip(),
            "status ledger goal must be nonempty")
    rows = data.get("deliverables")
    require(type(rows) is list and rows, "deliverables must be nonempty")
    seen: set[str] = set()
    completed: list[dict] = []
    for row in rows:
        require(type(row) is dict and set(row) == STATUS_ROW_KEYS,
                "status row is incomplete")
        row_id = row["id"]
        require(type(row_id) is str and ID_PATTERN.fullmatch(row_id)
                and row_id not in seen,
                f"invalid or duplicate deliverable id {row_id!r}")
        seen.add(row_id)
        require(type(row["phase"]) is int and 0 <= row["phase"] <= 8,
                f"{row_id}: invalid phase")
        require(type(row["required"]) is bool,
                f"{row_id}: required must be boolean")
        require(type(row["state"]) is str
                and row["state"] in DELIVERABLE_STATES,
                f"{row_id}: invalid state")
        for key in ("artifacts", "acceptance", "evidence", "review_ids"):
            validate_string_list(row[key], f"{row_id}.{key}")
        require(not row["required"] or bool(row["acceptance"]),
                f"{row_id}: required deliverable lacks acceptance commands")
        require(all(command.startswith("python ") for command in row["acceptance"]),
                f"{row_id}: acceptance entries must be Python commands")
        if check_files:
            for index, artifact in enumerate(row["artifacts"]):
                validate_repository_file(
                    artifact, f"{row_id}.artifacts[{index}]")
            for index, evidence in enumerate(row["evidence"]):
                validate_repository_file(
                    evidence, f"{row_id}.evidence[{index}]", suffix=".json")
        require(row["waiver"] is None or type(row["waiver"]) is str,
                f"{row_id}: waiver must be null or strict text")
        if row["required"] and row["state"] == "open":
            raise VerificationError(f"{row_id}: required deliverable cannot be open")
        if row["state"] == "complete":
            require(bool(row["artifacts"]), f"{row_id}: completed row lacks artifacts")
            require(bool(row["acceptance"]), f"{row_id}: completed row lacks acceptance commands")
            require(bool(row["evidence"]), f"{row_id}: completed row lacks evidence")
            require(len(set(row["review_ids"])) >= 2,
                    f"{row_id}: completed row lacks two independent review IDs")
            for command in row["acceptance"]:
                validate_acceptance_command(command, f"{row_id}.acceptance")
            completed.append(row)

    require(seen == EXPECTED_STATUS_IDS,
            f"status ledger ID set differs from Plan 4: "
            f"{sorted(seen ^ EXPECTED_STATUS_IDS)}")
    for row in rows:
        require((row["phase"], row["required"])
                == EXPECTED_DELIVERABLE_DOMAIN[row["id"]],
                f"{row['id']}: phase/required domain differs from Plan 4")
        if row["id"] == "P5-THEOREMS":
            require(row["waiver"] == P5_OPEN_WAIVER,
                    "P5-THEOREMS has the wrong explicit OPEN boundary")
        else:
            require(row["waiver"] is None,
                    f"{row['id']}: no independently approved waiver exists")

    if not completed:
        return

    if review_data is None:
        review_data = read_json_file("reviews/reviews.json", "review registry")
    review_index = validate_review_registry(review_data)

    evidence_overrides = evidence_overrides or {}
    evidence_by_path: dict[str, dict[str, dict]] = {}
    loaded_paths: set[str] = set()
    for row in completed:
        for evidence_path in row["evidence"]:
            validate_repository_file(
                evidence_path, f"{row['id']}.evidence", suffix=".json")
            if evidence_path in loaded_paths:
                continue
            evidence_data = evidence_overrides.get(evidence_path)
            if evidence_data is None:
                evidence_data = read_json_file(
                    evidence_path, f"{row['id']}.evidence")
            records = validate_evidence_registry(evidence_data, evidence_path)
            evidence_by_path[evidence_path] = records
            loaded_paths.add(evidence_path)

    for row in completed:
        row_id = row["id"]
        for evidence_path in row["evidence"]:
            require(row_id in evidence_by_path[evidence_path],
                    f"{row_id}: {evidence_path} has no record bound to this deliverable")
            record = evidence_by_path[evidence_path][row_id]
            require(record["result"] == "pass",
                    f"{row_id}: aggregate evidence result is not pass")
            evidence_commands = [item["command"] for item in record["commands"]]
            require(evidence_commands == row["acceptance"],
                    f"{row_id}: evidence commands do not exactly match acceptance")
            require(all(item["result"] == "pass" for item in record["commands"]),
                    f"{row_id}: an acceptance command lacks passing evidence")
            require(record["review_ids"] == row["review_ids"],
                    f"{row_id}: evidence review IDs do not match the status row")
        bound_reviews = []
        for review_id in row["review_ids"]:
            require(review_id in review_index,
                    f"{row_id}: unknown review id {review_id}")
            review = review_index[review_id]
            require(review["outcome"] == "clear",
                    f"{row_id}: review {review_id} is not clear")
            require(review["phase"] == row["phase"],
                    f"{row_id}: review {review_id} has the wrong phase")
            require(row_id in review["reviewed_deliverables"],
                    f"{row_id}: review {review_id} is not bound to the deliverable")
            bound_reviews.append(review)
        require(len({review["reviewer"] for review in bound_reviews}) >= 2,
                f"{row_id}: reviews are not from two independent reviewers")
        math_reviewers = {
            review["reviewer"] for review in bound_reviews
            if review["role"] == "mathematics_scope"
        }
        engineering_reviewers = {
            review["reviewer"] for review in bound_reviews
            if review["role"] == "engineering"
        }
        require(math_reviewers and engineering_reviewers,
                f"{row_id}: completion needs mathematics/scope and engineering reviews")
        require(any(math_reviewer != engineering_reviewer
                    for math_reviewer in math_reviewers
                    for engineering_reviewer in engineering_reviewers),
                f"{row_id}: required review roles are not independently staffed")


def validate_manifest_traceability(
    registry: dict,
    status: dict,
    *,
    entries: object | None = None,
) -> None:
    from verify_all import (
        ALL_ENTRIES, Entry, MAX_ENTRY_TIMEOUT, REUSABLE_MODULES,
    )

    manifest = ALL_ENTRIES if entries is None else entries
    require(type(manifest) is tuple and bool(manifest),
            "verification manifest must be a nonempty strict tuple")
    claims = {claim["id"]: claim for claim in registry["claims"]}
    rows = {row["id"]: row for row in status["deliverables"]}
    require(REUSABLE_MODULES == EXPECTED_REUSABLE_MODULES,
            "reusable-module manifest differs from the independently pinned set")
    for module in REUSABLE_MODULES:
        validate_repository_file(
            f"{module}.py", f"reusable module {module}", suffix=".py")
    manifested_claims: set[str] = set()
    manifested_deliverables: set[str] = set()
    manifested_scripts: set[str] = set()

    for entry in manifest:
        require(type(entry) is Entry,
                "verification manifest contains a non-Entry value")
        require(type(entry.script) is str and bool(entry.script),
                "manifest entry script must be nonempty strict text")
        script_path = validate_repository_file(
            entry.script, f"manifest script {entry.script}", suffix=".py")
        require(script_path.parent == ROOT,
                f"manifest script must live at repository root: {entry.script}")
        require(entry.script not in manifested_scripts,
                f"manifest script is duplicated: {entry.script}")
        manifested_scripts.add(entry.script)
        require(type(entry.timeout) is int
                and 1 <= entry.timeout <= MAX_ENTRY_TIMEOUT,
                f"{entry.script}: timeout must be an integer in "
                f"[1, {MAX_ENTRY_TIMEOUT}]")

        for field_name, values in (
            ("claim_ids", entry.claim_ids),
            ("deliverable_ids", entry.deliverable_ids),
            ("expected_markers", entry.expected_markers),
        ):
            require(type(values) is tuple and all(
                type(value) is str and bool(value)
                and value == value.strip() for value in values
            ), f"{entry.script}: {field_name} must be a strict tuple of "
               "nonempty stripped strings")
            require(len(values) == len(set(values)),
                    f"{entry.script}: {field_name} contains duplicates")
        require(bool(entry.claim_ids) != bool(entry.deliverable_ids),
                f"{entry.script}: exactly one traceability domain must be populated")
        require(entry.expected_markers and all(
            "\n" not in marker and "\r" not in marker and len(marker) <= 256
            for marker in entry.expected_markers
        ), f"{entry.script}: evidence markers are empty, multiline, or oversized")

        if entry.claim_ids:
            require(all(ID_PATTERN.fullmatch(claim_id)
                        for claim_id in entry.claim_ids),
                    f"{entry.script}: malformed claim ID")
            for claim_id in entry.claim_ids:
                require(claim_id not in manifested_claims,
                        f"claim is bound to multiple manifest entries: {claim_id}")
                require(claim_id in claims,
                        f"manifest references unknown claim {claim_id}")
                claim = claims[claim_id]
                require(claim["status"].startswith("comp")
                        or claim["status"] == "empirical",
                        f"manifest references a claim without executable evidence "
                        f"{claim_id}")
                require(entry.script in claim["artifacts"],
                        f"{claim_id}: manifest script is not a declared claim artifact")
                normal_parts = validate_command(
                    claim["verification"]["normal"], f"{claim_id}.normal")
                optimized_parts = validate_command(
                    claim["verification"]["optimized"], f"{claim_id}.optimized")
                require(normal_parts == ("python", entry.script),
                        f"{claim_id}: normal registry command and manifest entry differ")
                require(optimized_parts == ("python", "-O", entry.script),
                        f"{claim_id}: optimized registry command and manifest entry differ")
                negative = claim["verification"]["negative_fixture"]
                if claim["status"].startswith("comp"):
                    require(validate_command(
                        negative["command"], f"{claim_id}.negative.command"
                    ) == normal_parts,
                            f"{claim_id}: negative fixture is not bound to its "
                            "normal verifier")
                    require(negative["expected_output"] in entry.expected_markers,
                            f"{claim_id}: negative marker is not enforced by manifest")
                manifested_claims.add(claim_id)
        else:
            require(all(ID_PATTERN.fullmatch(deliverable_id)
                        for deliverable_id in entry.deliverable_ids),
                    f"{entry.script}: malformed deliverable ID")
            for deliverable_id in entry.deliverable_ids:
                require(deliverable_id not in manifested_deliverables,
                        f"deliverable is bound to multiple manifest entries: "
                        f"{deliverable_id}")
                require(deliverable_id in rows,
                        f"manifest references unknown deliverable {deliverable_id}")
                row = rows[deliverable_id]
                require(row["required"] is True and 1 <= row["phase"] <= 7,
                        f"manifest deliverable is not required finite Phase 1-7 work: "
                        f"{deliverable_id}")
                require(entry.script in row["artifacts"],
                        f"{deliverable_id}: phase-gate script is not a declared artifact")
                require(row["acceptance"] == [
                    f"python {entry.script}", f"python -O {entry.script}",
                ], f"{deliverable_id}: acceptance and phase manifest entry differ")
                require(entry.script == f"phase{row['phase']}_checks.py",
                        f"{deliverable_id}: gate script has the wrong phase")
                require(entry.expected_markers
                        == EXPECTED_PHASE_MARKERS[entry.script],
                        f"{deliverable_id}: terminal marker differs from its "
                        "independently pinned value")
                manifested_deliverables.add(deliverable_id)

    computational = {
        claim_id for claim_id, claim in claims.items()
        if claim["status"].startswith("comp") or claim["status"] == "empirical"
    }
    require(manifested_claims == computational,
            f"orphan computational claims or manifest IDs: "
            f"{sorted(manifested_claims ^ computational)}")
    required_phase_deliverables = {
        row_id for row_id, row in rows.items()
        if row["required"] is True and 1 <= row["phase"] <= 7
    }
    require(required_phase_deliverables == PHASE_GATE_DELIVERABLE_IDS,
            "required Phase 1-7 status domain differs from the approved plan")
    require(manifested_deliverables == required_phase_deliverables,
            f"orphan phase deliverables or manifest IDs: "
            f"{sorted(manifested_deliverables ^ required_phase_deliverables)}")


def validate_closeout_prerequisites(
    registry: dict,
    status: dict,
    review_data: object,
    finding_domain_data: object,
    research_text: object,
) -> None:
    require(type(research_text) is str and bool(research_text),
            "research registry must be nonempty strict text")
    rows = {row["id"]: row for row in status["deliverables"]}
    p8 = rows["P8-INTEGRATION"]
    require(type(p8["phase"]) is int and p8["phase"] == 8
            and p8["required"] is True,
            "P8-INTEGRATION has the wrong phase or scope")
    require(type(p8["state"]) is str and p8["state"] in DELIVERABLE_STATES,
            "P8-INTEGRATION has an invalid state")
    require(p8["acceptance"] == P8_ACCEPTANCE,
            "P8-INTEGRATION acceptance command changed")
    require(P8_REQUIRED_ARTIFACTS <= set(p8["artifacts"]),
            "P8-INTEGRATION omits a required integration artifact")

    theorem_row = rows["P5-THEOREMS"]
    require(theorem_row["phase"] == 5 and theorem_row["required"] is False
            and theorem_row["state"] == "open",
            "P5-THEOREMS must remain optional and OPEN")
    require(not theorem_row["artifacts"] and not theorem_row["acceptance"]
            and not theorem_row["evidence"] and not theorem_row["review_ids"]
            and type(theorem_row["waiver"]) is str
            and bool(theorem_row["waiver"].strip()),
            "P5-THEOREMS must remain visibly open without completion evidence")

    require("Status: **OPEN-endpoint registry**" in research_text,
            "research registry lost its OPEN-endpoint status")
    for claim in registry["claims"]:
        if claim["status"] == "open":
            require(f"`{claim['id']}`" in research_text,
                    f"research registry omitted live open claim {claim['id']}")
    for theorem_id in PHASE5_THEOREM_NODES:
        require(f"`{theorem_id}`" in research_text,
                f"research registry omitted optional theorem node {theorem_id}")
    for research_id in REQUIRED_RESEARCH_ENDPOINTS:
        require(f"`{research_id}`" in research_text,
                f"research registry omitted required endpoint {research_id}")
    for marker in REQUIRED_RESEARCH_ENDPOINT_MARKERS:
        require(marker in research_text,
                f"research registry weakened the unlabeled-reconstruction "
                f"boundary: {marker!r}")

    validate_finding_domains(finding_domain_data, review_data)

    if p8["state"] in {"in_progress", "complete"}:
        incomplete_prior = sorted(
            row_id for row_id, row in rows.items()
            if row["required"] is True and row["phase"] < 8
            and row["state"] != "complete"
        )
        require(not incomplete_prior,
                f"Phase 8 started before prior required work closed: "
                f"{incomplete_prior}")
        validate_finding_domains(
            finding_domain_data, review_data, maximum_phase=7)

    if p8["state"] == "complete":
        incomplete_required = sorted(
            row_id for row_id, row in rows.items()
            if row["required"] is True and row["state"] != "complete"
        )
        require(not incomplete_required,
                f"final closeout retains incomplete required work: "
                f"{incomplete_required}")
        validate_finding_domains(
            finding_domain_data, review_data, maximum_phase=8)


def validate_historical_quarantine(overrides: dict[str, str] | None = None) -> None:
    overrides = overrides or {}

    def content(path: str) -> str:
        return overrides.get(path, (ROOT / path).read_text())

    banner_markers = {
        "theory.md": "status tokens in the body are frozen historical annotations",
        "plan-1.md": "All status tokens in the body are frozen historical annotations",
        "plan-2.md": "Tags in the body are historical",
        "plan-3.md": "Status tokens in the body are frozen historical annotations",
        "audit-1.md": "Status convention after errata",
    }
    for path, marker in banner_markers.items():
        require(marker.lower() in content(path)[:2500].lower(),
                f"{path}: historical-status quarantine banner is missing")

    audit = content("audit-1.md")
    for marker in (
        "completeness even among monomial chart",
        "ambient cross-target tensor category",
        "over `GF(2)` are reported",
        "Labeled-fixture scope (erratum E11)",
        "Historical priority retracted (erratum E10)",
    ):
        require(marker in audit, f"audit inline erratum marker missing: {marker}")

    historical_reports = (
        "geometry_score.py", "knot_invariants.py", "linking_signed.py",
        "orbit_census.py", "tower_meinardus.py",
    )
    for path in historical_reports:
        require("[Comp" not in content(path),
                f"{path}: unregistered live [Comp] token remains")
    require("ISOTROPY-INVARIANCE" not in content("geometry_score.py"),
            "geometry_score.py retains full-isotropy wording")
    require("the de Groote orbit" not in content("linking_signed.py"),
            "linking_signed.py retains full-orbit wording")


def main() -> None:
    schema = json.loads((ROOT / "claims_registry.schema.json").read_text())
    require(schema.get("properties", {}).get("schema_version", {}).get("const") == 1,
            "schema file does not declare version 1")
    data = json.loads((ROOT / "claims_registry.json").read_text())
    status = json.loads((ROOT / "implementation_status.json").read_text())
    review_data = read_json_file("reviews/reviews.json", "review registry")
    finding_domain_data = read_json_file(
        FINDING_DOMAIN_PATH, "finding-domain registry")
    research_text = (ROOT / "research-registry.md").read_text(encoding="utf-8")
    validate_registry(data)
    validate_status(status, review_data=review_data)
    validate_manifest_traceability(data, status)
    validate_closeout_prerequisites(
        data, status, review_data, finding_domain_data, research_text)
    validate_historical_quarantine()

    registry_mutations = []
    mutated = json.loads(json.dumps(data))
    mutated["schema_version"] = True
    registry_mutations.append(("boolean claim-registry version", mutated))
    mutated = json.loads(json.dumps(data))
    mutated["schema_version"] = []
    registry_mutations.append(("list claim-registry version", mutated))
    mutated = json.loads(json.dumps(data))
    mutated["claims"][0]["id"] = "bad id"
    registry_mutations.append(("invalid claim ID", mutated))
    mutated = json.loads(json.dumps(data))
    mutated["claims"][0]["context"]["base_ring"] = []
    registry_mutations.append(("non-string context value", mutated))
    mutated = json.loads(json.dumps(data))
    mutated["claims"][0]["context"]["rank_kind"] = ""
    registry_mutations.append(("empty context value", mutated))
    mutated = json.loads(json.dumps(data))
    mutated["claims"][0]["verification"]["normal"] = 7
    registry_mutations.append(("non-string command", mutated))
    mutated = json.loads(json.dumps(data))
    mutated["claims"][0]["verification"]["negative_fixture"] = {"description": "prose"}
    registry_mutations.append(("unbound negative fixture", mutated))
    mutated = json.loads(json.dumps(data))
    mutated["claims"][0]["extra"] = True
    registry_mutations.append(("extra claim property", mutated))
    mutated = json.loads(json.dumps(data))
    mutated["claims"][0]["artifacts"] = []
    registry_mutations.append(("empty artifact array", mutated))
    mutated = json.loads(json.dumps(data))
    mutated["claims"][0]["status"] = ["comp"]
    registry_mutations.append(("list claim status", mutated))
    mutated = json.loads(json.dumps(data))
    mutated["claims"][0]["descent"]["kind"] = ["proof"]
    registry_mutations.append(("list descent kind", mutated))
    for label, malformed in registry_mutations:
        require_rejected(lambda malformed=malformed: validate_registry(
            malformed, check_files=False), label=label)

    bad_manifest_registry = json.loads(json.dumps(data))
    bad_manifest_registry["claims"][0]["verification"]["optimized"] = (
        "python -O gadget_isotropy.py")
    require_rejected(lambda: validate_manifest_traceability(
        bad_manifest_registry, status),
                     label="optimized command bound to wrong manifest entry")
    bad_manifest_registry = json.loads(json.dumps(data))
    chart_claim = next(
        claim for claim in bad_manifest_registry["claims"]
        if claim["id"] == "P0-CHART-NONDESCENT")
    chart_claim["artifacts"].remove("audit1_factor_matroids.py")
    require_rejected(
        lambda: validate_manifest_traceability(bad_manifest_registry, status),
        label="claim manifest script omitted from declared artifacts",
    )

    from verify_all import ALL_ENTRIES, MAX_ENTRY_TIMEOUT, PHASE_GATES

    require_rejected(
        lambda: validate_manifest_traceability(data, status, entries=list(ALL_ENTRIES)),
        label="manifest stored as an extensible list",
    )
    require_rejected(
        lambda: validate_manifest_traceability(data, status,
                                               entries=ALL_ENTRIES[:-1]),
        label="manifest with omitted Phase-7 gate",
    )
    require_rejected(
        lambda: validate_manifest_traceability(
            data, status, entries=ALL_ENTRIES + (PHASE_GATES[0],)),
        label="manifest with duplicated phase gate",
    )
    require_rejected(
        lambda: validate_manifest_traceability(data, status, entries=tuple(
            replace(entry, claim_ids=("P0-REGISTRY-INTEGRITY",))
            if entry is PHASE_GATES[0] else entry for entry in ALL_ENTRIES
        )),
        label="phase gate bound to both traceability domains",
    )
    require_rejected(
        lambda: validate_manifest_traceability(data, status, entries=tuple(
            replace(entry, deliverable_ids=("P5-THEOREMS",))
            if entry is PHASE_GATES[4] else entry for entry in ALL_ENTRIES
        )),
        label="optional open theorem bound as a finite phase gate",
    )
    require_rejected(
        lambda: validate_manifest_traceability(data, status, entries=tuple(
            replace(entry, expected_markers=("",))
            if entry is PHASE_GATES[0] else entry for entry in ALL_ENTRIES
        )),
        label="phase gate with an empty evidence marker",
    )
    for hostile_timeout in (True, 0, MAX_ENTRY_TIMEOUT + 1):
        require_rejected(
            lambda hostile_timeout=hostile_timeout: validate_manifest_traceability(
                data, status, entries=tuple(
                    replace(entry, timeout=hostile_timeout)
                    if entry is PHASE_GATES[0] else entry for entry in ALL_ENTRIES
                )),
            label=f"phase gate with hostile timeout {hostile_timeout!r}",
        )
    require_rejected(
        lambda: validate_manifest_traceability(data, status, entries=tuple(
            replace(entry, script="../phase1_checks.py")
            if entry is PHASE_GATES[0] else entry for entry in ALL_ENTRIES
        )),
        label="phase gate with a parent-relative script",
    )
    bad_manifest_status = json.loads(json.dumps(status))
    next(row for row in bad_manifest_status["deliverables"]
         if row["id"] == "P1-CORE")["acceptance"] = [
             "python phase2_checks.py", "python -O phase2_checks.py",
         ]
    require_rejected(
        lambda: validate_manifest_traceability(data, bad_manifest_status),
        label="phase deliverable acceptance bound to the wrong gate",
    )

    bad_audit = (ROOT / "audit-1.md").read_text().replace(
        "Historical priority retracted (erratum E10)", "stale priority")
    require_rejected(lambda: validate_historical_quarantine({"audit-1.md": bad_audit}),
                     label="missing inline audit retraction")

    phase0_evidence = read_json_file("evidence/phase-0.json", "Phase 0 evidence")
    for bad_version in (True, []):
        malformed_status = json.loads(json.dumps(status))
        malformed_status["schema_version"] = bad_version
        require_rejected(
            lambda malformed_status=malformed_status: validate_status(
                malformed_status, check_files=False),
            label=f"status ledger with strict-invalid version {bad_version!r}",
        )
    for field, bad_value in (
        ("state", ["complete"]),
        ("phase", True),
        ("phase", [0]),
        ("required", 1),
    ):
        malformed_status = json.loads(json.dumps(status))
        malformed_status["deliverables"][0][field] = bad_value
        require_rejected(
            lambda malformed_status=malformed_status: validate_status(
                malformed_status, check_files=False),
            label=f"status row with strict-invalid {field} {bad_value!r}",
        )

    for bad_version in (True, []):
        malformed_evidence = json.loads(json.dumps(phase0_evidence))
        malformed_evidence["schema_version"] = bad_version
        require_rejected(
            lambda malformed_evidence=malformed_evidence: validate_evidence_registry(
                malformed_evidence, "mutated Phase 0 evidence"),
            label=f"evidence registry with strict-invalid version {bad_version!r}",
        )
    malformed_evidence = json.loads(json.dumps(phase0_evidence))
    malformed_evidence["records"][0]["result"] = ["pass"]
    require_rejected(
        lambda: validate_evidence_registry(
            malformed_evidence, "mutated Phase 0 evidence"),
        label="evidence record with list aggregate result",
    )
    malformed_evidence = json.loads(json.dumps(phase0_evidence))
    malformed_evidence["records"][0]["commands"][0]["result"] = ["pass"]
    require_rejected(
        lambda: validate_evidence_registry(
            malformed_evidence, "mutated Phase 0 evidence"),
        label="evidence command with list result",
    )

    for bad_version in (True, []):
        malformed_reviews = json.loads(json.dumps(review_data))
        malformed_reviews["schema_version"] = bad_version
        require_rejected(
            lambda malformed_reviews=malformed_reviews: validate_review_registry(
                malformed_reviews),
            label=f"review registry with strict-invalid version {bad_version!r}",
        )
    for field, bad_value in (
        ("phase", True),
        ("role", ["engineering"]),
        ("outcome", ["clear"]),
    ):
        malformed_reviews = json.loads(json.dumps(review_data))
        malformed_reviews["reviews"][0][field] = bad_value
        require_rejected(
            lambda malformed_reviews=malformed_reviews: validate_review_registry(
                malformed_reviews),
            label=f"review record with strict-invalid {field} {bad_value!r}",
        )

    bad_status = json.loads(json.dumps(status))
    bad_status["deliverables"][0]["state"] = "finished"
    require_rejected(lambda: validate_status(bad_status, check_files=False),
                     label="status row with invalid state")
    bad_status = json.loads(json.dumps(status))
    bad_status["deliverables"] = bad_status["deliverables"][:-1]
    require_rejected(lambda: validate_status(bad_status, check_files=False),
                     label="status ledger with a missing Plan-4 deliverable")
    bad_status = json.loads(json.dumps(status))
    next(row for row in bad_status["deliverables"]
         if row["id"] == "P0-PLAN")["phase"] = 1
    require_rejected(lambda: validate_status(bad_status, check_files=False),
                     label="Phase-0 deliverable moved out of its Plan-4 phase")
    bad_status = json.loads(json.dumps(status))
    next(row for row in bad_status["deliverables"]
         if row["id"] == "P0-PLAN")["required"] = False
    require_rejected(lambda: validate_status(bad_status, check_files=False),
                     label="required Plan-4 deliverable made optional")
    bad_status = json.loads(json.dumps(status))
    next(row for row in bad_status["deliverables"]
         if row["id"] == "P0-PLAN")["waiver"] = "invented waiver"
    require_rejected(lambda: validate_status(bad_status, check_files=False),
                     label="non-Phase-5 deliverable with an invented waiver")
    bad_status = json.loads(json.dumps(status))
    next(row for row in bad_status["deliverables"]
         if row["id"] == "P5-THEOREMS")["waiver"] = "different boundary"
    require_rejected(lambda: validate_status(bad_status, check_files=False),
                     label="Phase-5 theorem row with a non-pinned waiver")
    bad_status = json.loads(json.dumps(status))
    bad_status["deliverables"][0].update(
        state="complete", artifacts=[], acceptance=[], evidence=[], review_ids=[])
    require_rejected(lambda: validate_status(bad_status, check_files=False),
                     label="completed status row without closure evidence")
    bad_status = json.loads(json.dumps(status))
    bad_status["deliverables"][0]["review_ids"] = ["SAME", "SAME"]
    require_rejected(lambda: validate_status(bad_status, check_files=False),
                     label="completed status row with duplicate reviewers")
    bad_status = json.loads(json.dumps(status))
    bad_status["deliverables"][0]["acceptance"] = ["python no-such-check.py"]
    require_rejected(lambda: validate_status(bad_status, check_files=False),
                     label="completed status row with missing acceptance script")
    bad_status = json.loads(json.dumps(status))
    bad_status["deliverables"][0]["evidence"] = ["theory.md"]
    require_rejected(lambda: validate_status(bad_status, check_files=False),
                     label="completed status row with unrelated evidence file")
    bad_status = json.loads(json.dumps(status))
    bad_status["deliverables"][0]["review_ids"] = ["FAKE-REVIEW-A", "FAKE-REVIEW-B"]
    bad_evidence = json.loads(json.dumps(phase0_evidence))
    bad_evidence["records"][0]["review_ids"] = ["FAKE-REVIEW-A", "FAKE-REVIEW-B"]
    require_rejected(
        lambda: validate_status(
            bad_status,
            check_files=False,
            review_data=review_data,
            evidence_overrides={"evidence/phase-0.json": bad_evidence},
        ),
        label="completed status row with invented review IDs",
    )
    bad_evidence = json.loads(json.dumps(phase0_evidence))
    bad_evidence["records"][0]["deliverable_id"] = "P0-WRONG"
    require_rejected(
        lambda: validate_status(
            status,
            check_files=False,
            review_data=review_data,
            evidence_overrides={"evidence/phase-0.json": bad_evidence},
        ),
        label="evidence bound to the wrong deliverable",
    )
    bad_evidence = json.loads(json.dumps(phase0_evidence))
    bad_evidence["records"][0]["commands"][0]["result"] = "fail"
    require_rejected(
        lambda: validate_status(
            status,
            check_files=False,
            review_data=review_data,
            evidence_overrides={"evidence/phase-0.json": bad_evidence},
        ),
        label="failed acceptance command recorded as completion evidence",
    )
    bad_reviews = json.loads(json.dumps(review_data))
    bad_reviews["reviews"][1]["reviewer"] = bad_reviews["reviews"][0]["reviewer"]
    bad_reviews["reviews"][2]["reviewer"] = bad_reviews["reviews"][0]["reviewer"]
    require_rejected(
        lambda: validate_status(status, check_files=False, review_data=bad_reviews),
        label="review IDs without two independent reviewer identities",
    )
    bad_reviews = json.loads(json.dumps(review_data))
    for review in bad_reviews["reviews"][:3]:
        review["role"] = "engineering"
    require_rejected(
        lambda: validate_status(status, check_files=False, review_data=bad_reviews),
        label="completed status row without mathematics/scope review",
    )
    bad_reviews = json.loads(json.dumps(review_data))
    bad_reviews["reviews"][0]["reviewer"] += " "
    require_rejected(
        lambda: validate_status(status, check_files=False, review_data=bad_reviews),
        label="review identity with surrounding whitespace",
    )

    for bad_version in (True, []):
        bad_domains = json.loads(json.dumps(finding_domain_data))
        bad_domains["schema_version"] = bad_version
        require_rejected(
            lambda bad_domains=bad_domains: validate_finding_domains(
                bad_domains, review_data),
            label=f"finding domain with strict-invalid version {bad_version!r}",
        )
    bad_domains = json.loads(json.dumps(finding_domain_data))
    bad_domains["events"].pop(0)
    require_rejected(
        lambda: validate_finding_domains(bad_domains, review_data),
        label="finding domain with an erased authoritative event",
    )
    bad_domains = json.loads(json.dumps(finding_domain_data))
    bad_domains["events"][22]["disposition"] = "closed"
    require_rejected(
        lambda: validate_finding_domains(bad_domains, review_data),
        label="finding domain with a rewritten NOT CLEAR disposition",
    )

    def future_closure_fixture() -> tuple[dict, dict]:
        fixture_reviews = json.loads(json.dumps(review_data))
        fixture_domains = json.loads(json.dumps(finding_domain_data))
        fixture_reviews["reviews"].extend(({
            "id": "P8-TEST-ORIGIN",
            "phase": 8,
            "role": "engineering",
            "reviewer": "/root/phase8_architect",
            "outcome": "not_clear",
            "counts": {"blockers": 0, "majors": 1, "minors": 0},
            "reviewed_deliverables": ["P8-INTEGRATION"],
            "findings": ["P8-TEST-F001"],
            "closes": [],
        }, {
            "id": "P8-TEST-CLOSE",
            "phase": 8,
            "role": "engineering",
            "reviewer": "/root/phase8_engineering_reviewer",
            "outcome": "clear",
            "counts": {"blockers": 0, "majors": 0, "minors": 0},
            "reviewed_deliverables": ["P8-INTEGRATION"],
            "findings": [],
            "closes": ["P8-TEST-F001"],
        }))
        fixture_domains["events"].extend(({
            "sequence": len(fixture_domains["events"]),
            "event": "opened",
            "phase": 8,
            "role": "engineering",
            "reviewed_deliverables": ["P8-INTEGRATION"],
            "review_id": "P8-TEST-ORIGIN",
            "finding_ids": ["P8-TEST-F001"],
            "disposition": "open",
        }, {
            "sequence": len(fixture_domains["events"]) + 1,
            "event": "closed",
            "phase": 8,
            "role": "engineering",
            "reviewed_deliverables": ["P8-INTEGRATION"],
            "review_id": "P8-TEST-CLOSE",
            "finding_ids": ["P8-TEST-F001"],
            "disposition": "closed",
        }))
        return fixture_reviews, fixture_domains

    future_reviews, future_domains = future_closure_fixture()
    validate_finding_domains(future_domains, future_reviews)

    bad_reviews, bad_domains = future_closure_fixture()
    bad_reviews["reviews"][-1]["role"] = "mathematics_scope"
    bad_domains["events"][-1]["role"] = "mathematics_scope"
    require_rejected(
        lambda: validate_finding_domains(bad_domains, bad_reviews),
        label="finding closure performed by a cross-role review",
    )
    bad_reviews, bad_domains = future_closure_fixture()
    bad_reviews["reviews"][-1]["reviewed_deliverables"] = ["P7-RESEARCH"]
    bad_domains["events"][-1]["reviewed_deliverables"] = ["P7-RESEARCH"]
    require_rejected(
        lambda: validate_finding_domains(bad_domains, bad_reviews),
        label="finding closure crossing reviewed-deliverable domains",
    )
    bad_reviews, bad_domains = future_closure_fixture()
    bad_reviews["reviews"][-1]["phase"] = 7
    bad_domains["events"][-1]["phase"] = 7
    require_rejected(
        lambda: validate_finding_domains(bad_domains, bad_reviews),
        label="finding closure crossing review phases",
    )
    bad_reviews, bad_domains = future_closure_fixture()
    bad_reviews["reviews"][-2:] = reversed(bad_reviews["reviews"][-2:])
    require_rejected(
        lambda: validate_finding_domains(bad_domains, bad_reviews),
        label="finding closure recorded before its NOT CLEAR review",
    )
    bad_reviews, bad_domains = future_closure_fixture()
    bad_domains["events"][-1]["disposition"] = "open"
    require_rejected(
        lambda: validate_finding_domains(bad_domains, bad_reviews),
        label="finding close without an explicit closed disposition",
    )
    unclosed_phase8_domains = json.loads(json.dumps(finding_domain_data))
    unclosed_phase8_domains["events"] = [
        event for event in unclosed_phase8_domains["events"]
        if not (event["event"] == "closed" and event["phase"] == 8)
    ]
    for sequence, event in enumerate(unclosed_phase8_domains["events"]):
        event["sequence"] = sequence
    unclosed_phase8_review_data = json.loads(json.dumps(review_data))
    unclosed_phase8_review_data["reviews"] = [
        review for review in unclosed_phase8_review_data["reviews"]
        if not (review["outcome"] == "clear" and review["phase"] == 8
                and review["closes"])
    ]
    require_rejected(
        lambda: validate_finding_domains(
            unclosed_phase8_domains, unclosed_phase8_review_data,
            maximum_phase=8),
        label="unclosed retained Phase-8 findings at final closeout",
    )

    bad_closeout_status = json.loads(json.dumps(status))
    next(row for row in bad_closeout_status["deliverables"]
         if row["id"] == "P7-RESEARCH")["state"] = "pending"
    require_rejected(
        lambda: validate_closeout_prerequisites(
            data, bad_closeout_status, review_data,
            finding_domain_data, research_text),
        label="Phase 8 started before Phase 7 closed",
    )
    bad_closeout_status = json.loads(json.dumps(status))
    next(row for row in bad_closeout_status["deliverables"]
         if row["id"] == "P5-THEOREMS")["state"] = "pending"
    require_rejected(
        lambda: validate_closeout_prerequisites(
            data, bad_closeout_status, review_data,
            finding_domain_data, research_text),
        label="optional theorem program hidden as pending",
    )
    first_open_claim = next(
        claim["id"] for claim in data["claims"] if claim["status"] == "open")
    require_rejected(
        lambda: validate_closeout_prerequisites(
            data, status, review_data, finding_domain_data,
            research_text.replace(f"`{first_open_claim}`", "`REMOVED-OPEN-CLAIM`"),
        ),
        label="research registry with a missing live open claim",
    )
    require_rejected(
        lambda: validate_closeout_prerequisites(
            data, status, review_data, finding_domain_data,
            research_text.replace(
                f"`{PHASE5_THEOREM_NODES[0]}`", "`REMOVED-THEOREM-NODE`"),
        ),
        label="research registry with a missing Phase-5 theorem node",
    )
    unlabeled_endpoint = next(iter(REQUIRED_RESEARCH_ENDPOINTS))
    require_rejected(
        lambda: validate_closeout_prerequisites(
            data, status, review_data, finding_domain_data,
            research_text.replace(
                f"`{unlabeled_endpoint}`", "`REMOVED-UNLABELED-ENDPOINT`"),
        ),
        label="research registry without the unlabeled K3,3 endpoint",
    )
    unclosed_reviews = json.loads(json.dumps(review_data))
    unclosed_reviews["reviews"].append({
        "id": "P7-TEST-NOT-CLEAR",
        "phase": 7,
        "role": "engineering",
        "reviewer": "/root/phase8_architect",
        "outcome": "not_clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 1},
        "reviewed_deliverables": ["P7-RESEARCH"],
        "findings": ["P7-TEST-UNCLOSED-F001"],
        "closes": [],
    })
    require_rejected(
        lambda: validate_closeout_prerequisites(
            data, status, unclosed_reviews,
            finding_domain_data, research_text),
        label="retained not-clear review with an unclosed finding",
    )
    unclosed_phase8_reviews = json.loads(json.dumps(review_data))
    unclosed_phase8_reviews["reviews"].append({
        "id": "P8-TEST-NOT-CLEAR",
        "phase": 8,
        "role": "mathematics_scope",
        "reviewer": "/root/phase8_architect",
        "outcome": "not_clear",
        "counts": {"blockers": 0, "majors": 1, "minors": 0},
        "reviewed_deliverables": ["P8-INTEGRATION"],
        "findings": ["P8-TEST-UNCLOSED-F001"],
        "closes": [],
    })
    completed_closeout_status = json.loads(json.dumps(status))
    next(row for row in completed_closeout_status["deliverables"]
         if row["id"] == "P8-INTEGRATION")["state"] = "complete"
    require_rejected(
        lambda: validate_closeout_prerequisites(
            data, completed_closeout_status, unclosed_phase8_reviews,
            finding_domain_data, research_text),
        label="complete Phase 8 with an unclosed Phase-8 finding",
    )
    malformed_not_clear = json.loads(json.dumps(unclosed_reviews))
    malformed_not_clear["reviews"][-1]["findings"] = []
    require_rejected(
        lambda: validate_review_registry(malformed_not_clear),
        label="not-clear severity count without named finding IDs",
    )
    for operator in ("&&", "||", "|", ">", "<", ";"):
        require_rejected(
            lambda operator=operator: validate_acceptance_command(
                f"python validate_claims.py {operator} no-such-command",
                "mutated acceptance command",
            ),
            label=f"acceptance command with shell operator {operator}",
        )
    for payload in ("$(id)", "`id`", "\nprintf injected", "\rprintf injected"):
        require_rejected(
            lambda payload=payload: validate_acceptance_command(
                f"python validate_claims.py {payload}",
                "mutated acceptance command",
            ),
            label=f"acceptance command with shell payload {payload!r}",
        )
    for hostile_command in (
        "python 'validate_claims.py",
        "python phase1_checks.py --unexpected",
        "python -m json",
        "python -m compileall -q . extra",
        "python -B phase1_checks.py",
    ):
        require_rejected(
            lambda hostile_command=hostile_command: validate_acceptance_command(
                hostile_command, "mutated acceptance command"),
            label=f"non-allowlisted command grammar {hostile_command!r}",
        )
    with patch.object(
        importlib.util, "find_spec", side_effect=RuntimeError("lookup attack"),
    ):
        require_rejected(
            lambda: validate_acceptance_command(
                "python -m compileall -q .", "mutated module lookup"),
            label="module lookup exception wrapped as verification rejection",
        )

    duplicate_registry = json.loads(json.dumps(data))
    duplicate_registry["claims"][0]["artifacts"].append(
        duplicate_registry["claims"][0]["artifacts"][0])
    require_rejected(
        lambda: validate_registry(duplicate_registry, check_files=False),
        label="claim with duplicate artifact paths",
    )
    duplicate_status = json.loads(json.dumps(status))
    duplicate_row = next(
        row for row in duplicate_status["deliverables"] if row["evidence"])
    duplicate_row["evidence"].append(duplicate_row["evidence"][0])
    require_rejected(
        lambda: validate_status(duplicate_status, check_files=False),
        label="status row with duplicate evidence paths",
    )

    with TemporaryDirectory(prefix="phase8-path-attacks-") as directory:
        fixture_root = Path(directory).resolve()
        (fixture_root / "ok.py").write_text("pass\n", encoding="utf-8")
        (fixture_root / "nested").mkdir()
        (fixture_root / "nested" / "ok.json").write_text(
            "{}\n", encoding="utf-8")
        (fixture_root / "file-link.py").symlink_to(fixture_root / "ok.py")
        (fixture_root / "directory-link").symlink_to(
            fixture_root / "nested", target_is_directory=True)
        os.mkfifo(fixture_root / "special.py")
        validate_repository_file("ok.py", "valid path fixture", root=fixture_root)
        validate_repository_file(
            "nested/ok.json", "valid nested path fixture",
            root=fixture_root, suffix=".json")
        for hostile_path in (
            str(fixture_root / "ok.py"),
            "../ok.py", "nested/../ok.py", "nested//ok.json",
            "nested", "file-link.py", "directory-link/ok.json", "special.py",
        ):
            require_rejected(
                lambda hostile_path=hostile_path: validate_repository_file(
                    hostile_path, "hostile repository path", root=fixture_root),
                label=f"non-regular or non-normalized path {hostile_path!r}",
            )
    print("malformed registry/status fixtures rejected")
    print("historical scope quarantine: PASS")
    print(f"claims/status/manifest: PASS ({len(data['claims'])} live claims)")


if __name__ == "__main__":
    main()
