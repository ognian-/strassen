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
CLAIM_KEYS = {
    "id", "statement", "status", "context", "descent", "artifacts",
    "verification", "parent_row", "restricted_instance_of", "deferral",
    "waiver",
}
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
ID_PATTERN = re.compile(r"^[A-Z0-9-]+(?:/[A-Z0-9-]+)*$")
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
REVIEWER_PATTERN = re.compile(r"^/root/[a-z][a-z0-9_]*(?:/[a-z][a-z0-9_]*)*$")
SAFE_COMMAND_TOKEN_PATTERN = re.compile(r"^[A-Za-z0-9_./=:+-]+$")
SHELL_CONTROL_CHARS = frozenset(";&|<>")
REVIEW_ROOT_KEYS = {"schema_version", "reviews"}
REVIEW_KEYS = {
    "id", "phase", "role", "reviewer", "outcome", "counts",
    "reviewed_deliverables", "findings", "closes",
}
PLAN_REVIEW_KEYS = REVIEW_KEYS | {"record"}
REVIEW_COUNT_KEYS = {"blockers", "majors", "minors"}
EVIDENCE_ROOT_KEYS = {"schema_version", "records"}
EVIDENCE_KEYS = {"deliverable_id", "date", "result", "commands", "review_ids"}
EVIDENCE_FROZEN_REPORT_KEYS = {"path", "sha256"}
EVIDENCE_WITH_FROZEN_REPORT_KEYS = EVIDENCE_KEYS | {"frozen_report"}
EVIDENCE_WITH_FROZEN_REPORTS_KEYS = EVIDENCE_KEYS | {"frozen_reports"}
EVIDENCE_WITH_FINAL_REVIEW_KEYS = EVIDENCE_KEYS | {
    "review_memos", "checkpoint_bindings", "review_audit_domains",
}
EVIDENCE_REVIEW_MEMO_KEYS = {"review_id", "path", "sha256"}
EVIDENCE_CHECKPOINT_BINDING_KEYS = {"path", "sha256"}
EVIDENCE_REVIEW_AUDIT_KEYS = {"finding_ids", "source_ledgers"}
EVIDENCE_COMMAND_KEYS = {"command", "result"}
SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")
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
    "P5A-REGISTRY": (0, True), "P5A-SYMMETRY": (1, True),
    "P5A-PROP-SIGNATURE": (2, True),
    "P5A-TRANSITION-PRESENTATION": (3, True),
    "P5A-SYNDROME-CENSUS": (4, True),
    "P5A-DIAGRAM-MATROID": (5, True),
    "P5A-CLASSIFICATION-ASSEMBLIES": (6, True),
    "P5A-INTEGRATION": (7, True),
}
EXPECTED_STATUS_IDS = frozenset(EXPECTED_DELIVERABLE_DOMAIN)
P5A_PHASE_ROWS = (
    "P5A-REGISTRY", "P5A-SYMMETRY", "P5A-PROP-SIGNATURE",
    "P5A-TRANSITION-PRESENTATION", "P5A-SYNDROME-CENSUS",
    "P5A-DIAGRAM-MATROID", "P5A-CLASSIFICATION-ASSEMBLIES",
    "P5A-INTEGRATION",
)
P5A_PHASE5_SIGNING_REVIEW_IDS = (
    "P5A-P5-MATH-2", "P5A-P5-ENG-2",
)
P5A_PHASE5_FINAL_REVIEW_IDS = (
    "P5A-P5-MATH-3", "P5A-P5-ENG-3",
)
P5A_PHASE6_SIGNING_REVIEW_IDS = (
    "P5A-P6-MATH-2", "P5A-P6-CERT-2", "P5A-P6-ENG-4",
)
P5A_PHASE6_FINAL_REVIEW_IDS = (
    "P5A-P6-MATH-3", "P5A-P6-CERT-3", "P5A-P6-ENG-16",
)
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
    "p5_phase0_checks.py": (
        "registry taxonomy: PASS (114 typed rows; 64 research OPEN rows)",
        "historical semantic lint: PASS (120 threads; 18 policy exclusions)",
        "deferral reviewer sign-off: PASS",
        "P5 PHASE 0 CHECKS PASS",
    ),
    "p5_phase1_checks.py": (
        "modular setting; orbit and fixed-point data",
        "orbit-assignment mutation: REJECTED",
        "fixed-space mutation: REJECTED",
        "strict-schema and bounded-loader mutations: REJECTED",
        "malformed and non-group declared actions: REJECTED",
        "proper residual subgroup propagation: PASS",
        "P5 PHASE 1 CHECKS PASS (independently reviewed and complete)",
    ),
    "p5_phase2_checks.py": (
        "phase2 bound producer/feed augmented-hub and mutation gates [ok]",
        "phase2 polynomial nested-hub validation/work gates [ok]",
        "phase2 deterministic distribute/collect inverse gates [ok]",
        "phase2 canonical shells and public-boundary revalidation gates [ok]",
        "phase2 foundational proof and OPEN research-boundary gates [ok]",
        "phase2 strict bounded report and review-lifecycle gates [ok]",
        "phase2 unmodified Phase-4 and registry normal/-O regressions [ok]",
        "P5 PHASE 2 CHECKS PASS",
    ),
    "p5_phase7_checks.py": (
        "phase7 registration formulations and nonclaims [ok]",
        "phase7 global taxonomy terminal and parent resolution [ok]",
        "phase7 historical threads and cited reviews [ok]",
        "phase7 source review disposition and unsigned lifecycle [ok]",
        "phase7 hostile schema and mutation fixtures [ok]",
        "phase7 optimization-independent checks [ok]",
        "P5 PHASE 7 CHECKS PASS",
    ),
}
P5_PHASE_GATE_SCRIPT_ORDER = (
    "p5_phase0_checks.py", "p5_phase1_checks.py",
    "p5_phase2_checks.py", "p5_phase3_checks.py",
    "p5_phase4_checks.py", "p5_phase5_checks.py",
    "p5_phase6_checks.py", "p5_phase7_checks.py",
)
P5A_MANIFEST_GATE_SPECS = {
    "P5A-REGISTRY": (0, "p5_phase0_checks.py", frozenset({"complete"})),
    "P5A-SYMMETRY": (1, "p5_phase1_checks.py", frozenset({"complete"})),
    "P5A-PROP-SIGNATURE": (
        2, "p5_phase2_checks.py", frozenset({"complete"})),
    "P5A-INTEGRATION": (
        7, "p5_phase7_checks.py", frozenset({"in_progress", "complete"})),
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
    "transition_presentation", "relation_bridges", "syndrome_census",
    "wiring_diagram", "matroid_polynomial",
    "classification_common", "gf2_exhaustion", "gf2_tangent_stabilizer",
    "k33_reconstruction", "q_classification_attempts", "n3_cross_corpus",
    "n3_degeneration_probe", "classification_assemblies",
)
SCRIPT_ARGUMENT_ALLOWLIST = {
    "audit1_factor_matroids.py": {()}, "delsarte_lp.py": {()},
    "gadget_isotropy.py": {()}, "laderman_link.py": {()},
    "phase1_checks.py": {()}, "phase2_checks.py": {()},
    "phase3_checks.py": {()}, "phase4_checks.py": {()},
    "phase5_checks.py": {()}, "phase6_checks.py": {()},
    "phase7_checks.py": {()}, "syzygy_basis.py": {()},
    "validate_claims.py": {()},
    "p5_phase0_checks.py": {()},
    "p5_phase1_checks.py": {()},
    "p5_phase2_checks.py": {()},
    "p5_phase3_checks.py": {()},
    "p5_phase4_checks.py": {()},
    "p5_phase5_checks.py": {()},
    "p5_phase6_checks.py": {()},
    "p5_phase7_checks.py": {()},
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
TAXONOMY_ROOT_KEYS = {
    "schema_version", "plan", "registration_formulations",
    "normative_rows_sha256",
    "coverage_ledger_schema", "section13_parent_ids", "research_open_ids",
    "additional_row_ids", "normative_rows", "claim_bindings",
    "retirement_waivers",
}
TAXONOMY_ROW_KEYS = {
    "id", "role", "parent_rows", "restricted_instance_of", "status",
    "phase", "research_row", "analysis_context", "scope",
    "allowed_terminal_states", "evidence_contract", "activation_contract",
    "coverage", "deferral", "thread_ids", "plan_disposition",
}
TAXONOMY_ROLES = {
    "maximal_parent", "restricted_instance", "attempt", "prerequisite",
    "related_result", "registration", "conditional_target",
}
TAXONOMY_TERMINALS = {
    "maximal_parent": ["THM", "THM-NEG", "EXP_INCONCLUSIVE", "DEFERRED"],
    "restricted_instance": ["THM", "THM-NEG", "EXP_INCONCLUSIVE"],
    "attempt": ["THM", "THM-NEG", "EXP_INCONCLUSIVE"],
    "conditional_target": ["THM", "THM-NEG", "EXP_INCONCLUSIVE"],
    "prerequisite": ["ENG_COMPLETE", "EXP_INCONCLUSIVE"],
    "related_result": ["ENG_COMPLETE", "EXP_INCONCLUSIVE"],
    "registration": ["REGISTERED"],
}
TAXONOMY_EVIDENCE_KEYS = {
    "positive", "negative", "inconclusive", "normal_mode_required",
    "optimized_mode_required", "mutation_fixture_required",
}
TAXONOMY_COVERAGE_KEYS = {
    "ledger_schema", "universe_id", "universe", "closed_branch_universe",
    "branch_ids", "cap", "ledger_required_for_inconclusive",
}
TAXONOMY_LEDGER_KEYS = {
    "id", "required_fields", "allowed_dispositions", "completion_rule",
}
TAXONOMY_LEDGER_FIELDS = [
    "row_id", "universe_id", "branch_id", "disposition", "cap",
    "evidence", "unexplored",
]
TAXONOMY_LEDGER_DISPOSITIONS = [
    "exact-positive", "exact-negative", "capped-inconclusive", "open",
]
TAXONOMY_BINDING_KEYS = {"claim_id", "row_ids"}
ACTIVATION_CONTRACT_KEYS = {
    "prerequisite_row", "activation_terminal", "nonactivation_terminals",
    "nonactivation_disposition", "phase", "deliverable_id",
    "terminal_record_required", "terminal_record_hash_required",
    "terminal_record_schema", "certificate_kinds",
    "fixture_evidence_allowed", "required_reviewer_count",
    "required_reviewer_roles", "independent_reviewers_required",
}
MAXIMAL_SCOPE_DEFERRAL_KEYS = {
    "type", "scope", "rationale", "phase", "deliverable_id",
    "reviewer_ids",
}
PREREQUISITE_DEFERRAL_KEYS = {
    "type", "scope", "rationale", "prerequisite_row",
    "prerequisite_terminal", "terminal_record", "terminal_record_sha256",
    "phase", "deliverable_id", "reviewer_ids",
}
PREREQUISITE_TERMINAL_RECORD_SCHEMA = \
    "P5-PREREQUISITE-TERMINAL-RECORD-V1"
MAX_PREREQUISITE_TERMINAL_RECORD_BYTES = 65_536
MAX_PREREQUISITE_CERTIFICATE_BYTES = 262_144
MAX_PREREQUISITE_JSON_INTEGER_DIGITS = 24
MAX_PREREQUISITE_JSON_DEPTH = 48
MAX_PREREQUISITE_JSON_NODES = 25_000
PREREQUISITE_TERMINAL_RECORD_KEYS = {
    "schema_version", "record_type", "fixture_only", "row_id", "terminal",
    "phase", "deliverable_id", "review_ids", "certificate",
}
TERMINAL_CERTIFICATE_REFERENCE_KEYS = {"kind", "path", "sha256"}
CONSTRUCTOR_OBSTRUCTION_KEYS = {
    "schema_version", "certificate_type", "fixture_only", "row_id",
    "terminal", "source_expression", "obstruction", "verifier_evidence",
}
SOURCE_EXPRESSION_EVIDENCE_KEYS = {
    "kind", "row_id", "expression", "path", "sha256",
}
OBSTRUCTION_EVIDENCE_KEYS = {
    "kind", "row_id", "terminal", "statement", "path", "sha256",
}
VERIFIER_EVIDENCE_KEYS = {
    "kind", "row_id", "terminal", "command", "path", "sha256",
}
CONSTRUCTOR_COVERAGE_CERTIFICATE_KEYS = {
    "schema_version", "certificate_type", "fixture_only", "row_id",
    "terminal", "ledger_schema", "universe_id", "declared_cap", "branches",
    "complete",
}
CONSTRUCTOR_COVERAGE_BRANCH_KEYS = {
    "row_id", "universe_id", "branch_id", "disposition", "cap",
    "evidence", "unexplored",
}
COVERAGE_EVIDENCE_REFERENCE_KEYS = {"path", "sha256"}
SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")
CLAIM_DEFERRAL_KEYS = {"rationale", "reviewer_ids"}
RETIREMENT_KEYS = {
    "id", "type", "target_row", "phase", "deliverable_id", "rationale",
    "changed_artifacts", "reviewer_ids",
}
CLAIM_RETIREMENT_KEYS = RETIREMENT_KEYS - {"id"}
HISTORICAL_THREAD_KEYS = {
    "thread_id", "kind", "source_file", "line_anchor", "anchor_text",
    "summary", "disposition",
}
HISTORICAL_EXCLUSION_KEYS = {
    "source_file", "line_anchor", "anchor_text", "reason",
}
HISTORICAL_ROOT_KEYS = {
    "schema_version", "inventory_sha256", "lint_source_files",
    "marker_patterns", "threads", "policy_exclusions",
}
HISTORICAL_SOURCE_FILES = (
    "plan-1.md", "plan-2.md", "plan-3.md", "plan-4.md", "theory.md",
)
# Closure provenance may additionally bind only these explicitly enumerated,
# current theorem documents.  They are not part of the historical OPEN-marker
# lint universe above.
PHASE_CLOSURE_SOURCE_FILES = (
    "transition_presentation.md", "syndrome_census.md", "wiring_diagram.md",
    "matroid_polynomial.md", "classification_assemblies.md",
)
HISTORICAL_PATTERNS = (
    r"\bOPEN\b", r"\[Open\]", "open question", "future work",
    "remains open", "still open",
)
EXPECTED_TAXONOMY_ROWS_SHA256 = (
    "0958942bbc8944c74496c6a36ee73c0ca582fc0b4139dd9b9a2f3c38b1b4bf04"
)
EXPECTED_PHASE7_FORMULATIONS_SHA256 = (
    "26bc5e4e1e3fbdc7183c64454bbfb6a29b10af718445f049f8cb387f90e8fa43"
)
EXPECTED_RESEARCH_REGISTRY_SHA256 = (
    "f22b5d58ff6061ab6796bfe47efc0a4708542cb0a1bde03d040269538ea07f00"
)
EXPECTED_HISTORICAL_INVENTORY_SHA256 = (
    "ba7f32db983e9136ef62cec21192c84076afaa4e78b5e7f3deb2930bcf4a4ef0"
)
PLAN5_GREENE_CAP_CONTRACT = (
    "Phase-5 Greene cap contract: row-code complete G16 orbits cover at most "
    "4,096 characters; syzygy represented-matroid support-rank extraction "
    "covers weights at most 4."
)
PLAN5_CONSTRUCTOR_CAP_CONTRACT = (
    "Phase-5 preregistered constructor execution cap: admit at most 128 "
    "presentations; preflight witness 129 is not admitted; every unresolved "
    "branch and frontier is ledgered exactly."
)
PLAN5_ORBIT_CAP_CONTRACT = (
    "Phase-5 orbit cap: admit at most 4,096 characters and only complete G16 "
    "orbits; the first orbit crossing 4,096 is not partially admitted."
)
PLAN5_F13_ROWS = frozenset({
    "RR-P0-SIGNED-GRAM-DESCENT", "RR-P4-BOUNDED-LOCAL-GENERATION",
    "RR-P3-GENERAL-FINITE-NORMAL-FORM",
    "RR-P7-NEW-SUBSTITUTION-LOWER-BOUND",
    "P5-UNIVERSAL-SUBSTITUTION-ELIMINATION",
    "RR-P6-REMAINING-EXACT-Q-TANGENTS",
    "RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION",
    "RR-P7-SIGNED-INTEGRAL-KERNELS", "RR-P7-Z4-HULL",
})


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
        require(type(review) is dict, "review record must be a strict object")
        review_id = review["id"]
        require(type(review_id) is str and ID_PATTERN.fullmatch(review_id)
                and review_id not in index,
                f"invalid or duplicate review id {review_id!r}")
        if set(review) == PLAN_REVIEW_KEYS:
            require(review_id in {"P5-R1", "P5-R2", "P5-R3"},
                    f"{review_id}: unrecognized plan-review record")
            require(review["phase"] == "plan-5"
                    and review["outcome"] == "findings_returned",
                    f"{review_id}: invalid plan-review phase/outcome")
            require(review["role"] in {
                "mathematics_scope", "coverage_traceability",
            }, f"{review_id}: invalid plan-review role")
            nonempty_text(review["reviewer"], f"{review_id}.reviewer")
            counts = review["counts"]
            require(type(counts) is dict and set(counts) == REVIEW_COUNT_KEYS
                    and all(type(value) is int and value >= 0
                            for value in counts.values()),
                    f"{review_id}: invalid plan-review counts")
            validate_string_list(review["reviewed_deliverables"],
                                 f"{review_id}.reviewed_deliverables",
                                 nonempty=True)
            require(review["reviewed_deliverables"] == ["plan-5.md"],
                    f"{review_id}: plan review must bind plan-5.md")
            validate_string_list(review["findings"], f"{review_id}.findings",
                                 nonempty=True)
            require(review["closes"] == [],
                    f"{review_id}: source plan review cannot claim closure")
            require(review["record"] ==
                    f"reviews/p5-review-{review_id[-1]}.md",
                    f"{review_id}: wrong review artifact")
            validate_repository_file(review["record"], f"{review_id}.record")
            index[review_id] = review
            continue
        require(set(review) == REVIEW_KEYS,
                "review record has missing or extra properties")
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
    exclude_deliverable_prefix: str | None = None,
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
                and event["event"] in {
                    "legacy_closed", "opened", "closed", "mixed_closed"},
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

        if event_type == "mixed_closed":
            require(event["disposition"] == "closed"
                    and review["outcome"] == "clear"
                    and finding_ids == review["closes"],
                    f"mixed finding event {position} is not an exact clear close")
            saw_origin = False
            saw_legacy = False
            for finding_id in finding_ids:
                marker = (review_id, "closed", finding_id)
                require(marker not in accounted_review_findings,
                        f"finding close is accounted more than once: {finding_id}")
                accounted_review_findings.add(marker)
                key = (event["phase"], event["role"], finding_id)
                if key not in opened:
                    saw_legacy = True
                    continue
                saw_origin = True
                origin_event, origin_review = opened[key]
                require(origin_event["sequence"] < event["sequence"]
                        and review_positions[origin_review["id"]]
                        < review_positions[review_id]
                        and set(origin_review["reviewed_deliverables"])
                        & set(review["reviewed_deliverables"]),
                        f"mixed close precedes or crosses its origin: {finding_id}")
                require(key not in closed,
                        f"finding was closed more than once: {finding_id}")
                closed.add(key)
            require(saw_origin and saw_legacy,
                    f"mixed finding event {position} is not genuinely mixed")
            continue

        require(event["disposition"] == "closed"
                and review["outcome"] in {"clear", "not_clear"}
                and finding_ids == review["closes"],
                f"closing finding event {position} is not an exact review close")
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
        if review.get("phase") == "plan-5":
            continue
        if review["outcome"] == "not_clear":
            expected_review_findings.update(
                (review["id"], "opened", finding_id)
                for finding_id in review["findings"]
            )
        expected_review_findings.update(
            (review["id"], "closed", finding_id)
            for finding_id in review["closes"]
        )
    require(accounted_review_findings == expected_review_findings,
            "review findings and authoritative finding-domain events differ")

    if maximum_phase is not None:
        for key, (_, origin_review) in opened.items():
            excluded = (exclude_deliverable_prefix is not None
                        and all(deliverable.startswith(exclude_deliverable_prefix)
                                for deliverable in
                                origin_review["reviewed_deliverables"]))
            if origin_review["phase"] <= maximum_phase and not excluded:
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
        require(type(record) is dict and frozenset(record) in {
            frozenset(EVIDENCE_KEYS), frozenset(EVIDENCE_WITH_FROZEN_REPORT_KEYS),
            frozenset(EVIDENCE_WITH_FROZEN_REPORTS_KEYS),
            frozenset(EVIDENCE_WITH_FINAL_REVIEW_KEYS),
        },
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
        if "frozen_report" in record:
            require(deliverable_id == "P5A-PROP-SIGNATURE",
                    f"{deliverable_id}: frozen-report binding is not authorized")
            frozen = record["frozen_report"]
            require(type(frozen) is dict
                    and set(frozen) == EVIDENCE_FROZEN_REPORT_KEYS,
                    f"{deliverable_id}: malformed frozen-report binding")
            report_path = nonempty_text(
                frozen["path"], f"{deliverable_id}.frozen_report.path")
            require(report_path == "evidence/p5-phase-2-prop-signature.json",
                    f"{deliverable_id}: frozen-report path is not canonical")
            report_hash = frozen["sha256"]
            require(type(report_hash) is str
                    and SHA256_PATTERN.fullmatch(report_hash),
                    f"{deliverable_id}: frozen-report SHA-256 is malformed")
            validate_repository_file(
                report_path, f"{deliverable_id}.frozen_report.path", suffix=".json"
            )
            require(sha256((ROOT / report_path).read_bytes()).hexdigest()
                    == report_hash,
                    f"{deliverable_id}: frozen-report SHA-256 does not match")
        if "frozen_reports" in record:
            expected_frozen_report_bindings = {
                "P5A-TRANSITION-PRESENTATION": (
                    (
                        "evidence/p5-phase-3-transition-presentation.json",
                        "5e42c8ed346ef68b43773af4c17be03fcdba022497240972c25af8521f857b25",
                    ),
                    (
                        "evidence/p5-phase-3-relation-bridges.json",
                        "e088fe223d7851018500cbbb358a48ceecbc0b02ee0057a0de0f2ef285315748",
                    ),
                ),
                "P5A-SYNDROME-CENSUS": (
                    (
                        "evidence/p5-phase-4-syndrome-census.json",
                        "675f5227825278759aa3d405f0ab0992a567c869a13cb4e1c654ddf2fb12a001",
                    ),
                    (
                        "census_coverage.json",
                        "e63052aece41ab6953e7655ec851d928361c2a54b7ddc3602be6a8d0841338ab",
                    ),
                ),
                "P5A-DIAGRAM-MATROID": (
                    (
                        "evidence/p5-phase-5-diagram-matroid.json",
                        "2772a3859578e766095b093d340f1d9c33e4f4dda64a0b3134ed59aeff7093a4",
                    ),
                    (
                        "diagram_coverage.json",
                        "b1eb079097ad80f3f966b91979960c580e0abb35e35e336a6ad88ef3855fa542",
                    ),
                    (
                        "matroid_coverage.json",
                        "bf593125b1fdd6456d2cf815616ba2d61a368fe7e91c843f652bd28910897089",
                    ),
                    (
                        "evidence/p5-phase-5-constructor-terminal.json",
                        "d20e79df91f069bd0af61670bae749b566fc40e30013cdc22d85535dea15e955",
                    ),
                ),
                "P5A-CLASSIFICATION-ASSEMBLIES": (
                    (
                        "evidence/p5-phase-6-classification-assemblies.json",
                        "98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637",
                    ),
                    (
                        "classification_coverage.json",
                        "31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6",
                    ),
                ),
            }
            require(deliverable_id in expected_frozen_report_bindings,
                    f"{deliverable_id}: frozen-reports binding is not authorized")
            frozen_reports = record["frozen_reports"]
            require(type(frozen_reports) is list,
                    f"{deliverable_id}: frozen-reports binding is not a list")
            expected_frozen_reports = expected_frozen_report_bindings[deliverable_id]
            require(len(frozen_reports) == len(expected_frozen_reports),
                    f"{deliverable_id}: frozen-reports binding has the wrong length")
            for report_index, (frozen, expected) in enumerate(
                    zip(frozen_reports, expected_frozen_reports)):
                require(type(frozen) is dict
                        and set(frozen) == EVIDENCE_FROZEN_REPORT_KEYS,
                        f"{deliverable_id}: malformed frozen report {report_index}")
                report_path = nonempty_text(
                    frozen["path"],
                    f"{deliverable_id}.frozen_reports[{report_index}].path")
                report_hash = frozen["sha256"]
                require((report_path, report_hash) == expected,
                        f"{deliverable_id}: frozen report {report_index} is not canonical")
                require(type(report_hash) is str
                        and SHA256_PATTERN.fullmatch(report_hash),
                        f"{deliverable_id}: frozen report {report_index} SHA-256 is malformed")
                validate_repository_file(
                    report_path,
                    f"{deliverable_id}.frozen_reports[{report_index}].path",
                    suffix=".json",
                )
                require(sha256((ROOT / report_path).read_bytes()).hexdigest()
                        == report_hash,
                        f"{deliverable_id}: frozen report {report_index} SHA-256 does not match")
        if "review_memos" in record:
            require(deliverable_id == "P5A-INTEGRATION",
                    f"{deliverable_id}: final review bindings are not authorized")
            review_memos = record["review_memos"]
            require(type(review_memos) is list and len(review_memos) == 2,
                    "P5A-INTEGRATION: final review memo domain is not exact")
            memo_ids: list[str] = []
            memo_paths: list[str] = []
            for position, memo in enumerate(review_memos):
                require(type(memo) is dict
                        and set(memo) == EVIDENCE_REVIEW_MEMO_KEYS,
                        f"P5A-INTEGRATION: malformed review memo {position}")
                memo_ids.append(nonempty_text(
                    memo["review_id"], f"review_memos[{position}].review_id"))
                memo_paths.append(nonempty_text(
                    memo["path"], f"review_memos[{position}].path"))
                _validate_sha256(
                    memo["sha256"], f"review_memos[{position}].sha256")
            require(len(set(memo_ids)) == len(set(memo_paths)) == 2,
                    "P5A-INTEGRATION: final review memos are duplicated")
            checkpoints = record["checkpoint_bindings"]
            require(type(checkpoints) is list and bool(checkpoints),
                    "P5A-INTEGRATION: checkpoint bindings are absent")
            checkpoint_paths: list[str] = []
            for position, binding in enumerate(checkpoints):
                require(type(binding) is dict
                        and set(binding) == EVIDENCE_CHECKPOINT_BINDING_KEYS,
                        f"P5A-INTEGRATION: malformed checkpoint {position}")
                checkpoint_paths.append(nonempty_text(
                    binding["path"], f"checkpoint_bindings[{position}].path"))
                _validate_sha256(
                    binding["sha256"], f"checkpoint_bindings[{position}].sha256")
            require(len(checkpoint_paths) == len(set(checkpoint_paths)),
                    "P5A-INTEGRATION: checkpoint paths are duplicated")
            audits = record["review_audit_domains"]
            require(type(audits) is dict and list(audits) == memo_ids,
                    "P5A-INTEGRATION: review audit domain is reordered")
            for review_id, audit in audits.items():
                require(type(audit) is dict
                        and set(audit) == EVIDENCE_REVIEW_AUDIT_KEYS,
                        f"{review_id}: malformed final audit domain")
                validate_string_list(
                    audit["finding_ids"], f"{review_id}.finding_ids",
                    nonempty=True)
                validate_string_list(
                    audit["source_ledgers"], f"{review_id}.source_ledgers",
                    nonempty=True)
        index[deliverable_id] = record
    return index


def validate_registry(data: object, *, check_files: bool = True) -> None:
    require(type(data) is dict, "registry root must be a strict object")
    require(set(data) == REGISTRY_KEYS, "registry has missing or extra properties")
    require(type(data.get("schema_version")) is int
            and data["schema_version"] == 2,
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
        for relation_key in ("parent_row", "restricted_instance_of"):
            relation = claim[relation_key]
            require(relation is None or
                    (type(relation) is str and ID_PATTERN.fullmatch(relation)
                     and relation != claim_id),
                    f"{claim_id}: invalid {relation_key}")
        require(claim["restricted_instance_of"] is None
                or claim["parent_row"] == claim["restricted_instance_of"],
                f"{claim_id}: scalar restricted instance must agree with parent_row")
        deferral = claim["deferral"]
        require(deferral is None or
                (type(deferral) is dict
                 and set(deferral) == CLAIM_DEFERRAL_KEYS),
                f"{claim_id}: invalid deferral")
        if deferral is not None:
            nonempty_text(deferral["rationale"], f"{claim_id}.deferral.rationale")
            reviewers = validate_string_list(
                deferral["reviewer_ids"], f"{claim_id}.deferral.reviewer_ids")
            require(len(reviewers) <= 2
                    and all(ID_PATTERN.fullmatch(item) for item in reviewers),
                    f"{claim_id}: invalid deferral reviewers")
            require(claim["status"] == "open",
                    f"{claim_id}: only an OPEN row may carry a deferral")
        waiver = claim["waiver"]
        require(waiver is None or
                (type(waiver) is dict
                 and set(waiver) == CLAIM_RETIREMENT_KEYS),
                f"{claim_id}: invalid waiver")
        if waiver is not None:
            require(waiver["type"] == "retirement",
                    f"{claim_id}: unsupported waiver type")
            require(waiver["target_row"] == claim_id,
                    f"{claim_id}: retirement target differs from its claim")
            require(type(waiver["phase"]) is int
                    and 0 <= waiver["phase"] <= 8,
                    f"{claim_id}: retirement phase is invalid")
            require(type(waiver["deliverable_id"]) is str
                    and ID_PATTERN.fullmatch(waiver["deliverable_id"]),
                    f"{claim_id}: retirement deliverable is invalid")
            nonempty_text(waiver["rationale"], f"{claim_id}.waiver.rationale")
            changed = validate_string_list(
                waiver["changed_artifacts"],
                f"{claim_id}.waiver.changed_artifacts", nonempty=True)
            if check_files:
                for index, artifact in enumerate(changed):
                    validate_repository_file(
                        artifact, f"{claim_id}.waiver.changed_artifacts[{index}]")
            reviewers = validate_string_list(
                waiver["reviewer_ids"], f"{claim_id}.waiver.reviewer_ids",
                nonempty=True)
            require(len(reviewers) == 2
                    and all(ID_PATTERN.fullmatch(item) for item in reviewers),
                    f"{claim_id}: retirement needs exactly two review IDs")
            require(deferral is None,
                    f"{claim_id}: retirement and deferral cannot coexist")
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
    for claim in claims:
        for relation_key in ("parent_row", "restricted_instance_of"):
            relation = claim[relation_key]
            if relation is not None:
                require(relation in seen,
                        f"{claim['id']}: dangling {relation_key} {relation}")
    claim_index = {claim["id"]: claim for claim in claims}
    visiting: set[str] = set()
    visited: set[str] = set()
    def visit_claim(claim_id: str) -> None:
        require(claim_id not in visiting,
                f"live-claim relationship cycle reaches {claim_id}")
        if claim_id in visited:
            return
        visiting.add(claim_id)
        parent = claim_index[claim_id]["parent_row"]
        if parent is not None:
            visit_claim(parent)
        visiting.remove(claim_id)
        visited.add(claim_id)
    for claim_id in claim_index:
        visit_claim(claim_id)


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
        waiver = row["waiver"]
        require(waiver is None or type(waiver) in {str, dict},
                f"{row_id}: waiver must be null, legacy text, or a strict object")
        if type(waiver) is dict:
            require(set(waiver) == CLAIM_RETIREMENT_KEYS
                    and waiver["type"] == "retirement",
                    f"{row_id}: only a typed retirement waiver is permitted")
            require(type(waiver["target_row"]) is str
                    and ID_PATTERN.fullmatch(waiver["target_row"]),
                    f"{row_id}: retirement target is malformed")
            require(type(waiver["phase"]) is int
                    and waiver["phase"] == row["phase"],
                    f"{row_id}: retirement phase differs from status phase")
            require(waiver["deliverable_id"] == row_id,
                    f"{row_id}: status retirement must bind its deliverable")
            nonempty_text(waiver["rationale"], f"{row_id}.waiver.rationale")
            changed = validate_string_list(
                waiver["changed_artifacts"],
                f"{row_id}.waiver.changed_artifacts", nonempty=True)
            if check_files:
                for index, artifact in enumerate(changed):
                    validate_repository_file(
                        artifact, f"{row_id}.waiver.changed_artifacts[{index}]")
            reviewers = validate_string_list(
                waiver["reviewer_ids"], f"{row_id}.waiver.reviewer_ids",
                nonempty=True)
            require(len(reviewers) == 2
                    and all(ID_PATTERN.fullmatch(item) for item in reviewers),
                    f"{row_id}: retirement waiver needs exactly two review IDs")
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
    p5a_rows = [row for row in rows if row["id"].startswith("P5A-")]
    require(tuple(row["id"] for row in p5a_rows) == P5A_PHASE_ROWS,
            "Plan-5 deliverables are missing, reordered, or extended")
    require(all(row["phase"] == phase
                for phase, row in enumerate(p5a_rows)),
            "Plan-5 deliverable phases are not the strict 0-through-7 order")
    require(all(row["state"] != "open" for row in p5a_rows),
            "Plan-5 finite deliverables cannot use the OPEN state")
    require(sum(row["state"] == "in_progress" for row in p5a_rows) <= 1,
            "more than one Plan-5 phase is in progress")
    for position, row in enumerate(p5a_rows):
        if row["state"] == "pending":
            require(not row["artifacts"] and not row["evidence"]
                    and not row["review_ids"] and row["waiver"] is None,
                    f"{row['id']}: pending Plan-5 phase carries started-phase metadata")
        if row["state"] in {"in_progress", "complete"}:
            require(all(prior["state"] == "complete"
                        for prior in p5a_rows[:position]),
                    f"{row['id']}: Plan-5 phase started before every prior phase completed")
    for row in rows:
        require((row["phase"], row["required"])
                == EXPECTED_DELIVERABLE_DOMAIN[row["id"]],
                f"{row['id']}: phase/required domain differs from Plan 4")
        if row["id"] == "P5-THEOREMS":
            require(row["waiver"] == P5_OPEN_WAIVER,
                    "P5-THEOREMS has the wrong explicit OPEN boundary")
        elif row["waiver"] is not None:
            require(type(row["waiver"]) is dict
                    and row["waiver"].get("type") == "retirement",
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
            signed_review_transition = (
                (row_id == "P5A-DIAGRAM-MATROID"
                 and tuple(record["review_ids"]) ==
                    P5A_PHASE5_SIGNING_REVIEW_IDS
                 and tuple(row["review_ids"]) == P5A_PHASE5_FINAL_REVIEW_IDS)
                or
                (row_id == "P5A-CLASSIFICATION-ASSEMBLIES"
                 and tuple(record["review_ids"]) ==
                    P5A_PHASE6_SIGNING_REVIEW_IDS
                 and tuple(row["review_ids"]) == P5A_PHASE6_FINAL_REVIEW_IDS)
            )
            require(record["review_ids"] == row["review_ids"]
                    or signed_review_transition,
                    f"{row_id}: evidence review IDs do not match the status row "
                    "or its exact signed-to-final review transition")
            if signed_review_transition:
                signing_reviews = []
                for review_id in record["review_ids"]:
                    require(review_id in review_index,
                            f"{row_id}: unknown signing review id {review_id}")
                    review = review_index[review_id]
                    require(review["outcome"] == "clear"
                            and review["phase"] == row["phase"]
                            and row_id in review["reviewed_deliverables"],
                            f"{row_id}: signing review {review_id} is not a clear "
                            "deliverable-bound phase review")
                    signing_reviews.append(review)
                expected_signing_roles = (
                    {"mathematics_scope", "engineering"}
                    if row_id == "P5A-DIAGRAM-MATROID" else
                    {"mathematics_scope", "adversarial_certificate",
                     "engineering"}
                )
                require(len({review["reviewer"] for review in signing_reviews}) >= 2
                        and {review["role"] for review in signing_reviews} ==
                            expected_signing_roles,
                        f"{row_id}: signing reviews lack independent required roles")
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
    manifested_script_order: list[str] = []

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
        manifested_script_order.append(entry.script)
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
                require(row["required"] is True,
                        f"manifest deliverable is not required work: "
                        f"{deliverable_id}")
                require(entry.script in row["artifacts"],
                        f"{deliverable_id}: phase-gate script is not a declared artifact")
                require(row["acceptance"] == [
                    f"python {entry.script}", f"python -O {entry.script}",
                ], f"{deliverable_id}: acceptance and phase manifest entry differ")
                if deliverable_id.startswith("P5A-"):
                    require(deliverable_id in P5A_MANIFEST_GATE_SPECS,
                            f"{deliverable_id}: unsupported Plan-5 manifest gate")
                    expected_phase, expected_script, allowed_states = \
                        P5A_MANIFEST_GATE_SPECS[deliverable_id]
                    require(row["phase"] == expected_phase
                            and entry.script == expected_script
                            and row["state"] in allowed_states,
                            f"{deliverable_id}: Plan-5 manifest gate mapping differs "
                            "from its independently pinned phase/script/state")
                else:
                    require(1 <= row["phase"] <= 7,
                            f"manifest deliverable is not finite Phase 1-7 work: "
                            f"{deliverable_id}")
                    require(entry.script == f"phase{row['phase']}_checks.py",
                            f"{deliverable_id}: gate script has the wrong phase")
                require(entry.expected_markers
                        == EXPECTED_PHASE_MARKERS[entry.script],
                        f"{deliverable_id}: terminal marker differs from its "
                        "independently pinned value")
                manifested_deliverables.add(deliverable_id)

    p5_gate_order = tuple(
        script for script in manifested_script_order
        if script in P5_PHASE_GATE_SCRIPT_ORDER
    )
    require(p5_gate_order == P5_PHASE_GATE_SCRIPT_ORDER,
            "Plan-5 phase-gate manifest is omitted, reordered, or extended")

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
        and not row_id.startswith("P5A-")
    }
    require(required_phase_deliverables == PHASE_GATE_DELIVERABLE_IDS,
            "required Phase 1-7 status domain differs from the approved plan")
    expected_manifested_deliverables = (
        required_phase_deliverables | set(P5A_MANIFEST_GATE_SPECS)
    )
    require(manifested_deliverables == expected_manifested_deliverables,
            f"orphan phase deliverables or manifest IDs: "
            f"{sorted(manifested_deliverables ^ expected_manifested_deliverables)}")


def _plan5_disposition_table(plan_text: str) -> dict[str, str]:
    require("## 13. Complete registry disposition table" in plan_text
            and "## 14. Findings → phase traceability" in plan_text,
            "plan-5 disposition-table boundaries are missing")
    section = plan_text.split(
        "## 13. Complete registry disposition table", 1)[1].split(
        "## 14. Findings → phase traceability", 1)[0]
    rows: dict[str, str] = {}
    pattern = re.compile(
        r"^\| `([^`]+)`(?: \([^|]+\))? \| (.*) \|$", re.MULTILINE)
    for match in pattern.finditer(section):
        row_id, disposition = match.groups()
        if row_id.startswith("other new rows"):
            continue
        require(row_id not in rows, f"duplicate plan-5 disposition row {row_id}")
        rows[row_id] = disposition
    require(len(rows) == 45,
            f"plan-5 section 13 must contain 45 concrete rows, found {len(rows)}")
    return rows


def _validate_deferral_signatures(
    row_id: str,
    reviewer_ids: list[str],
    review_index: dict[str, dict],
    *,
    expected_phase: int,
    expected_deliverable: str,
) -> None:
    require(len(reviewer_ids) == 2,
            f"{row_id}: deferral awaits exactly two reviewer IDs")
    bound: list[dict] = []
    for review_id in reviewer_ids:
        require(review_id in review_index,
                f"{row_id}: deferral cites unknown review {review_id}")
        review = review_index[review_id]
        require(review.get("outcome") == "clear"
                and review.get("phase") == expected_phase
                and review.get("reviewed_deliverables") == [
                    expected_deliverable],
                f"{row_id}: deferral review {review_id} does not clear the "
                "actual phase and deliverable")
        bound.append(review)
    require(len({review["reviewer"] for review in bound}) == 2,
            f"{row_id}: deferral reviews are not independent")
    require({review["role"] for review in bound}
            >= {"mathematics_scope", "engineering"},
            f"{row_id}: deferral needs scope and engineering approval")


def _bounded_regular_document_bytes(path: Path, label: str, byte_cap: int) -> bytes:
    require(type(byte_cap) is int and byte_cap > 0,
            f"{label}: byte cap must be a positive exact integer")
    try:
        before = path.lstat()
    except OSError as exc:
        raise VerificationError(f"{label}: cannot inspect document: {exc}") from exc
    require(stat.S_ISREG(before.st_mode) and not stat.S_ISLNK(before.st_mode),
            f"{label}: document must be a regular non-symlink file")
    require(before.st_size <= byte_cap,
            f"{label}: document exceeds its byte cap")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise VerificationError(f"{label}: safe no-follow open failed: {exc}") from exc
    try:
        opened = os.fstat(descriptor)
        require(stat.S_ISREG(opened.st_mode)
                and (opened.st_dev, opened.st_ino) ==
                    (before.st_dev, before.st_ino)
                and opened.st_size == before.st_size
                and opened.st_size <= byte_cap,
                f"{label}: document changed during safe open")
        pieces: list[bytes] = []
        remaining = byte_cap + 1
        while remaining:
            piece = os.read(descriptor, min(65_536, remaining))
            if not piece:
                break
            pieces.append(piece)
            remaining -= len(piece)
        raw = b"".join(pieces)
    except OSError as exc:
        raise VerificationError(f"{label}: bounded descriptor read failed: {exc}") from exc
    finally:
        os.close(descriptor)
    require(len(raw) == before.st_size and len(raw) <= byte_cap,
            f"{label}: document changed size during bounded read")
    return raw


def _validate_strict_json_tree(value: object, label: str, *, depth: int = 0,
                               nodes: list[int] | None = None) -> None:
    if nodes is None:
        nodes = [0]
    nodes[0] += 1
    require(depth <= MAX_PREREQUISITE_JSON_DEPTH,
            f"{label}: JSON exceeds its nesting-depth cap")
    require(nodes[0] <= MAX_PREREQUISITE_JSON_NODES,
            f"{label}: JSON exceeds its node cap")
    require(type(value) in {dict, list, str, int, bool, type(None)},
            f"{label}: JSON contains a forbidden scalar type")
    if type(value) is int:
        digits = str(abs(value))
        require(len(digits) <= MAX_PREREQUISITE_JSON_INTEGER_DIGITS,
                f"{label}: JSON integer exceeds its digit cap")
    elif type(value) is dict:
        for key, child in value.items():
            require(type(key) is str, f"{label}: JSON key must be exact text")
            _validate_strict_json_tree(
                child, label, depth=depth + 1, nodes=nodes)
    elif type(value) is list:
        for child in value:
            _validate_strict_json_tree(
                child, label, depth=depth + 1, nodes=nodes)


def _strict_json_document(
    relative_path: str,
    label: str,
    document_overrides: dict[str, object] | None,
    *,
    byte_cap: int,
) -> tuple[object, str]:
    path = validate_repository_file(relative_path, label, suffix=".json")
    if document_overrides is not None and relative_path in document_overrides:
        override = document_overrides[relative_path]
        require(type(override) in {dict, list},
                f"{label}: test override must be a JSON object or array")
        _validate_strict_json_tree(override, label)
        raw = json.dumps(
            override, sort_keys=True, separators=(",", ":"),
            ensure_ascii=True, allow_nan=False).encode("ascii")
        require(len(raw) <= byte_cap,
                f"{label}: test override exceeds its byte cap")
    else:
        raw = _bounded_regular_document_bytes(path, label, byte_cap)

    def strict_object(pairs: list[tuple[str, object]]) -> dict:
        result: dict[str, object] = {}
        for key, value in pairs:
            require(key not in result, f"{label}: duplicate JSON key {key!r}")
            result[key] = value
        return result

    def strict_integer(token: str) -> int:
        digits = token[1:] if token.startswith("-") else token
        require(len(digits) <= MAX_PREREQUISITE_JSON_INTEGER_DIGITS,
                f"{label}: JSON integer exceeds its digit cap")
        return int(token)

    def reject_float(token: str) -> object:
        raise VerificationError(f"{label}: floating JSON scalar is forbidden")

    def reject_constant(token: str) -> object:
        raise VerificationError(f"{label}: nonfinite JSON scalar is forbidden")

    try:
        document = json.loads(
            raw.decode("ascii"),
            object_pairs_hook=strict_object,
            parse_int=strict_integer,
            parse_float=reject_float,
            parse_constant=reject_constant,
        )
    except VerificationError:
        raise
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise VerificationError(f"{label}: invalid strict JSON: {exc}") from exc
    _validate_strict_json_tree(document, label)
    return document, sha256(raw).hexdigest()


def _validate_sha256(value: object, label: str) -> str:
    digest = nonempty_text(value, label)
    require(SHA256_PATTERN.fullmatch(digest) is not None,
            f"{label}: expected lowercase SHA256")
    return digest


def _validate_content_file_binding(
    record: object,
    label: str,
    expected_keys: set[str],
    *,
    suffix: str | None = None,
    fixture_only: bool | None = None,
) -> dict:
    require(type(record) is dict and set(record) == expected_keys,
            f"{label}: missing or extra evidence fields")
    relative_path = nonempty_text(record["path"], f"{label}.path")
    if fixture_only is False:
        require(not relative_path.startswith("fixtures/"),
                f"{label}: production evidence cannot use fixture paths")
    path = validate_repository_file(
        relative_path, f"{label}.path", suffix=suffix)
    expected_hash = _validate_sha256(record["sha256"], f"{label}.sha256")
    try:
        actual_hash = sha256(path.read_bytes()).hexdigest()
    except OSError as exc:
        raise VerificationError(f"{label}: cannot hash evidence: {exc}") from exc
    require(actual_hash == expected_hash,
            f"{label}: evidence file SHA256 mismatch")
    return record


def _validate_constructor_obstruction(
    certificate: object,
    *,
    expected_row: str,
    expected_fixture_only: bool,
) -> None:
    label = f"{expected_row}.constructor_obstruction"
    require(type(certificate) is dict
            and set(certificate) == CONSTRUCTOR_OBSTRUCTION_KEYS,
            f"{label}: missing or extra certificate fields")
    require(type(certificate["schema_version"]) is int
            and certificate["schema_version"] == 1
            and certificate["certificate_type"] == "constructor_obstruction"
            and type(certificate["fixture_only"]) is bool
            and certificate["fixture_only"] == expected_fixture_only
            and certificate["row_id"] == expected_row
            and certificate["terminal"] == "THM-NEG",
            f"{label}: certificate identity or terminal mismatch")

    source = _validate_content_file_binding(
        certificate["source_expression"], f"{label}.source_expression",
        SOURCE_EXPRESSION_EVIDENCE_KEYS,
        fixture_only=expected_fixture_only)
    require(source["kind"] == "typed_source_expression"
            and source["row_id"] == expected_row,
            f"{label}: source-expression type or row mismatch")
    nonempty_text(source["expression"], f"{label}.source_expression.expression")

    obstruction = _validate_content_file_binding(
        certificate["obstruction"], f"{label}.obstruction",
        OBSTRUCTION_EVIDENCE_KEYS,
        fixture_only=expected_fixture_only)
    require(obstruction["kind"] == "well_formedness_obstruction"
            and obstruction["row_id"] == expected_row
            and obstruction["terminal"] == "THM-NEG",
            f"{label}: obstruction type, row, or terminal mismatch")
    nonempty_text(obstruction["statement"], f"{label}.obstruction.statement")

    verifier = _validate_content_file_binding(
        certificate["verifier_evidence"], f"{label}.verifier_evidence",
        VERIFIER_EVIDENCE_KEYS, suffix=".py",
        fixture_only=expected_fixture_only)
    require(verifier["kind"] == "exact_verifier_evidence"
            and verifier["row_id"] == expected_row
            and verifier["terminal"] == "THM-NEG",
            f"{label}: verifier type, row, or terminal mismatch")
    validate_acceptance_command(
        verifier["command"], f"{label}.verifier_evidence.command")


def _validate_constructor_coverage_ledger(
    certificate: object,
    prerequisite: dict,
    *,
    expected_fixture_only: bool,
) -> None:
    row_id = prerequisite["id"]
    label = f"{row_id}.constructor_coverage_ledger"
    require(type(certificate) is dict
            and set(certificate) == CONSTRUCTOR_COVERAGE_CERTIFICATE_KEYS,
            f"{label}: missing or extra certificate fields")
    coverage = prerequisite["coverage"]
    declared_cap = nonempty_text(coverage["cap"], f"{row_id}.coverage.cap")
    require(type(certificate["schema_version"]) is int
            and certificate["schema_version"] == 1
            and certificate["certificate_type"] ==
                "constructor_coverage_ledger"
            and type(certificate["fixture_only"]) is bool
            and certificate["fixture_only"] == expected_fixture_only
            and certificate["row_id"] == row_id
            and certificate["terminal"] == "EXP_INCONCLUSIVE"
            and certificate["ledger_schema"] == "P5-COVERAGE-LEDGER-V1"
            and certificate["universe_id"] == coverage["universe_id"]
            and certificate["declared_cap"] == declared_cap
            and certificate["complete"] is True,
            f"{label}: certificate identity, cap, or completeness mismatch")
    branches = certificate["branches"]
    require(type(branches) is list
            and len(branches) == len(coverage["branch_ids"]),
            f"{label}: ledger does not cover every declared branch")
    branch_ids: list[str] = []
    capped_count = 0
    for position, branch in enumerate(branches):
        branch_label = f"{label}.branches[{position}]"
        require(type(branch) is dict
                and set(branch) == CONSTRUCTOR_COVERAGE_BRANCH_KEYS,
                f"{branch_label}: missing or extra ledger fields")
        require(branch["row_id"] == row_id
                and branch["universe_id"] == coverage["universe_id"],
                f"{branch_label}: row or universe mismatch")
        branch_id = nonempty_text(branch["branch_id"],
                                  f"{branch_label}.branch_id")
        branch_ids.append(branch_id)
        disposition = branch["disposition"]
        require(disposition in {
            "exact-positive", "exact-negative", "capped-inconclusive"},
                f"{branch_label}: invalid completed-ledger disposition")
        unexplored = validate_string_list(
            branch["unexplored"], f"{branch_label}.unexplored")
        evidence = branch["evidence"]
        require(type(evidence) is list and bool(evidence),
                f"{branch_label}: ledger evidence must be nonempty")
        for evidence_position, evidence_reference in enumerate(evidence):
            _validate_content_file_binding(
                evidence_reference,
                f"{branch_label}.evidence[{evidence_position}]",
                COVERAGE_EVIDENCE_REFERENCE_KEYS,
                fixture_only=expected_fixture_only)
        if disposition == "capped-inconclusive":
            capped_count += 1
            require(branch["cap"] == declared_cap and bool(unexplored),
                    f"{branch_label}: capped branch lacks cap/frontier")
        else:
            require(branch["cap"] is None and not unexplored,
                    f"{branch_label}: exact branch carries a cap/frontier")
    require(branch_ids == coverage["branch_ids"] and capped_count >= 1,
            f"{label}: branch order/domain is incomplete or no cap was hit")


def validate_prerequisite_terminal_record(
    relative_path: str,
    expected_sha256: str,
    *,
    expected_row: str,
    expected_terminal: str,
    expected_phase: int,
    expected_deliverable: str,
    expected_review_ids: list[str],
    prerequisite: dict,
    allow_fixture: bool = False,
    document_overrides: dict[str, object] | None = None,
) -> None:
    """Load and bind one strict prerequisite terminal record and certificate."""
    require(document_overrides is None or allow_fixture,
            "terminal-record overrides are test-only")
    record, actual_record_hash = _strict_json_document(
        relative_path, f"{expected_row}.terminal_record", document_overrides,
        byte_cap=MAX_PREREQUISITE_TERMINAL_RECORD_BYTES)
    require(actual_record_hash == _validate_sha256(
        expected_sha256, f"{expected_row}.terminal_record_sha256"),
            f"{expected_row}: terminal-record SHA256 mismatch")
    require(type(record) is dict
            and set(record) == PREREQUISITE_TERMINAL_RECORD_KEYS,
            f"{expected_row}: missing or extra terminal-record fields")
    fixture_only = record["fixture_only"]
    require(type(record["schema_version"]) is int
            and record["schema_version"] == 1
            and record["record_type"] == "prerequisite_terminal"
            and type(fixture_only) is bool
            and record["row_id"] == expected_row
            and record["terminal"] == expected_terminal
            and type(record["phase"]) is int
            and record["phase"] == expected_phase
            and record["deliverable_id"] == expected_deliverable,
            f"{expected_row}: terminal-record binding mismatch")
    require(not fixture_only or allow_fixture,
            f"{expected_row}: fixture-only terminal record is not production evidence")
    if fixture_only is False:
        require(not relative_path.startswith("fixtures/"),
                f"{expected_row}: production terminal record uses a fixture path")
    record_review_ids = validate_string_list(
        record["review_ids"], f"{expected_row}.terminal_record.review_ids",
        nonempty=True)
    require(record_review_ids == expected_review_ids,
            f"{expected_row}: terminal-record reviews differ from deferral reviews")

    reference = record["certificate"]
    require(type(reference) is dict
            and set(reference) == TERMINAL_CERTIFICATE_REFERENCE_KEYS,
            f"{expected_row}: malformed terminal certificate reference")
    certificate_kind = nonempty_text(
        reference["kind"], f"{expected_row}.certificate.kind")
    certificate_path = nonempty_text(
        reference["path"], f"{expected_row}.certificate.path")
    if fixture_only is False:
        require(not certificate_path.startswith("fixtures/"),
                f"{expected_row}: production certificate uses a fixture path")
    certificate, actual_certificate_hash = _strict_json_document(
        certificate_path, f"{expected_row}.certificate", document_overrides,
        byte_cap=MAX_PREREQUISITE_CERTIFICATE_BYTES)
    require(actual_certificate_hash == _validate_sha256(
        reference["sha256"], f"{expected_row}.certificate.sha256"),
            f"{expected_row}: certificate file SHA256 mismatch")
    expected_kind = {
        "THM-NEG": "constructor_obstruction",
        "EXP_INCONCLUSIVE": "constructor_coverage_ledger",
    }.get(expected_terminal)
    require(certificate_kind == expected_kind,
            f"{expected_row}: certificate kind differs from terminal")
    if expected_kind == "constructor_obstruction":
        _validate_constructor_obstruction(
            certificate, expected_row=expected_row,
            expected_fixture_only=fixture_only)
    elif expected_kind == "constructor_coverage_ledger":
        _validate_constructor_coverage_ledger(
            certificate, prerequisite,
            expected_fixture_only=fixture_only)
    else:
        raise VerificationError(
            f"{expected_row}: unsupported prerequisite terminal")


def validate_taxonomy_deferrals(
    data: object,
    review_data: object,
    status_data: object,
    *,
    require_signed_maximal: bool = False,
    check_files: bool = True,
    allow_fixture: bool = False,
    document_overrides: dict[str, object] | None = None,
) -> None:
    """Validate activation contracts and both strict taxonomy deferral kinds."""
    require(type(data) is dict and type(data.get("normative_rows")) is list,
            "taxonomy deferral validation needs normative rows")
    require(type(status_data) is dict
            and type(status_data.get("deliverables")) is list,
            "taxonomy deferral validation needs a status ledger")
    require(document_overrides is None or allow_fixture,
            "taxonomy document overrides are test-only")
    review_index = validate_review_registry(review_data)
    rows: dict[str, dict] = {}
    for position, row in enumerate(data["normative_rows"]):
        require(type(row) is dict and type(row.get("id")) is str
                and row["id"] not in rows,
                f"taxonomy deferral row {position} is malformed or duplicated")
        require("activation_contract" in row and "deferral" in row,
                f"{row['id']}: activation/deferral fields are missing")
        rows[row["id"]] = row
    status_rows: dict[str, dict] = {}
    for position, status_row in enumerate(status_data["deliverables"]):
        require(type(status_row) is dict
                and type(status_row.get("id")) is str
                and status_row["id"] not in status_rows,
                f"taxonomy deferral status row {position} is malformed or duplicated")
        status_rows[status_row["id"]] = status_row

    for row_id, row in rows.items():
        role = row.get("role")
        activation = row["activation_contract"]
        if role != "conditional_target":
            require(activation is None,
                    f"{row_id}: only a conditional target may activate")
        else:
            require(type(activation) is dict
                    and set(activation) == ACTIVATION_CONTRACT_KEYS,
                    f"{row_id}: conditional target lacks a strict activation contract")
            prerequisite_id = nonempty_text(
                activation["prerequisite_row"],
                f"{row_id}.activation_contract.prerequisite_row")
            require(prerequisite_id in rows
                    and prerequisite_id in row.get("parent_rows", []),
                    f"{row_id}: activation prerequisite is unresolved or unlinked")
            prerequisite = rows[prerequisite_id]
            prerequisite_terminals = prerequisite.get("allowed_terminal_states")
            activation_terminal = nonempty_text(
                activation["activation_terminal"],
                f"{row_id}.activation_contract.activation_terminal")
            require(type(prerequisite_terminals) is list
                    and activation_terminal in
                        prerequisite_terminals,
                    f"{row_id}: activation terminal is not a prerequisite terminal")
            nonactivation = validate_string_list(
                activation["nonactivation_terminals"],
                f"{row_id}.activation_contract.nonactivation_terminals",
                nonempty=True)
            require(activation_terminal not in nonactivation
                    and set(nonactivation) ==
                        set(prerequisite_terminals) - {
                            activation_terminal},
                    f"{row_id}: nonactivation terminals do not partition the "
                    "prerequisite terminals")
            require(activation["nonactivation_disposition"] ==
                    "SIGNED_PREREQUISITE_DEFERRAL",
                    f"{row_id}: failed activation fabricates an attempt terminal")
            require(type(activation["phase"]) is int
                    and 1 <= activation["phase"] <= 7
                    and activation["phase"] == row.get("phase")
                    and activation["phase"] == prerequisite.get("phase"),
                    f"{row_id}: activation phase differs from target phase")
            deliverable_id = nonempty_text(
                activation["deliverable_id"],
                f"{row_id}.activation_contract.deliverable_id")
            require(deliverable_id in status_rows
                    and deliverable_id in P5A_PHASE_ROWS
                    and status_rows[deliverable_id].get("phase") ==
                        activation["phase"],
                    f"{row_id}: activation deliverable does not resolve")
            require(activation["terminal_record_required"] is True
                    and activation["terminal_record_hash_required"] is True
                    and activation["terminal_record_schema"] ==
                        PREREQUISITE_TERMINAL_RECORD_SCHEMA
                    and activation["certificate_kinds"] == [
                        "constructor_obstruction",
                        "constructor_coverage_ledger"]
                    and activation["fixture_evidence_allowed"] is False
                    and type(activation["required_reviewer_count"]) is int
                    and activation["required_reviewer_count"] == 2
                    and activation["required_reviewer_roles"] == [
                        "mathematics_scope", "engineering"]
                    and activation["independent_reviewers_required"] is True,
                    f"{row_id}: activation evidence/reviewer contract regressed")
            require(row.get("allowed_terminal_states") == [
                "THM", "THM-NEG", "EXP_INCONCLUSIVE"],
                    f"{row_id}: conditional attempt contract gained a fourth terminal")

        deferral = row["deferral"]
        if deferral is None:
            if role == "conditional_target" and type(activation) is dict:
                deliverable_id = activation["deliverable_id"]
                require(status_rows[deliverable_id].get("state") in {
                            "pending", "in_progress"},
                        f"{row_id}: completed activation deliverable lacks its "
                        "signed prerequisite deferral")
            continue
        require(type(deferral) is dict and type(deferral.get("type")) is str,
                f"{row_id}: malformed typed deferral")
        if deferral["type"] == "maximal_scope":
            require(set(deferral) == MAXIMAL_SCOPE_DEFERRAL_KEYS
                    and role == "maximal_parent",
                    f"{row_id}: malformed maximal-scope deferral")
            nonempty_text(deferral["scope"], f"{row_id}.deferral.scope")
            nonempty_text(deferral["rationale"],
                          f"{row_id}.deferral.rationale")
            require(type(deferral["phase"]) is int
                    and deferral["phase"] == 0
                    and deferral["deliverable_id"] == "P5A-REGISTRY",
                    f"{row_id}: maximal-scope deferral is not Phase-0 bound")
            reviewer_ids = validate_string_list(
                deferral["reviewer_ids"], f"{row_id}.deferral.reviewer_ids")
            require(len(reviewer_ids) in {0, 2},
                    f"{row_id}: maximal-scope deferral is partially signed")
            if reviewer_ids or require_signed_maximal:
                _validate_deferral_signatures(
                    row_id, reviewer_ids, review_index,
                    expected_phase=0, expected_deliverable="P5A-REGISTRY")
            continue
        require(deferral["type"] == "prerequisite"
                and set(deferral) == PREREQUISITE_DEFERRAL_KEYS
                and role == "conditional_target"
                and type(activation) is dict,
                f"{row_id}: malformed or misplaced prerequisite deferral")
        require(status_rows[activation["deliverable_id"]].get("state") == "complete",
                f"{row_id}: prerequisite deferral is premature before deliverable completion")
        nonempty_text(deferral["scope"], f"{row_id}.deferral.scope")
        nonempty_text(deferral["rationale"], f"{row_id}.deferral.rationale")
        deferral_text = f"{deferral['scope']} {deferral['rationale']}".lower()
        require(re.search(r"\bcaps?\b|\bcapped\b", deferral_text) is None,
                f"{row_id}: failed prerequisite is mislabeled as a cap")
        require(deferral["prerequisite_row"] ==
                activation["prerequisite_row"],
                f"{row_id}: prerequisite deferral cites the wrong row")
        prerequisite_terminal = nonempty_text(
            deferral["prerequisite_terminal"],
            f"{row_id}.deferral.prerequisite_terminal")
        require(prerequisite_terminal in
                activation["nonactivation_terminals"],
                f"{row_id}: prerequisite deferral cites an activation terminal")
        terminal_record = nonempty_text(
            deferral["terminal_record"], f"{row_id}.deferral.terminal_record")
        terminal_record_sha256 = _validate_sha256(
            deferral["terminal_record_sha256"],
            f"{row_id}.deferral.terminal_record_sha256")
        phase = deferral["phase"]
        deliverable_id = nonempty_text(
            deferral["deliverable_id"], f"{row_id}.deferral.deliverable_id")
        require(type(phase) is int and 1 <= phase <= 7
                and phase == activation["phase"]
                and deliverable_id == activation["deliverable_id"],
                f"{row_id}: prerequisite deferral phase/deliverable mismatch")
        require(deliverable_id in status_rows
                and status_rows[deliverable_id].get("phase") == phase
                and status_rows[deliverable_id].get("state") == "complete",
                f"{row_id}: prerequisite deferral binds an inactive deliverable")
        reviewer_ids = validate_string_list(
            deferral["reviewer_ids"], f"{row_id}.deferral.reviewer_ids",
            nonempty=True)
        validate_prerequisite_terminal_record(
            terminal_record, terminal_record_sha256,
            expected_row=deferral["prerequisite_row"],
            expected_terminal=prerequisite_terminal,
            expected_phase=phase,
            expected_deliverable=deliverable_id,
            expected_review_ids=reviewer_ids,
            prerequisite=rows[deferral["prerequisite_row"]],
            allow_fixture=allow_fixture,
            document_overrides=document_overrides)
        _validate_deferral_signatures(
            row_id, reviewer_ids, review_index, expected_phase=phase,
            expected_deliverable=deliverable_id)


def _research_open_rows(research_text: str) -> list[str]:
    rows = re.findall(r"^\| `([^`]+)` \|", research_text, re.MULTILINE)
    require(rows and len(rows) == len(set(rows)),
            "research registry contains no OPEN rows or duplicate row IDs")
    require(all(ID_PATTERN.fullmatch(row_id) for row_id in rows),
            "research registry contains a malformed OPEN row ID")
    return rows


def validate_registry_taxonomy(
    data: object,
    registry: dict,
    plan_text: str,
    review_data: object,
    research_text: str,
    status_data: object,
    *,
    require_signed_deferrals: bool = False,
) -> set[str]:
    """Validate the complete, typed Plan-5 OPEN-row execution contract."""
    require(type(data) is dict and set(data) == TAXONOMY_ROOT_KEYS,
            "registry taxonomy has missing or extra properties")
    require(type(data["schema_version"]) is int
            and data["schema_version"] == 2
            and data["plan"] == "plan-5.md",
            "unsupported registry taxonomy version or plan")
    formulation_binding = data["registration_formulations"]
    require(type(formulation_binding) is dict
            and formulation_binding == {
                "path": "evidence/p5-phase-7-formulations.json",
                "sha256": EXPECTED_PHASE7_FORMULATIONS_SHA256,
                "record_type": "P5-PHASE-7-EXACT-FORMULATIONS-V2",
                "row_count": 16,
            }, "taxonomy formulation binding is not exact")
    formulation_path = validate_repository_file(
        formulation_binding["path"], "Phase-7 exact formulations",
        suffix=".json")
    require(sha256(formulation_path.read_bytes()).hexdigest() ==
            EXPECTED_PHASE7_FORMULATIONS_SHA256,
            "taxonomy formulation artifact hash changed")
    require(type(research_text) is str
            and sha256(research_text.encode("utf-8")).hexdigest() ==
                EXPECTED_RESEARCH_REGISTRY_SHA256,
            "normative research registry differs from the reviewed SHA256 pin")

    ledger = data["coverage_ledger_schema"]
    require(type(ledger) is dict and set(ledger) == TAXONOMY_LEDGER_KEYS,
            "coverage-ledger schema has missing or extra properties")
    require(ledger["id"] == "P5-COVERAGE-LEDGER-V1"
            and ledger["required_fields"] == TAXONOMY_LEDGER_FIELDS
            and ledger["allowed_dispositions"] == TAXONOMY_LEDGER_DISPOSITIONS,
            "coverage-ledger schema differs from the pinned contract")
    nonempty_text(ledger["completion_rule"], "coverage completion rule")
    require("Exactly one record per declared branch" in ledger["completion_rule"]
            and "no undeclared branch" in ledger["completion_rule"]
            and "unexplored frontier" in ledger["completion_rule"],
            "coverage completion rule no longer enforces exact branch closure")

    expected_plan = _plan5_disposition_table(plan_text)
    section_ids = validate_string_list(
        data["section13_parent_ids"], "section-13 parent IDs", nonempty=True)
    require(section_ids == list(expected_plan),
            "section-13 taxonomy order/domain differs from plan-5")
    research_ids = _research_open_rows(research_text)
    registered_research = validate_string_list(
        data["research_open_ids"], "research OPEN IDs", nonempty=True)
    require(registered_research == research_ids,
            "taxonomy does not exactly inventory the research OPEN-row domain")
    additional_ids = validate_string_list(
        data["additional_row_ids"], "additional research row IDs")
    require(additional_ids == sorted(set(research_ids) - set(section_ids)),
            "additional research-row inventory differs from the global domain")
    require(len(section_ids) == 45 and len(research_ids) == 64
            and len(additional_ids) == 19,
            "pinned Plan-5/research inventory cardinalities changed")

    rows = data["normative_rows"]
    require(type(rows) is list and len(rows) == 114,
            "normative taxonomy must contain exactly 114 typed rows")
    digest = _canonical_json_sha256(rows)
    require(data["normative_rows_sha256"] == digest
            and digest == EXPECTED_TAXONOMY_ROWS_SHA256,
            "normative taxonomy differs from the independently pinned inventory")
    review_index = validate_review_registry(review_data)
    row_index: dict[str, dict] = {}
    for row in rows:
        require(type(row) is dict and set(row) == TAXONOMY_ROW_KEYS,
                "taxonomy row has missing or extra properties")
        row_id = nonempty_text(row["id"], "taxonomy.id")
        require(ID_PATTERN.fullmatch(row_id) and row_id not in row_index,
                f"invalid or duplicate taxonomy row {row_id}")
        role = row["role"]
        require(type(role) is str and role in TAXONOMY_ROLES,
                f"{row_id}: invalid taxonomy role")
        phase = row["phase"]
        if role == "maximal_parent":
            require(phase is None,
                    f"{row_id}: maximal parent cannot pretend to be phase-assigned")
            require(row["status"] == "OPEN",
                    f"{row_id}: maximal research endpoint was promoted")
        else:
            require(type(phase) is int and 1 <= phase <= 7,
                    f"{row_id}: child/attempt phase must be in [1, 7]")
            if role == "registration":
                require(row["status"] == "REGISTERED",
                        f"{row_id}: formulation row is not REGISTERED")
            elif role == "conditional_target" and row["deferral"] is not None:
                require(row["status"] == "DEFERRED",
                        f"{row_id}: nonactivated conditional target lost its deferral state")
            else:
                require(row["status"] in row["allowed_terminal_states"],
                        f"{row_id}: finite row lacks a legal terminal")
        require(type(row["research_row"]) is bool
                and row["research_row"] == (row_id in set(research_ids)),
                f"{row_id}: research-row flag differs from the markdown domain")
        if row_id in expected_plan:
            require(row["plan_disposition"] == expected_plan[row_id],
                    f"{row_id}: plan disposition differs from section 13")
        else:
            require(row["plan_disposition"] is None,
                    f"{row_id}: non-section-13 row has a fabricated disposition")

        parents = validate_string_list(
            row["parent_rows"], f"{row_id}.parent_rows")
        restricted = validate_string_list(
            row["restricted_instance_of"],
            f"{row_id}.restricted_instance_of")
        require(all(ID_PATTERN.fullmatch(item) and item != row_id
                    for item in parents + restricted),
                f"{row_id}: malformed or self-referential relationship")
        require(set(restricted) <= set(parents),
                f"{row_id}: restricted-instance links must also be parent links")
        require(not restricted or role in {
            "restricted_instance", "attempt", "conditional_target"},
                f"{row_id}: related/prerequisite result is falsely reclassified")
        require(role != "restricted_instance" or bool(restricted),
                f"{row_id}: restricted child lacks a restriction parent")
        require(role not in {"prerequisite", "related_result", "registration"}
                or not restricted,
                f"{row_id}: non-restricted role carries a restriction link")

        context = row["analysis_context"]
        require(type(context) is dict and set(context) == CONTEXT_KEYS,
                f"{row_id}: incomplete nine-field analysis context")
        for key, value in context.items():
            if key == "characteristic" and type(value) is int:
                continue
            nonempty_text(value, f"{row_id}.analysis_context.{key}")
        nonempty_text(row["scope"], f"{row_id}.scope")
        require(row["allowed_terminal_states"] == TAXONOMY_TERMINALS[role],
                f"{row_id}: terminal-state contract differs from its typed role")

        evidence = row["evidence_contract"]
        require(type(evidence) is dict
                and set(evidence) == TAXONOMY_EVIDENCE_KEYS,
                f"{row_id}: evidence contract has missing or extra properties")
        for key in ("positive", "negative", "inconclusive"):
            nonempty_text(evidence[key], f"{row_id}.evidence_contract.{key}")
        for key in ("normal_mode_required", "optimized_mode_required",
                    "mutation_fixture_required"):
            require(type(evidence[key]) is bool,
                    f"{row_id}.evidence_contract.{key} must be boolean")
        if role != "registration":
            require(all(evidence[key] is True for key in (
                "normal_mode_required", "optimized_mode_required",
                "mutation_fixture_required")),
                    f"{row_id}: executable row lacks both-mode/mutation evidence")

        coverage = row["coverage"]
        require(type(coverage) is dict
                and set(coverage) == TAXONOMY_COVERAGE_KEYS,
                f"{row_id}: coverage declaration has missing or extra properties")
        require(coverage["ledger_schema"] == ledger["id"],
                f"{row_id}: coverage cites the wrong ledger schema")
        universe_id = nonempty_text(
            coverage["universe_id"], f"{row_id}.coverage.universe_id")
        require(ID_PATTERN.fullmatch(universe_id),
                f"{row_id}: malformed coverage universe ID")
        nonempty_text(coverage["universe"], f"{row_id}.coverage.universe")
        require(type(coverage["closed_branch_universe"]) is bool
                and coverage["closed_branch_universe"] ==
                (role != "maximal_parent"),
                f"{row_id}: branch-universe closure differs from its role")
        branches = validate_string_list(
            coverage["branch_ids"], f"{row_id}.coverage.branch_ids",
            nonempty=True)
        require(all(ID_PATTERN.fullmatch(branch) for branch in branches),
                f"{row_id}: malformed coverage branch ID")
        cap = coverage["cap"]
        require(cap is None or
                (type(cap) is str and cap.strip() == cap and bool(cap)),
                f"{row_id}: malformed stopping cap")
        require(type(coverage["ledger_required_for_inconclusive"]) is bool
                and coverage["ledger_required_for_inconclusive"] ==
                ("EXP_INCONCLUSIVE" in row["allowed_terminal_states"]),
                f"{row_id}: inconclusive ledger rule differs from terminals")

        require(row["activation_contract"] is None
                or type(row["activation_contract"]) is dict,
                f"{row_id}: malformed activation contract")
        require(row["deferral"] is None or type(row["deferral"]) is dict,
                f"{row_id}: malformed typed deferral")
        validate_string_list(row["thread_ids"], f"{row_id}.thread_ids")
        row_index[row_id] = row

    require(set(section_ids) <= set(row_index)
            and set(research_ids) <= set(row_index)
            and PLAN5_F13_ROWS <= set(row_index),
            "normative taxonomy omits required parent/research rows")
    for row_id, row in row_index.items():
        for relation in row["parent_rows"] + row["restricted_instance_of"]:
            require(relation in row_index,
                    f"{row_id}: dangling taxonomy relationship {relation}")

    visiting: set[str] = set()
    visited: set[str] = set()
    def visit(row_id: str) -> None:
        require(row_id not in visiting,
                f"taxonomy relationship cycle reaches {row_id}")
        if row_id in visited:
            return
        visiting.add(row_id)
        for parent in row_index[row_id]["parent_rows"]:
            visit(parent)
        visiting.remove(row_id)
        visited.add(row_id)
    for row_id in row_index:
        visit(row_id)

    validate_taxonomy_deferrals(
        data, review_data, status_data,
        require_signed_maximal=require_signed_deferrals)

    for row_id in research_ids:
        row = row_index[row_id]
        if row["role"] == "maximal_parent":
            genuine_children = [
                child for child in rows
                if row_id in child["parent_rows"]
                and child["role"] in {
                    "restricted_instance", "attempt", "conditional_target",
                    "registration",
                }
            ]
            require(genuine_children or row["deferral"] is not None,
                    f"{row_id}: research parent has neither a genuine assignment nor deferral")
        else:
            require(type(row["phase"]) is int,
                    f"{row_id}: assigned research row lacks a phase")

    bindings = data["claim_bindings"]
    require(type(bindings) is list, "claim bindings must be a list")
    binding_index: dict[str, list[str]] = {}
    for binding in bindings:
        require(type(binding) is dict and set(binding) == TAXONOMY_BINDING_KEYS,
                "malformed claim-to-taxonomy binding")
        claim_id = nonempty_text(binding["claim_id"], "binding.claim_id")
        row_ids = validate_string_list(
            binding["row_ids"], f"{claim_id}.row_ids", nonempty=True)
        require(claim_id not in binding_index
                and all(row_id in row_index for row_id in row_ids),
                f"{claim_id}: duplicate or dangling taxonomy binding")
        binding_index[claim_id] = row_ids
    open_claims = {
        claim["id"] for claim in registry["claims"]
        if claim["status"] == "open"
    }
    require(set(binding_index) == open_claims,
            f"global OPEN-claim coverage differs: "
            f"{sorted(set(binding_index) ^ open_claims)}")
    for claim in registry["claims"]:
        if claim["deferral"] is None:
            continue
        reviewer_ids = claim["deferral"]["reviewer_ids"]
        if reviewer_ids or require_signed_deferrals:
            _validate_deferral_signatures(
                claim["id"], reviewer_ids, review_index,
                expected_phase=0, expected_deliverable="P5A-REGISTRY")

    retirements = data["retirement_waivers"]
    require(type(retirements) is list,
            "retirement waiver registry must be a list")
    retirement_ids: set[str] = set()
    for waiver in retirements:
        require(type(waiver) is dict and set(waiver) == RETIREMENT_KEYS,
                "malformed taxonomy retirement waiver")
        waiver_id = nonempty_text(waiver["id"], "retirement.id")
        require(ID_PATTERN.fullmatch(waiver_id)
                and waiver_id not in retirement_ids
                and waiver["type"] == "retirement",
                f"invalid or duplicate retirement waiver {waiver_id}")
        retirement_ids.add(waiver_id)

    # Scope-sensitive classifications called out by the Phase-0 math audit.
    census = row_index["RR-P0-CENSUS-MODULI/U2-GF2-FULL-STABILIZER-ORBITS"]
    rank23 = row_index["RR-P6-RANK23-LANDSCAPE/N3-PINNED-FOUR"]
    require(census["role"] == rank23["role"] == "restricted_instance"
            and census["restricted_instance_of"] == ["RR-P0-CENSUS-MODULI"]
            and rank23["restricted_instance_of"] == ["RR-P6-RANK23-LANDSCAPE"]
            and row_index["RR-P0-CENSUS-MODULI"]["deferral"] is not None
            and row_index["RR-P6-RANK23-LANDSCAPE"]["deferral"] is not None,
            "finite census/rank-23 children or maximal deferrals are misclassified")
    census_context = census["analysis_context"]
    require(census_context["base_ring"] == "GF(2)"
            and census_context["characteristic"] == 2
            and "cap-free" in census_context["rank_kind"]
            and "essential-nonzero" in census_context["term_locus"]
            and "ranks 1 through 7" in census_context["term_locus"]
            and "cap-two" not in census_context["support_locus"].lower()
            and "dictionary" not in census_context["support_locus"].lower(),
            "full-stabilizer census child has a cap-two or nonessential context")
    for related_id in (
        "RR-P0-DEFORMATION-TO-MODULI/GF2-TANGENT-RECOMPUTE",
        "RR-P5-TRANSITION-2-GROUP/U2-GF2",
        "P5-INTRINSIC-RANK-EXACT-VALUE/GF2",
    ):
        require(row_index[related_id]["role"] in {"prerequisite", "related_result"}
                and not row_index[related_id]["restricted_instance_of"],
                f"{related_id}: related/prerequisite result was promoted to a restriction")
    tk_formulation = row_index["RR-FOUNDATION-TK/AUT-EPSILON-FINITE-ATTEMPT"]
    require(tk_formulation["role"] == "registration"
            and tk_formulation["status"] == "REGISTERED"
            and not tk_formulation["restricted_instance_of"],
            "finite Aut(epsilon) problem was promoted to an executed result")
    require(row_index["RR-P5-TANGENT-STABILIZER-DECOMPOSITION"]
            ["restricted_instance_of"] == [],
            "finite tangent/stabilizer attempt was promoted to moduli")

    signed = row_index[
        "RR-P0-SIGNED-GRAM-DESCENT/Q-RECORDED-SANDWICH-ORBIT"]
    substitution_q = row_index[
        "P5-UNIVERSAL-SUBSTITUTION-ELIMINATION/U2-Q-THETA-SIGN-CUBE"]
    substitution_f2 = row_index[
        "P5-UNIVERSAL-SUBSTITUTION-ELIMINATION/U2-GF2-RLE6-ESSENTIAL"]
    finite_nf = row_index["RR-P3-GENERAL-FINITE-NORMAL-FORM/GF2K-N2"]
    u3 = row_index["RR-P6-STRUCTURED-U3-ISD-LIFT"]
    require(signed["coverage"]["branch_ids"] == [
        "SANDWICH-GENERATOR", "SANDWICH-INVERSE",
        "CORRELATED-SIGN-GAUGE-CLASSES"],
            "signed-Gram attempt lost the exact recorded orbit/sign universe")
    require(substitution_q["coverage"]["branch_ids"] == [
        "PIVOT-1", "PIVOT-2", "PIVOT-3", "PIVOT-4", "PIVOT-5",
        "PIVOT-6", "PIVOT-7"]
            and "3^7" in substitution_q["coverage"]["cap"]
            and substitution_q["analysis_context"]["base_ring"] == "Q"
            and substitution_q["analysis_context"]["characteristic"] == 0
            and "3^7" in substitution_q["analysis_context"]["coefficient_locus"]
            and "{-1,0,1}^7" in substitution_q["analysis_context"]["coefficient_locus"]
            and "pinned generalized-theta" in
                substitution_q["analysis_context"]["support_locus"]
            and substitution_f2["coverage"]["branch_ids"] == [
                "R1", "R2", "R3", "R4", "R5", "R6"],
            "substitution attempts lost their exact branch universe")
    require(finite_nf["coverage"]["branch_ids"] == ["K2-GF4", "K3-GF8"]
            and "250,000" in finite_nf["coverage"]["cap"]
            and "3,600 CPU seconds" in finite_nf["coverage"]["cap"],
            "GF(2^k) normal-form attempt lost its two branches or caps")
    require(u3["coverage"]["branch_ids"] == [
        "111-WLE23", "112-WLE23", "121-WLE23", "122-WLE23",
        "211-WLE23", "212-WLE23", "221-WLE23", "222-WLE23"]
            and "91,125" in u3["scope"] and "rank 729" in u3["scope"]
            and "kernel dimension 90,396" in u3["scope"]
            and "target-syndrome" in u3["scope"]
            and "weights at most 23" in u3["scope"]
            and "weight at most 22" in u3["scope"]
            and "weight 23 only reproduces rank 23" in u3["scope"]
            and "2^28" in u3["coverage"]["cap"]
            and "4 GiB" in u3["coverage"]["cap"]
            and "signed rational lift gate" in u3["scope"]
            and u3["analysis_context"]["characteristic"] ==
                "source 2; target 0"
            and "GF(2) source search" in u3["analysis_context"]["base_ring"]
            and "lift over Q" in u3["analysis_context"]["base_ring"]
            and "cap-two" in u3["analysis_context"]["support_locus"]
            and "91,125" in u3["analysis_context"]["support_locus"],
            "structured U3 attempt lost its exact universe, caps, or lift gate")

    constructor = row_index["RR-P5-DIAGRAM-CONSTRUCTION/V1"]
    correspondence_parent = row_index["RR-P5-MOVE-CORRESPONDENCE"]
    correspondence = row_index["RR-P5-MOVE-CORRESPONDENCE/V1"]
    normalized_plan = " ".join(plan_text.split())
    normalized_research = " ".join(research_text.split())
    expected_activation = {
        "prerequisite_row": "RR-P5-DIAGRAM-CONSTRUCTION/V1",
        "activation_terminal": "THM",
        "nonactivation_terminals": ["THM-NEG", "EXP_INCONCLUSIVE"],
        "nonactivation_disposition": "SIGNED_PREREQUISITE_DEFERRAL",
        "phase": 5,
        "deliverable_id": "P5A-DIAGRAM-MATROID",
        "terminal_record_required": True,
        "terminal_record_hash_required": True,
        "terminal_record_schema": "P5-PREREQUISITE-TERMINAL-RECORD-V1",
        "certificate_kinds": [
            "constructor_obstruction", "constructor_coverage_ledger"],
        "fixture_evidence_allowed": False,
        "required_reviewer_count": 2,
        "required_reviewer_roles": ["mathematics_scope", "engineering"],
        "independent_reviewers_required": True,
    }
    correspondence_deferral = correspondence["deferral"]
    phase5_state = next(
        row["state"] for row in status_data["deliverables"]
        if row["id"] == "P5A-DIAGRAM-MATROID")
    correspondence_deferral_is_legal = (
        (phase5_state in {"pending", "in_progress"}
         and correspondence_deferral is None)
        or (phase5_state == "complete"
            and type(correspondence_deferral) is dict
            and correspondence_deferral.get("type") == "prerequisite"
            and correspondence_deferral.get("prerequisite_row") ==
                "RR-P5-DIAGRAM-CONSTRUCTION/V1"
            and correspondence_deferral.get("prerequisite_terminal") ==
                "EXP_INCONCLUSIVE"
            and correspondence_deferral.get("phase") == 5
            and correspondence_deferral.get("deliverable_id") ==
                "P5A-DIAGRAM-MATROID"
        )
    )
    require(constructor["evidence_contract"]["negative"] !=
            correspondence["evidence_contract"]["negative"]
            and "correspondence" in constructor["evidence_contract"]["negative"]
            and "constructor" in correspondence["evidence_contract"]["negative"]
            and correspondence_parent["role"] == "maximal_parent"
            and correspondence["role"] == "conditional_target"
            and correspondence["allowed_terminal_states"] == [
                "THM", "THM-NEG", "EXP_INCONCLUSIVE"]
            and correspondence["parent_rows"] == [
                "RR-P5-MOVE-CORRESPONDENCE",
                "RR-P5-DIAGRAM-CONSTRUCTION/V1"]
            and correspondence["restricted_instance_of"] == [
                "RR-P5-MOVE-CORRESPONDENCE"]
            and correspondence["activation_contract"] == expected_activation
            and correspondence_deferral_is_legal
            and constructor["coverage"]["cap"] ==
                PLAN5_CONSTRUCTOR_CAP_CONTRACT
            and constructor["analysis_context"]["base_ring"] == "Q"
            and constructor["analysis_context"]["characteristic"] == 0
            and correspondence["analysis_context"]["base_ring"] == "Q"
            and correspondence["analysis_context"]["characteristic"] == 0
            and "not an attempt until" in correspondence["scope"]
            and "instantiates no attempt and gives no terminal" in
                correspondence["scope"]
            and "formal prerequisite deferral" in correspondence["scope"]
            and "failed prerequisite, not a cap or attempt terminal" in
                correspondence["evidence_contract"]["inconclusive"]
            and "Terminal states (independent per attempt row, per contract rule 4)"
                in plan_text
            and "conditional registered target, not an attempt" in plan_text
            and "sole activation event" in plan_text
            and "A move-correspondence" in plan_text
            and "counterexample is inadmissible evidence for constructor THM-NEG"
                in plan_text
            and "the valid constructor remains THM" in normalized_plan
            and "no correspondence attempt was instantiated or executed" in
                normalized_plan
            and "receives no attempt terminal at all" in plan_text
            and "failed prerequisite is not called a cap" in plan_text
            and "formal signed prerequisite deferral" in plan_text
            and "two independent clear Phase-5 reviews" in plan_text
            and "SIGNED_PREREQUISITE_DEFERRAL" in plan_text
            and "terminal-record/evidence path" in normalized_plan
            and "P5-PREREQUISITE-TERMINAL-RECORD-V1" in plan_text
            and "constructor_obstruction" in plan_text
            and "constructor_coverage_ledger" in plan_text
            and "Fixture-only records are permanently inadmissible" in
                normalized_plan
            and "`prerequisite`" in plan_text
            and "`maximal_scope`" in plan_text
            and "Constructor THM-NEG or EXP inconclusive instantiates no "
                "correspondence attempt" in normalized_research
            and "conditional target remains OPEN and requires the typed signed "
                "prerequisite deferral" in normalized_research
            and "`terminal_record` is evidence-bearing, not a loose path "
                "citation" in normalized_research
            and "path and SHA256" in normalized_research
            and "Fixture-only terminal records and certificates are never "
                "production evidence" in normalized_research
            and "full normative file is SHA256-pinned" in normalized_research
            and "unreviewed insertions and rewordings fail closed" in
                normalized_research
            and "EXP-inconclusive attempt terminal" not in research_text
            and "closes both `/V1` rows" not in plan_text,
            "constructor/correspondence activation or terminal contract regressed")
    greene = row_index["RR-P5-GREENE-SLICES"]
    orbit_compression = row_index[
        "RR-P7-COMPLETE-DUAL-SHELLS/ORBIT-COMPRESSION"]
    signed_coset = row_index["RR-P5-SIGNED-COSET-MACWILLIAMS"]
    require(greene["coverage"]["branch_ids"] == [
        "ROW-CODE-S-PERP", "SYZYGY-CODE-S"]
            and greene["coverage"]["cap"] == PLAN5_GREENE_CAP_CONTRACT
            and orbit_compression["coverage"]["cap"] ==
                PLAN5_ORBIT_CAP_CONTRACT
            and "affine goal coset is excluded" in greene["scope"]
            and signed_coset["role"] == "registration"
            and "outside Greene" in signed_coset["scope"],
            "Greene slices and affine signed-MacWilliams work are conflated")
    epsilon_context_requirements = {
        "RR-P5-GREENE-SLICES": (
            "<2,2,2>", "fixed epsilon map",
            "exactly (S^perp,M(epsilon)) and (S,M*(epsilon))"),
        "RR-P5-FULL-WEIGHT-ENUMERATOR": (
            "<2,2,2>", "fixed epsilon map",
            "every word of S^perp and every word of S"),
        "RR-P5-FULL-WEIGHT-ENUMERATOR/TYPED-FORMULATION": (
            "64x1000 binary epsilon matrix from <2,2,2>",
            "fixed epsilon map", "all 2^64 row-code words"),
        "RR-P5-SIGNED-COSET-MACWILLIAMS": (
            "64x1000 binary epsilon matrix", "fixed nonzero goal syndrome",
            "all 2^936 affine-coset words"),
        "RR-P7-COMPLETE-DUAL-SHELLS": (
            "<2,2,2>", "fixed epsilon map", "all 2^64 input characters"),
        "RR-P7-COMPLETE-DUAL-SHELLS/ORBIT-COMPRESSION": (
            "<2,2,2>", "fixed epsilon map",
            "every one of the 2^64 characters"),
        "RR-P5-TAIT": (
            "<2,2,2>", "fixed epsilon map",
            "all six excluded-minor branches"),
    }
    for epsilon_id, (matrix_format, coefficient_marker, term_marker) in \
            epsilon_context_requirements.items():
        epsilon_context = row_index[epsilon_id]["analysis_context"]
        flattened = " ".join(str(value).lower()
                             for value in epsilon_context.values())
        require(epsilon_context["base_ring"] == "GF(2)"
                and epsilon_context["characteristic"] == 2
                and epsilon_context["matrix_format"] == matrix_format
                and coefficient_marker in
                    epsilon_context["coefficient_locus"]
                and term_marker in epsilon_context["term_locus"]
                and "arbitrary" not in flattened
                and "unrestricted" not in flattened,
                f"{epsilon_id}: binary epsilon context regressed to a generic locus")
    tower_contexts = {
        "RR-P7-SYNDROME-TOWER-CENSUS": (
            "<2^k,2^k,2^k> for declared k >= 1",
            "affine target-syndrome", "G^k semidirect S_k"),
        "RR-P7-SYNDROME-TOWER-CENSUS/K1-SOLVED-WEIGHTS": (
            "<2,2,2>", "level-1 syndrome-valid coset", "goal-isotropy"),
        "RR-P7-SYNDROME-TOWER-CENSUS/K2-WLE3": (
            "<4,4,4> = <2,2,2>^tensor2", "w <= 3", "G^2 semidirect S_2"),
        "RR-P7-TOWER-ASYMPTOTICS": (
            "<2^k,2^k,2^k> for k >= 1", "syndrome-valid",
            "G^k semidirect S_k"),
    }
    for tower_id, (matrix_marker, locus_marker, action_marker) in \
            tower_contexts.items():
        tower_context = row_index[tower_id]["analysis_context"]
        flattened = " ".join(str(value).lower()
                             for value in tower_context.values())
        require(tower_context["base_ring"] == "GF(2)"
                and tower_context["characteristic"] == 2
                and tower_context["matrix_format"] == matrix_marker
                and locus_marker in flattened
                and action_marker in tower_context["equivalence_group"]
                and "arbitrary" not in flattened
                and "unrestricted" not in flattened,
                f"{tower_id}: syndrome-tower context is generic or mistyped")
    k2_context = row_index[
        "RR-P7-SYNDROME-TOWER-CENSUS/K2-WLE3"]["analysis_context"]
    require("exact per-term and per-slice coverage" in k2_context["term_locus"],
            "K2 syndrome-tower child lost exact per-term coverage")

    signature_context = row_index[
        "RR-P5-FRAMED-VIRTUAL-SIGNATURE-ESCAPE"]["analysis_context"]
    require(signature_context["characteristic"] == 0
            and signature_context["base_ring"] == "R"
            and "framed/virtual <2,2,2>" in
                signature_context["matrix_format"]
            and "<n,n,n> with integer n>=3" in
                signature_context["matrix_format"]
            and signature_context["matrix_format"] != "<2,2,2>",
            "framed/virtual signature escape lost its two characteristic-zero branches")
    growth_context = row_index[
        "RR-P5-SIGNED-GRAM-DETERMINANT-GROWTH"]["analysis_context"]
    require(growth_context["characteristic"] == 0
            and growth_context["base_ring"] ==
                "Q with determinant signs evaluated in R"
            and growth_context["matrix_format"] ==
                "<2^k,2^k,2^k> for integer k>=1"
            and growth_context["rank_kind"] ==
                "normalized signed support-Gram determinant and Smith growth"
            and growth_context["equivalence_group"] == "none",
            "signed determinant-growth proxy lost its characteristic-zero tower context")
    require(u3["analysis_context"]["equivalence_group"] == "none"
            and "coverage partition, not an equivalence group" in u3["scope"]
            and "coverage branches, not quotient classes" in
                u3["analysis_context"]["relation_kind"],
            "structured U3 support profiles were misrepresented as an equivalence group")
    return set(row_index) | retirement_ids


def validate_historical_threads(
    data: object,
    registry: dict,
    taxonomy: dict,
    disposition_ids: set[str] | None = None,
    *,
    source_overrides: dict[str, str] | None = None,
    expected_inventory_sha256: str | None = None,
) -> None:
    """Validate semantic history, exact anchors, exclusions, and backlinks."""
    require(type(data) is dict and set(data) == HISTORICAL_ROOT_KEYS,
            "historical-thread registry has missing or extra properties")
    require(type(data["schema_version"]) is int
            and data["schema_version"] == 2,
            "unsupported historical-thread version")
    require(tuple(data["lint_source_files"]) == HISTORICAL_SOURCE_FILES
            and tuple(data["marker_patterns"]) == HISTORICAL_PATTERNS,
            "historical marker policy differs from the pinned global lint")
    inventory = {
        "threads": data["threads"],
        "policy_exclusions": data["policy_exclusions"],
    }
    digest = _canonical_json_sha256(inventory)
    expected_digest = (EXPECTED_HISTORICAL_INVENTORY_SHA256
                       if expected_inventory_sha256 is None
                       else expected_inventory_sha256)
    require(type(expected_digest) is str
            and SHA256_PATTERN.fullmatch(expected_digest),
            "expected historical inventory digest is malformed")
    require(data["inventory_sha256"] == digest
            and digest == expected_digest,
            "historical semantic inventory differs from the pinned digest")

    source_overrides = source_overrides or {}
    source_lines: dict[str, list[str]] = {}
    closure_sources = (
        HISTORICAL_SOURCE_FILES + ("audit-1.md",) + PHASE_CLOSURE_SOURCE_FILES
    )
    for source in closure_sources:
        if source in source_overrides:
            content = source_overrides[source]
            require(type(content) is str, f"{source}: override must be text")
        else:
            validate_repository_file(source, f"historical source {source}")
            content = (ROOT / source).read_text(encoding="utf-8")
        source_lines[source] = content.splitlines()
    compiled = tuple(re.compile(pattern, re.IGNORECASE)
                     for pattern in HISTORICAL_PATTERNS)
    expected_markers = {
        (source, f"L{number}")
        for source in HISTORICAL_SOURCE_FILES
        for number, line in enumerate(source_lines[source], 1)
        if any(pattern.search(line) for pattern in compiled)
    }

    taxonomy_rows = {
        row["id"]: row for row in taxonomy["normative_rows"]
    }
    retirement_ids = {
        waiver["id"] for waiver in taxonomy["retirement_waivers"]
    }
    if disposition_ids is not None:
        require(set(taxonomy_rows) <= disposition_ids,
                "historical dispositions omit taxonomy rows")
    claims = {claim["id"]: claim for claim in registry["claims"]}
    threads = data["threads"]
    require(type(threads) is list and threads,
            "historical threads must be a nonempty list")
    seen_ids: set[str] = set()
    research_markers: set[tuple[str, str]] = set()
    closure_dispositions: set[str] = set()
    inverse_links: dict[str, list[str]] = {
        row_id: [] for row_id in taxonomy_rows
    }
    semantic_by_anchor: dict[tuple[str, str], set[str]] = {}
    for position, thread in enumerate(threads):
        require(type(thread) is dict and set(thread) == HISTORICAL_THREAD_KEYS,
                "historical thread has missing or extra properties")
        thread_id = nonempty_text(thread["thread_id"], "thread_id")
        require(ID_PATTERN.fullmatch(thread_id) and thread_id not in seen_ids,
                f"invalid or duplicate historical thread {thread_id}")
        kind = thread["kind"]
        require(kind in {"research", "closure_provenance"},
                f"{thread_id}: invalid historical-thread kind")
        source = thread["source_file"]
        require(source in source_lines, f"{thread_id}: unapproved source file")
        anchor = thread["line_anchor"]
        require(type(anchor) is str and re.fullmatch(r"L[1-9][0-9]*", anchor),
                f"{thread_id}: malformed line anchor")
        line_number = int(anchor[1:])
        require(line_number <= len(source_lines[source]),
                f"{thread_id}: line anchor is out of range")
        exact_anchor = source_lines[source][line_number - 1].strip()
        require(nonempty_text(thread["anchor_text"],
                              f"{thread_id}.anchor_text") == exact_anchor,
                f"{thread_id}: anchor text differs from the cited source line")
        nonempty_text(thread["summary"], f"{thread_id}.summary")
        disposition = nonempty_text(
            thread["disposition"], f"{thread_id}.disposition")
        marker = (source, anchor)
        if kind == "research":
            require(disposition in taxonomy_rows or disposition in retirement_ids,
                    f"{thread_id}: research history has dangling disposition")
            require(marker in expected_markers,
                    f"{thread_id}: research history uses a non-marker anchor")
            research_markers.add(marker)
            if disposition in inverse_links:
                inverse_links[disposition].append(thread_id)
            semantic_by_anchor.setdefault(marker, set()).add(disposition)
        else:
            require(source in closure_sources,
                    f"{thread_id}: unapproved closure-provenance source")
            require(disposition in claims
                    and claims[disposition]["status"] != "open",
                    f"{thread_id}: closure provenance does not bind a closed claim")
            closure_dispositions.add(disposition)
        seen_ids.add(thread_id)
        if position == 0:
            require(disposition == "RR-P5-EXACT-WORD-DISTANCE-DSTAR"
                    and source == "plan-2.md" and anchor == "L135",
                    "the exact d* word-distance repair must be the first entry")

    exclusions = data["policy_exclusions"]
    require(type(exclusions) is list, "policy exclusions must be a list")
    excluded_markers: set[tuple[str, str]] = set()
    for exclusion in exclusions:
        require(type(exclusion) is dict
                and set(exclusion) == HISTORICAL_EXCLUSION_KEYS,
                "historical policy exclusion has missing or extra properties")
        source = exclusion["source_file"]
        anchor = exclusion["line_anchor"]
        require(source in HISTORICAL_SOURCE_FILES
                and type(anchor) is str
                and re.fullmatch(r"L[1-9][0-9]*", anchor),
                "historical policy exclusion has an invalid source/anchor")
        line_number = int(anchor[1:])
        require(line_number <= len(source_lines[source]),
                "historical policy exclusion anchor is out of range")
        exact_anchor = source_lines[source][line_number - 1].strip()
        require(nonempty_text(exclusion["anchor_text"],
                              "policy exclusion anchor") == exact_anchor,
                "historical policy exclusion anchor text differs")
        nonempty_text(exclusion["reason"], "policy exclusion reason")
        marker = (source, anchor)
        require(marker in expected_markers and marker not in excluded_markers,
                "policy exclusion is duplicate or does not exclude a marker")
        excluded_markers.add(marker)
    require(not (research_markers & excluded_markers)
            and research_markers | excluded_markers == expected_markers,
            f"historical research/exclusion partition differs: "
            f"{sorted((research_markers | excluded_markers) ^ expected_markers)}")

    closed_claims = {
        claim_id for claim_id, claim in claims.items()
        if claim["status"] != "open"
    }
    require(closed_claims <= closure_dispositions,
            f"registry closures lack semantic provenance: "
            f"{sorted(closed_claims - closure_dispositions)}")
    for row_id, row in taxonomy_rows.items():
        require(row["thread_ids"] == sorted(inverse_links[row_id]),
                f"{row_id}: taxonomy/history backlink mismatch")

    expected_semantics = {
        ("plan-1.md", "L144"): {"RR-P5-SPARSE-BASIS-BEAM-PERFORMANCE"},
        ("plan-2.md", "L153"): {"RR-P5-SIGNED-GRAM-DETERMINANT-GROWTH"},
        ("plan-2.md", "L358"): {"RR-P5-SIGNED-GRAM-DETERMINANT-GROWTH"},
        ("plan-3.md", "L264"): {"RR-P7-COMPLETE-DUAL-SHELLS"},
        ("plan-2.md", "L239"): {"RR-FOUNDATION-TK"},
        ("plan-2.md", "L250"): {"RR-P5-DVC-KL-STRATA"},
        ("plan-2.md", "L357"): {"RR-P5-QUANTUM-FUNCTIONALS"},
        ("plan-1.md", "L440"): {"RR-P6-STRUCTURED-U3-ISD-LIFT"},
        ("plan-1.md", "L169"): {"RR-P4-USEFUL-DEGENERATIONS"},
        ("theory.md", "L558"): {
            "RR-P5-FRAMED-VIRTUAL-SIGNATURE-ESCAPE"},
        ("plan-4.md", "L245"): {
            "RR-FOUNDATION-INVARIANT-COMPLETENESS",
            "P5-PROJECTIVE-REALIZATION-RIGIDITY",
            "RR-FOUNDATION-VALUATED-MATROIDS", "RR-FOUNDATION-TK"},
        ("theory.md", "L572"): {
            "RR-P7-SYNDROME-TOWER-CENSUS", "RR-P7-TOWER-ASYMPTOTICS"},
        ("theory.md", "L703"): {
            "RR-P7-SYNDROME-TOWER-CENSUS", "RR-P7-TOWER-ASYMPTOTICS"},
    }
    for marker, dispositions in expected_semantics.items():
        require(semantic_by_anchor.get(marker) == dispositions,
                f"historical semantic mapping changed at {marker}")


def validate_retirement_records(
    registry: dict,
    status: dict,
    taxonomy: dict,
    review_data: object,
    *,
    check_files: bool = True,
) -> None:
    """Resolve every retirement to its target, phase, deliverable, paths, and reviews."""
    review_index = validate_review_registry(review_data)
    claims = {claim["id"]: claim for claim in registry["claims"]}
    status_rows = {row["id"]: row for row in status["deliverables"]}
    taxonomy_rows = {
        row["id"]: row for row in taxonomy["normative_rows"]
    }
    records: list[tuple[str, dict, str | None, str | None]] = []
    for claim_id, claim in claims.items():
        if claim["waiver"] is not None:
            records.append((
                f"claim {claim_id}", claim["waiver"], claim_id, None))
    for row_id, row in status_rows.items():
        if type(row["waiver"]) is dict:
            records.append((
                f"status {row_id}", row["waiver"], None, row_id))
    for waiver in taxonomy["retirement_waivers"]:
        normalized = {key: value for key, value in waiver.items() if key != "id"}
        records.append((
            f"taxonomy retirement {waiver['id']}", normalized, None, None))

    targets: set[str] = set()
    for label, waiver, expected_target, expected_deliverable in records:
        require(type(waiver) is dict and set(waiver) == CLAIM_RETIREMENT_KEYS
                and waiver["type"] == "retirement",
                f"{label}: malformed retirement record")
        target = nonempty_text(waiver["target_row"], f"{label}.target_row")
        require(ID_PATTERN.fullmatch(target)
                and target not in targets
                and target in set(claims) | set(status_rows) | set(taxonomy_rows),
                f"{label}: duplicate or unresolved retirement target")
        require(expected_target is None or target == expected_target,
                f"{label}: retirement target differs from its source claim")
        targets.add(target)
        phase = waiver["phase"]
        require(type(phase) is int and 0 <= phase <= 8,
                f"{label}: invalid actual retirement phase")
        deliverable_id = waiver["deliverable_id"]
        require(type(deliverable_id) is str
                and deliverable_id in status_rows
                and deliverable_id in P5A_PHASE_ROWS
                and status_rows[deliverable_id]["phase"] == phase
                and status_rows[deliverable_id]["state"]
                in {"in_progress", "complete"},
                f"{label}: retirement phase/deliverable does not resolve")
        require(expected_deliverable is None
                or deliverable_id == expected_deliverable,
                f"{label}: waiver is attached to the wrong status deliverable")
        if target in taxonomy_rows and taxonomy_rows[target]["phase"] is not None:
            require(taxonomy_rows[target]["phase"] == phase,
                    f"{label}: retirement phase differs from assigned target phase")
        nonempty_text(waiver["rationale"], f"{label}.rationale")
        changed = validate_string_list(
            waiver["changed_artifacts"], f"{label}.changed_artifacts",
            nonempty=True)
        if check_files:
            for index, artifact in enumerate(changed):
                validate_repository_file(
                    artifact, f"{label}.changed_artifacts[{index}]")
        reviewer_ids = validate_string_list(
            waiver["reviewer_ids"], f"{label}.reviewer_ids", nonempty=True)
        require(len(reviewer_ids) == 2,
                f"{label}: retirement requires exactly two reviews")
        bound: list[dict] = []
        for review_id in reviewer_ids:
            require(review_id in review_index,
                    f"{label}: retirement cites unknown review {review_id}")
            review = review_index[review_id]
            require(review.get("outcome") == "clear"
                    and review.get("phase") == phase
                    and deliverable_id in review.get("reviewed_deliverables", []),
                    f"{label}: review {review_id} does not clear the actual deliverable/phase")
            bound.append(review)
        require(len({review["reviewer"] for review in bound}) == 2
                and {review["role"] for review in bound}
                >= {"mathematics_scope", "engineering"},
                f"{label}: retirement reviews are not independent math/engineering approvals")
        require(target not in claims or claims[target]["deferral"] is None,
                f"{label}: claim retirement conflicts with a deferral")
        require(target not in taxonomy_rows
                or taxonomy_rows[target]["deferral"] is None,
                f"{label}: taxonomy retirement conflicts with a deferral")


def validate_cited_review_ids(review_data: object, *documents: str) -> None:
    review_index = validate_review_registry(review_data)
    cited: set[str] = set()
    pattern = re.compile(
        r"\b(?:P5-R\d+|P5A-P\d+-(?:MATH|ENG|CERT|ADV)"
        r"(?:-[A-Z0-9]+)*|P\d+-(?:MATH|ENG|CERT|ADV)(?:-[A-Z0-9]+)*|"
        r"PLAN-(?:ARCH|COVERAGE|FEASIBILITY)(?:-[A-Z0-9]+)*)\b")
    for document in documents:
        cited.update(pattern.findall(document))
    require({"P5-R1", "P5-R2", "P5-R3"} <= cited,
            "plan-5 review citation set is incomplete")
    require(cited <= set(review_index),
            f"cited review IDs do not resolve: {sorted(cited - set(review_index))}")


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
            and not row_id.startswith("P5A-")
            and row["state"] != "complete"
        )
        require(not incomplete_prior,
                f"Phase 8 started before prior required work closed: "
                f"{incomplete_prior}")
        validate_finding_domains(
            finding_domain_data, review_data, maximum_phase=7,
            exclude_deliverable_prefix="P5A-")

    if p8["state"] == "complete":
        incomplete_required = sorted(
            row_id for row_id, row in rows.items()
            if row["required"] is True
            and not row_id.startswith("P5A-")
            and row["state"] != "complete"
        )
        require(not incomplete_required,
                f"final closeout retains incomplete required work: "
                f"{incomplete_required}")
        validate_finding_domains(
            finding_domain_data, review_data, maximum_phase=8,
            exclude_deliverable_prefix="P5A-")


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
    require(schema.get("properties", {}).get("schema_version", {}).get("const") == 2,
            "schema file does not declare version 2")
    data = json.loads((ROOT / "claims_registry.json").read_text())
    status = json.loads((ROOT / "implementation_status.json").read_text())
    taxonomy_data = read_json_file(
        "registry_taxonomy.json", "registry taxonomy")
    historical_data = read_json_file(
        "historical_threads.json", "historical-thread registry")
    review_data = read_json_file("reviews/reviews.json", "review registry")
    finding_domain_data = read_json_file(
        FINDING_DOMAIN_PATH, "finding-domain registry")
    research_text = (ROOT / "research-registry.md").read_text(encoding="utf-8")
    plan_documents = tuple(
        (ROOT / f"plan-{number}.md").read_text(encoding="utf-8")
        for number in range(1, 6)
    )
    plan5_text = plan_documents[-1]
    validate_registry(data)
    validate_status(status, review_data=review_data)
    p5_registry = next(
        row for row in status["deliverables"] if row["id"] == "P5A-REGISTRY")
    disposition_ids = validate_registry_taxonomy(
        taxonomy_data, data, plan5_text, review_data, research_text,
        status,
        require_signed_deferrals=p5_registry["state"] == "complete",
    )
    validate_historical_threads(
        historical_data, data, taxonomy_data, disposition_ids)
    malformed_history = json.loads(json.dumps(historical_data))
    malformed_history["threads"][-1]["source_file"] = \
        "../transition_presentation.md"
    malformed_history["inventory_sha256"] = _canonical_json_sha256({
        "threads": malformed_history["threads"],
        "policy_exclusions": malformed_history["policy_exclusions"],
    })
    require_rejected(
        lambda: validate_historical_threads(
            malformed_history, data, taxonomy_data, disposition_ids,
            expected_inventory_sha256=malformed_history["inventory_sha256"]),
        label="unapproved Phase-closure provenance source path",
    )
    malformed_history = json.loads(json.dumps(historical_data))
    malformed_history["threads"][-1]["line_anchor"] = "L117"
    malformed_history["inventory_sha256"] = _canonical_json_sha256({
        "threads": malformed_history["threads"],
        "policy_exclusions": malformed_history["policy_exclusions"],
    })
    require_rejected(
        lambda: validate_historical_threads(
            malformed_history, data, taxonomy_data, disposition_ids,
            expected_inventory_sha256=malformed_history["inventory_sha256"]),
        label="stale Phase-closure provenance anchor",
    )
    malformed_history = json.loads(json.dumps(historical_data))
    malformed_history["inventory_sha256"] = "0" * 64
    require_rejected(
        lambda: validate_historical_threads(
            malformed_history, data, taxonomy_data, disposition_ids),
        label="stale historical provenance digest",
    )
    validate_retirement_records(
        data, status, taxonomy_data, review_data)
    validate_cited_review_ids(
        review_data, *plan_documents, research_text,
        json.dumps(data, sort_keys=True),
    )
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
    mutated = json.loads(json.dumps(data))
    mutated["claims"][0]["parent_row"] = mutated["claims"][1]["id"]
    mutated["claims"][1]["parent_row"] = mutated["claims"][0]["id"]
    registry_mutations.append(("exact two-claim relationship cycle", mutated))
    mutated = json.loads(json.dumps(data))
    mutated["claims"][0]["parent_row"] = mutated["claims"][1]["id"]
    mutated["claims"][0]["restricted_instance_of"] = \
        mutated["claims"][2]["id"]
    registry_mutations.append((
        "scalar parent/restricted relationship targets diverge", mutated))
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
    for omitted_script in (
        "p5_phase0_checks.py", "p5_phase1_checks.py", "p5_phase2_checks.py",
    ):
        require_rejected(
            lambda omitted_script=omitted_script: validate_manifest_traceability(
                data, status, entries=tuple(
                    entry for entry in ALL_ENTRIES
                    if entry.script != omitted_script
                )),
            label=f"manifest with omitted {omitted_script}",
        )
    p5_phase0_entry = next(
        entry for entry in ALL_ENTRIES if entry.script == "p5_phase0_checks.py")
    p5_phase1_entry = next(
        entry for entry in ALL_ENTRIES if entry.script == "p5_phase1_checks.py")
    require_rejected(
        lambda: validate_manifest_traceability(data, status, entries=tuple(
            p5_phase1_entry if entry is p5_phase0_entry else
            p5_phase0_entry if entry is p5_phase1_entry else entry
            for entry in ALL_ENTRIES
        )),
        label="manifest with reordered Plan-5 phase gates",
    )
    require_rejected(
        lambda: validate_manifest_traceability(data, status, entries=tuple(
            replace(entry, expected_markers=entry.expected_markers[:-1])
            if entry.script == "p5_phase2_checks.py" else entry
            for entry in ALL_ENTRIES
        )),
        label="Plan-5 phase gate with an omitted pinned marker",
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
