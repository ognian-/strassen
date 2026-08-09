#!/usr/bin/env python3
"""Optimization-safe acceptance gates for Plan-5 Phase 4."""

from __future__ import annotations

import ast
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import subprocess
from tempfile import TemporaryDirectory

import syndrome_census as census_module
from syndrome_census import (
    FAMILY, K2_GROUP_ORDER, PAIR_FRONTIER, PAIR_PREFLIGHT_CAP,
    TRIPLE_FRONTIER, TRIPLE_FRONTIER_CAP, SyndromeCensusError,
    canonical_json_bytes, fixed_cycle_syndrome_counts, identity_coefficients,
    permutation_cycles, phase4_payloads,
)
from validate_claims import (
    validate_finding_domains, validate_historical_threads, validate_registry,
    validate_registry_taxonomy, validate_review_registry, validate_status,
)
from p5_phase7_checks import (
    EXPECTED_NORMATIVE_ROWS_SHA256 as PHASE7_TAXONOMY_ROWS_SHA256,
    validate_live_unsigned_phase7_successor,
)
from verification import require, require_rejected


ROOT = Path(__file__).resolve().parent
REPORT_PATH = ROOT / "evidence" / "p5-phase-4-syndrome-census.json"
COVERAGE_PATH = ROOT / "census_coverage.json"
REPORT_SHA256 = "675f5227825278759aa3d405f0ab0992a567c869a13cb4e1c654ddf2fb12a001"
COVERAGE_SHA256 = "e63052aece41ab6953e7655ec851d928361c2a54b7ddc3602be6a8d0841338ab"
MAX_REPORT_BYTES = 524_288
MAX_COVERAGE_BYTES = 131_072
MAX_JSON_INTEGER_DIGITS = 12
MAX_JSON_DEPTH = 40
MAX_JSON_NODES = 100_000
PHASE4_CANDIDATE_ARTIFACTS = (
    "syndrome_census.py", "syndrome_census.md", "census_coverage.json",
    "p5_phase4_checks.py", "p5_phase3_checks.py",
    "evidence/p5-phase-4-syndrome-census.json", "tower_meinardus.py",
    "claims_registry.json", "registry_taxonomy.json", "research-registry.md",
    "historical_threads.json", "implementation_status.json",
    "validate_claims.py", "verify_all.py",
    "reviews/p5-phase-4-math-1.md", "reviews/p5-phase-4-eng-1.md",
    "reviews/reviews.json", "reviews/finding-domains.json",
)
PHASE4_ACCEPTANCE = (
    "python p5_phase4_checks.py", "python -O p5_phase4_checks.py",
)


class Phase4VerificationError(ValueError):
    """A Phase-4 frozen report or lifecycle record is malformed."""


class _HostileEquality:
    def __eq__(self, other: object) -> bool:
        raise RuntimeError("hostile equality escaped an exact-type gate")

    def __hash__(self) -> int:
        raise RuntimeError("hostile hashing escaped an exact-type gate")


def _p4_require(condition: bool, message: str) -> None:
    if not condition:
        raise Phase4VerificationError(message)


def _bounded_regular_bytes(path: Path, cap: int) -> bytes:
    try:
        before = path.lstat()
    except OSError as exc:
        raise Phase4VerificationError(f"missing report: {path.name}") from exc
    _p4_require(stat.S_ISREG(before.st_mode) and not stat.S_ISLNK(before.st_mode),
                "Phase-4 reports must be regular non-symlink files")
    _p4_require(before.st_size <= cap, "Phase-4 report exceeds its byte cap")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise Phase4VerificationError("safe report open failed") from exc
    try:
        opened = os.fstat(descriptor)
        _p4_require(stat.S_ISREG(opened.st_mode)
                    and (opened.st_dev, opened.st_ino) ==
                        (before.st_dev, before.st_ino)
                    and opened.st_size <= cap,
                    "report changed during safe open")
        chunks: list[bytes] = []
        remaining = cap + 1
        while remaining:
            chunk = os.read(descriptor, min(65_536, remaining))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
        payload = b"".join(chunks)
    except OSError as exc:
        raise Phase4VerificationError("bounded report read failed") from exc
    finally:
        os.close(descriptor)
    _p4_require(len(payload) <= cap, "report grew beyond its byte cap")
    return payload


def _strict_json(payload: bytes) -> object:
    def pairs(values: list[tuple[str, object]]) -> dict[str, object]:
        output: dict[str, object] = {}
        for key, value in values:
            if type(key) is not str or key in output:
                raise Phase4VerificationError("duplicate or non-string JSON key")
            output[key] = value
        return output

    def integer(token: str) -> int:
        digits = token[1:] if token.startswith("-") else token
        if len(digits) > MAX_JSON_INTEGER_DIGITS:
            raise Phase4VerificationError("JSON integer exceeds its digit cap")
        return int(token)

    try:
        return json.loads(
            payload.decode("ascii"), object_pairs_hook=pairs, parse_int=integer,
            parse_float=lambda _: (_ for _ in ()).throw(
                Phase4VerificationError("floats are forbidden in Phase-4 JSON")),
            parse_constant=lambda _: (_ for _ in ()).throw(
                Phase4VerificationError("nonfinite JSON values are forbidden")),
        )
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise Phase4VerificationError("report is not strict ASCII JSON") from exc


def _exact_match(actual: object, expected: object, path: str = "report", *,
                 depth: int = 0, nodes: list[int] | None = None) -> None:
    if nodes is None:
        nodes = [0]
    nodes[0] += 1
    _p4_require(depth <= MAX_JSON_DEPTH, "report exceeds its depth cap")
    _p4_require(nodes[0] <= MAX_JSON_NODES, "report exceeds its node cap")
    _p4_require(type(actual) is type(expected),
                f"{path} has the wrong exact type")
    if type(expected) is dict:
        _p4_require(tuple(actual) == tuple(expected),  # type: ignore[arg-type]
                    f"{path} has missing, extra, or reordered keys")
        for key in expected:  # type: ignore[union-attr]
            _exact_match(actual[key], expected[key], f"{path}.{key}",  # type: ignore[index]
                         depth=depth + 1, nodes=nodes)
    elif type(expected) is list:
        _p4_require(len(actual) == len(expected), f"{path} has the wrong length")  # type: ignore[arg-type]
        for index, (left, right) in enumerate(zip(actual, expected)):  # type: ignore[arg-type]
            _exact_match(left, right, f"{path}[{index}]",
                         depth=depth + 1, nodes=nodes)
    else:
        _p4_require(actual == expected, f"{path} has the wrong scalar")


def _load_frozen(path: Path, cap: int, digest: str,
                 expected: dict[str, object]) -> dict[str, object]:
    payload = _bounded_regular_bytes(path, cap)
    _p4_require(sha256(payload).hexdigest() == digest,
                f"{path.name} has a stale SHA-256")
    _p4_require(payload == canonical_json_bytes(expected),
                f"{path.name} is not the byte-for-byte canonical recomputation")
    loaded = _strict_json(payload)
    _exact_match(loaded, expected, path.name)
    return loaded  # type: ignore[return-value]


def _load_repository_json(name: str) -> object:
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def check_core_and_reports() -> tuple[dict[str, object], dict[str, object]]:
    expected_report, expected_coverage = phase4_payloads()
    report = _load_frozen(REPORT_PATH, MAX_REPORT_BYTES, REPORT_SHA256,
                          expected_report)
    coverage = _load_frozen(COVERAGE_PATH, MAX_COVERAGE_BYTES, COVERAGE_SHA256,
                            expected_coverage)
    _p4_require(tuple(report)[0] == "family" and report["family"] == FAMILY,
                "frozen theorem report does not declare its family first")
    _p4_require(tuple(coverage)[0] == "family" and coverage["family"] == FAMILY,
                "coverage ledger does not declare its family first")
    base = report["base"]
    _p4_require(base["identity"]["coefficients"] == [0, 0, 0, 0, 0],
                "canonical identity coefficients are not exact W0--W4 zeros")
    pair = base["identity"]["pair_arithmetic"]
    _p4_require(pair["frontier"] == PAIR_FRONTIER == 499_500
                and pair["preflight_cap"] == PAIR_PREFLIGHT_CAP == 500_000
                and pair["audited_pairs"] == PAIR_FRONTIER,
                "pair frontier or independent audit is incomplete")
    attempt = base["resource_attempt"]
    _p4_require(attempt["terminal"] == "EXP_INCONCLUSIVE"
                and attempt["disposition"] == "capped-inconclusive"
                and attempt["required_triple_frontier"] ==
                    TRIPLE_FRONTIER == 166_167_000
                and attempt["committed_triple_frontier_cap"] ==
                    TRIPLE_FRONTIER_CAP == 5_000_000
                and attempt["admitted"] is False,
                "W5/W6 cap contract was promoted or truncated")
    _p4_require(base["weight7"] == {
        "disposition": "open", "coefficient_known": False,
        "known_leaders_used_in_accounting": False,
        "known_leaders_typing": "upper witnesses only; not the coefficient",
    }, "W7 or known-leader boundary changed")
    _p4_require(len(base["fixed_terms"]) == 16
                and sum(record["identity"] for record in base["fixed_terms"]) == 1,
                "base fixed-term coverage is incomplete")
    _p4_require(len(report["toy_regressions"]) == 3
                and all(fixture["group_order"] > 1
                        for fixture in report["toy_regressions"]),
                "three nontrivial exhaustive toy actions are required")
    k2 = report["tower"]["k2"]
    _p4_require(k2["term_count"] == K2_GROUP_ORDER == 512
                and len(k2["terms"]) == K2_GROUP_ORDER
                and len({record["term_id"] for record in k2["terms"]}) == 512,
                "K2 wreath coverage is incomplete")
    flattening = k2["flattening_certificate"]
    _p4_require(flattening == {
        "shape": [16, 256], "target_rank": 16,
        "verified_product_columns": 1_000_000,
        "minimum_product_column_rank": 1,
        "maximum_product_column_rank": 1,
        "rank_upper_bound_for_three_columns": 3,
    }, "K2 flattening certificate was weakened")
    _p4_require(all(record["goal_preserved"] is True and
                    record["fixed_counts_w0_w3"] == [0, 0, 0, 0]
                    for record in k2["terms"]),
                "a K2 term lost goal preservation or exact zero fixed counts")
    print("phase4 exact base/Burnside/toy/K2 recomputation [ok]")
    return report, coverage


def check_coverage(report: dict[str, object], coverage: dict[str, object]) -> None:
    expected_ids = tuple(
        [value for weight in range(5) for value in
         (f"BASE-W{weight}", f"K1-W{weight}")]
        + ["BASE-W5", "BASE-W6", "BASE-W7", "K1-WGE5"]
        + [f"K2-W{weight}" for weight in range(4)]
        + ["K2-WGE4", "KGE3-ALL-WEIGHTS"]
    )
    _p4_require(tuple(coverage["declared_slice_ids"]) == expected_ids,
                "coverage ledger omitted, duplicated, or reordered a branch")
    slices = coverage["slices"]
    _p4_require(tuple(record["coverage_id"] for record in slices) == expected_ids,
                "slice records differ from the declared coverage domain")
    statuses = {record["coverage_id"]: record["status"] for record in slices}
    _p4_require(all(statuses[f"BASE-W{weight}"] == "exact" and
                    statuses[f"K1-W{weight}"] == "exact"
                    for weight in range(5)), "a solved base/K1 slice is not exact")
    _p4_require(statuses["BASE-W5"] == statuses["BASE-W6"] ==
                "capped-inconclusive" and statuses["BASE-W7"] == "open"
                and statuses["K2-WGE4"] == statuses["KGE3-ALL-WEIGHTS"] == "open",
                "capped/open coverage boundaries changed")
    domains = coverage["term_domains"]
    _p4_require(len(domains["BASE-G16"]["term_ids"]) == 16
                and len(set(domains["BASE-G16"]["term_ids"])) == 16,
                "base coverage term domain is incomplete")
    _p4_require(len(domains["K2-WREATH-512"]["term_ids"]) == 512
                and len(set(domains["K2-WREATH-512"]["term_ids"])) == 512,
                "K2 coverage term domain is incomplete")
    for record in slices:
        domain_id = record["term_domain_id"]
        _p4_require(domain_id in domains, "slice references an undeclared term domain")
        _p4_require(record["commands"] == [
            "python p5_phase4_checks.py", "python -O p5_phase4_checks.py",
        ], "coverage slice does not bind both acceptance modes")
        if record["status"] == "exact":
            _p4_require(record["identity_status"] == "exact"
                        and record["nonidentity_status"] == "exact"
                        and record["cap"] is None
                        and record["unexplored_frontier"] == [],
                        "exact slice carries an omitted term or frontier")
    _p4_require(report["coverage_sha256"] ==
                census_module.canonical_json_sha256(coverage),
                "theorem report is not bound to the coverage ledger")
    print("phase4 complete exact/capped/open coverage ledger [ok]")


def check_mutations(report: dict[str, object], coverage: dict[str, object]) -> None:
    # Exact-type admission precedes equality/hash on nested hostile values.
    hostile = deepcopy(report)
    hostile["base"]["identity"]["coefficients"][0] = _HostileEquality()
    require_rejected(lambda: _exact_match(hostile, report),
                     error=Phase4VerificationError,
                     label="hostile nested scalar")
    require_rejected(lambda: identity_coefficients([1, 2], 3),
                     error=SyndromeCensusError,
                     label="extensible mask list")
    require_rejected(lambda: identity_coefficients((1, 2), True),
                     error=SyndromeCensusError,
                     label="Boolean target syndrome")
    require_rejected(lambda: permutation_cycles((0, 0), 2),
                     error=SyndromeCensusError,
                     label="nonbijective cycle permutation")
    require_rejected(lambda: fixed_cycle_syndrome_counts(
        (1, 2, 4), 7, (0, 0, 2)), error=SyndromeCensusError,
                     label="corrupted fixed-term permutation")

    for label, mutate in (
        ("syndrome", lambda value: value["base"].__setitem__("goal_hex", "0x0")),
        ("cycle", lambda value: value["base"]["fixed_terms"][1]
         .__setitem__("cycle_structure", [[1, 1000]])),
        ("term", lambda value: value["tower"]["k2"]["terms"][0]
         .__setitem__("term_id", "K2-CORRUPT")),
        ("flattening", lambda value: value["tower"]["k2"]
         ["flattening_certificate"].__setitem__("target_rank", 15)),
    ):
        corrupted = deepcopy(report)
        mutate(corrupted)
        require_rejected(lambda corrupted=corrupted: _exact_match(corrupted, report),
                         error=Phase4VerificationError,
                         label=f"corrupted {label} certificate")
    corrupted_coverage = deepcopy(coverage)
    corrupted_coverage["slices"].pop()
    require_rejected(lambda: _exact_match(corrupted_coverage, coverage),
                     error=Phase4VerificationError,
                     label="omitted coverage slice")
    boolean_report = deepcopy(report)
    boolean_report["schema_version"] = True
    require_rejected(lambda: _exact_match(boolean_report, report),
                     error=Phase4VerificationError,
                     label="Boolean-for-integer frozen report mutation")

    deep_expected: object = 0
    for _ in range(MAX_JSON_DEPTH + 1):
        deep_expected = [deep_expected]
    deep_actual = deepcopy(deep_expected)
    require_rejected(lambda: _exact_match(deep_actual, deep_expected),
                     error=Phase4VerificationError,
                     label="exact-match depth cap plus one")

    wide_expected = [0] * MAX_JSON_NODES
    wide_actual = list(wide_expected)
    require_rejected(lambda: _exact_match(wide_actual, wide_expected),
                     error=Phase4VerificationError,
                     label="exact-match node cap plus one")
    for payload, label in (
        (b'{"family":"syndrome-valid coset","family":"duplicate"}',
         "duplicate JSON key"),
        (b'{"family":"syndrome-valid coset","value":1.5}', "JSON float"),
        (b'{"family":"syndrome-valid coset","value":1234567890123}',
         "oversized JSON integer"),
    ):
        require_rejected(lambda payload=payload: _strict_json(payload),
                         error=Phase4VerificationError, label=label)
    with TemporaryDirectory(prefix="p5-phase4-report-") as directory:
        root = Path(directory)
        target = root / "target.json"
        target.write_text("{}\n", encoding="ascii")
        linked = root / "linked.json"
        linked.symlink_to(target)
        require_rejected(lambda: _bounded_regular_bytes(linked, 1024),
                         error=Phase4VerificationError,
                         label="symlinked frozen report")
        oversized_report = root / "oversized-report.json"
        with oversized_report.open("wb") as stream:
            stream.truncate(MAX_REPORT_BYTES + 1)
        require_rejected(
            lambda: _bounded_regular_bytes(oversized_report, MAX_REPORT_BYTES),
            error=Phase4VerificationError,
            label="regular theorem report over its byte cap",
        )
        oversized_coverage = root / "oversized-coverage.json"
        with oversized_coverage.open("wb") as stream:
            stream.truncate(MAX_COVERAGE_BYTES + 1)
        require_rejected(
            lambda: _bounded_regular_bytes(
                oversized_coverage, MAX_COVERAGE_BYTES),
            error=Phase4VerificationError,
            label="regular coverage report over its byte cap",
        )
    print("phase4 hostile/corrupt report mutations [ok]")


def check_family_and_docs() -> None:
    document = (ROOT / "syndrome_census.md").read_text(encoding="utf-8")
    _p4_require(document.splitlines()[0].startswith(FAMILY),
                "the theorem report does not declare syndrome-valid coset first")
    command = subprocess.run(
        [os.sys.executable, str(ROOT / "syndrome_census.py")], cwd=ROOT,
        text=True, encoding="utf-8", stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, timeout=30, check=False,
    )
    _p4_require(command.returncode == 0 and command.stdout.splitlines()[0] == FAMILY,
                "census stdout does not declare syndrome-valid coset first")
    source = (ROOT / "syndrome_census.py").read_text(encoding="utf-8")
    tree = ast.parse(source, filename="syndrome_census.py")
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)
    _p4_require(not any(any(marker in module.lower() for marker in
                            ("matroid", "macwilliams", "code"))
                        for module in imported),
                "syndrome census imports a matroid/code enumerator family")
    for candidate in ROOT.glob("*.py"):
        candidate_tree = ast.parse(candidate.read_text(encoding="utf-8"),
                                   filename=candidate.name)
        imports_census = any(
            (isinstance(node, ast.Import)
             and any(alias.name == "syndrome_census" for alias in node.names))
            or (isinstance(node, ast.ImportFrom)
                and node.module == "syndrome_census")
            for node in ast.walk(candidate_tree)
        )
        _p4_require(not imports_census or candidate.name == "p5_phase4_checks.py",
                    f"{candidate.name}: syndrome counts escaped their verifier family")
    tower_source = (ROOT / "tower_meinardus.py").read_text(encoding="utf-8")
    _p4_require("Exact arbitrary-subset finite product-action" in tower_source
                and 'print("arbitrary-subset")' in tower_source
                and "exact K1 W0-W4 and K2 W0-W3" in tower_source,
                "tower arbitrary-subset disclaimer omits the Phase-4 slices")
    normalized_document = " ".join(document.split())
    required_boundaries = (
        "W5 and W6 terminate `EXP_INCONCLUSIVE` / `capped-inconclusive`",
        "W7 remains **OPEN**", "upper witnesses only",
        "normative taxonomy row remains OPEN",
    )
    _p4_require(all(marker in normalized_document for marker in required_boundaries),
                "theorem document lost an exact non-promotion boundary")
    _p4_require("neither an ordinary subset enumerator" in normalized_document
                and "no number in this report is exported to a matroid or code module"
                in normalized_document,
                "affine-coset family typing was weakened")
    print("phase4 syndrome-family and tower-disclaimer typing [ok]")


def _validate_signed_phase4_artifacts(artifacts: object) -> None:
    """Validate the append-only artifact domain of a signed Phase 4."""
    _p4_require(type(artifacts) is list
                and all(type(artifact) is str for artifact in artifacts)
                and len(artifacts) == len(set(artifacts)),
                "signed Phase-4 artifacts have the wrong exact schema")
    artifact_set = set(artifacts)
    candidate_set = set(PHASE4_CANDIDATE_ARTIFACTS)
    _p4_require(candidate_set <= artifact_set,
                "signed Phase 4 lost a reviewed candidate artifact")
    required_full_artifacts = {
        "evidence/p5-phase-4.json", "reviews/reviews.json",
        "reviews/finding-domains.json",
    }
    _p4_require(required_full_artifacts <= artifact_set,
                "signed Phase 4 lacks aggregate or review-ledger artifacts")
    extras = artifact_set - candidate_set
    _p4_require(all(
        artifact == "evidence/p5-phase-4.json" or re.fullmatch(
            r"reviews/p5-phase-4-(?:math|eng)-[1-9][0-9]*\.md", artifact)
        for artifact in extras
    ), "signed Phase 4 has an unauthorized appended artifact")


def _validate_phase4_and_later_progress(status: object, reviews: object) -> None:
    """Accept the unsigned candidate or signed Phase 4, then monotone P5--P7."""
    validate_status(status, review_data=reviews)
    rows = {row["id"]: row for row in status["deliverables"]}
    p4 = rows["P5A-SYNDROME-CENSUS"]
    _p4_require(tuple(p4["acceptance"]) == PHASE4_ACCEPTANCE,
                "Phase-4 acceptance commands changed")
    if p4["state"] == "in_progress":
        _p4_require(tuple(p4["artifacts"]) == PHASE4_CANDIDATE_ARTIFACTS
                    and p4["evidence"] == [] and p4["review_ids"] == []
                    and p4["waiver"] is None,
                    "unsigned Phase-4 candidate metadata is not exact")
    else:
        _p4_require(p4["state"] == "complete",
                    "Phase 4 must be in progress or independently complete")
        _validate_signed_phase4_artifacts(p4["artifacts"])
        _p4_require(p4["evidence"] == ["evidence/p5-phase-4.json"]
                    and len(p4["review_ids"]) >= 2 and p4["waiver"] is None,
                    "signed Phase 4 lacks aggregate evidence or independent reviews")

    later_ids = (
        "P5A-DIAGRAM-MATROID", "P5A-CLASSIFICATION-ASSEMBLIES",
        "P5A-INTEGRATION",
    )
    for position, row_id in enumerate(later_ids):
        row = rows[row_id]
        prior = [rows[prior_id] for prior_id in later_ids[:position]]
        if row["state"] == "pending":
            _p4_require(row["artifacts"] == [] and row["evidence"] == []
                        and row["review_ids"] == [] and row["waiver"] is None,
                        f"pending later phase carries started metadata: {row_id}")
        elif row["state"] == "in_progress":
            _p4_require(bool(row["artifacts"]) and row["evidence"] == []
                        and row["review_ids"] == [] and row["waiver"] is None,
                        f"in-progress later phase is signed or lacks artifacts: {row_id}")
        else:
            _p4_require(row["state"] == "complete" and bool(row["evidence"])
                        and len(row["review_ids"]) >= 2,
                        f"completed later phase lacks signed evidence: {row_id}")
        if row["state"] != "pending":
            _p4_require(p4["state"] == "complete"
                        and all(prior_row["state"] == "complete"
                                for prior_row in prior),
                        f"later phase skipped a prerequisite: {row_id}")


def check_lifecycle_and_registry(report: dict[str, object]) -> None:
    registry = _load_repository_json("claims_registry.json")
    status = _load_repository_json("implementation_status.json")
    taxonomy = _load_repository_json("registry_taxonomy.json")
    historical = _load_repository_json("historical_threads.json")
    reviews = _load_repository_json("reviews/reviews.json")
    findings = _load_repository_json("reviews/finding-domains.json")
    research = (ROOT / "research-registry.md").read_text(encoding="utf-8")
    plan = (ROOT / "plan-5.md").read_text(encoding="utf-8")
    validate_registry(registry)
    validate_review_registry(reviews)
    _validate_phase4_and_later_progress(status, reviews)
    synthetic_signed_artifacts = list(PHASE4_CANDIDATE_ARTIFACTS) + [
        "evidence/p5-phase-4.json", "reviews/p5-phase-4-eng-2.md",
    ]
    _validate_signed_phase4_artifacts(synthetic_signed_artifacts)
    synthetic_missing_ledger = [
        artifact for artifact in synthetic_signed_artifacts
        if artifact != "reviews/reviews.json"
    ]
    require_rejected(
        lambda: _validate_signed_phase4_artifacts(synthetic_missing_ledger),
        error=Phase4VerificationError,
        label="synthetic signed Phase 4 missing the central review registry",
    )
    disposition_ids = validate_registry_taxonomy(
        taxonomy, registry, plan, reviews, research, status,
        require_signed_deferrals=True)
    validate_historical_threads(historical, registry, taxonomy, disposition_ids)
    validate_finding_domains(findings, reviews, maximum_phase=4)

    rows = {row["id"]: row for row in status["deliverables"]}
    p3 = rows["P5A-TRANSITION-PRESENTATION"]
    _p4_require(p3["state"] == "complete"
                and p3["evidence"] == ["evidence/p5-phase-3.json"]
                and p3["review_ids"] == ["P5A-P3-MATH-2", "P5A-P3-ENG-2"],
                "Phase 3 is not the exact independently signed prerequisite")
    mutated_progress = deepcopy(status)
    mutated_phase4 = next(
        row for row in mutated_progress["deliverables"]
        if row["id"] == "P5A-SYNDROME-CENSUS"
    )
    mutated_phase4["state"] = "in_progress"
    mutated_phase4["artifacts"] = list(PHASE4_CANDIDATE_ARTIFACTS)
    mutated_phase4["evidence"] = ["evidence/p5-phase-3.json"]
    mutated_phase4["review_ids"] = []
    # Isolate the Phase-4 mutation after later phases have legitimately
    # started; otherwise the global one-in-progress gate masks the intended
    # premature-evidence rejection with a lifecycle-order error.
    for later_id in (
        "P5A-DIAGRAM-MATROID", "P5A-CLASSIFICATION-ASSEMBLIES",
        "P5A-INTEGRATION",
    ):
        later = next(row for row in mutated_progress["deliverables"]
                     if row["id"] == later_id)
        later["state"] = "pending"
        later["artifacts"] = []
        later["evidence"] = []
        later["review_ids"] = []
        later["waiver"] = None
    require_rejected(
        lambda: _validate_phase4_and_later_progress(mutated_progress, reviews),
        error=Phase4VerificationError,
        label="in-progress Phase 4 carrying premature evidence",
    )

    taxonomy_rows = {row["id"]: row for row in taxonomy["normative_rows"]}
    terminal_expectations = {
        "RR-P0-CENSUS-VALID/U2-GF2-WLE4": "THM",
        "RR-P0-CENSUS-VALID/U2-GF2-W5-6": "EXP_INCONCLUSIVE",
        "RR-P7-SYNDROME-TOWER-CENSUS/K1-SOLVED-WEIGHTS": "THM",
        "RR-P7-SYNDROME-TOWER-CENSUS/K2-WLE3": "THM",
    }
    report_terminals = {record["row_id"]: record["terminal"]
                        for record in report["terminal_records"]}
    _p4_require(report_terminals == terminal_expectations,
                "Phase-4 terminal records differ from the exact branch domain")
    phase7_successor = (
        taxonomy["normative_rows_sha256"] == PHASE7_TAXONOMY_ROWS_SHA256)
    if phase7_successor:
        validate_live_unsigned_phase7_successor(taxonomy)
    for row_id, terminal in terminal_expectations.items():
        row = taxonomy_rows[row_id]
        _p4_require((row["status"] == terminal if phase7_successor
                     else row["status"] == "OPEN")
                    and terminal in row["allowed_terminal_states"],
                    f"{row_id}: terminal typing/reconciliation changed")
    protected_statuses = {
        "RR-P0-CENSUS-VALID": "OPEN",
        "RR-P0-CENSUS-VALID/U2-GF2-W5-6": "EXP_INCONCLUSIVE",
        "RR-P0-CENSUS-VALID/U2-GF2-W7": "EXP_INCONCLUSIVE",
        "P5-SUPPORT-CAP2-EXACT-VALUE/U2-GF2-CHART": "EXP_INCONCLUSIVE",
        "RR-P7-WEIGHT6-CERTIFIED-EXCLUSION/U2-GF2-CHART":
            "EXP_INCONCLUSIVE",
        "RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION": "OPEN",
        "RR-P7-SYNDROME-TOWER-CENSUS": "OPEN",
        "RR-P7-TOWER-ASYMPTOTICS": "OPEN",
    }
    expected_protected = (protected_statuses if phase7_successor else
                          {row_id: "OPEN" for row_id in protected_statuses})
    _p4_require(all(taxonomy_rows[row_id]["status"] == status_value
                    for row_id, status_value in expected_protected.items()),
                "a chart, analytic, or tower terminal boundary changed")
    live_ids = {claim["id"] for claim in registry["claims"]}
    _p4_require({
        "P5A-SYNDROME-CENSUS-U2-GF2-WLE4",
        "P5A-SYNDROME-TOWER-K1-WLE4",
        "P5A-SYNDROME-TOWER-K2-WLE3",
    } <= live_ids, "Phase-4 exact live claims are absent")
    claim_index = {claim["id"]: claim for claim in registry["claims"]}
    expected_statements = {
        "P5A-SYNDROME-CENSUS-U2-GF2-WLE4":
            "In the fixed U2/GF(2), support-cap-two 1,000-column dictionary, the exact syndrome-valid distinct-subset coefficients W0 through W4 are all zero, and all 16 verified goal-isotropy fixed terms, Burnside orbit counts, orbit partitions, and stabilizer sums are exactly zero.",
        "P5A-SYNDROME-TOWER-K1-WLE4":
            "The syndrome-enforced K1 tower slice is exactly the fixed base census: every coefficient, every G16 fixed term, and every orbit count at W0 through W4 is zero.",
        "P5A-SYNDROME-TOWER-K2-WLE3":
            "For the level-two tensor-product dictionary, the tensor-square target has factor-flattening rank 16 while all 1,000,000 product columns have rank one; therefore the syndrome-valid coefficients and all 512 wreath fixed-term and orbit counts are zero at W0 through W3.",
    }
    for claim_id, statement in expected_statements.items():
        claim = claim_index[claim_id]
        _p4_require(claim["status"] == "comp_chart"
                    and claim["statement"] == statement
                    and claim["context"]["base_ring"] == "GF(2)"
                    and claim["context"]["characteristic"] == 2
                    and claim["descent"]["kind"] == "chart_only",
                    f"{claim_id}: live claim was promoted or reworded")
        lowered = claim["statement"].lower()
        _p4_require(not any(marker in lowered for marker in
                            ("intrinsic", "analytic", "field-complete",
                             "all fields", "unrestricted support")),
                    f"{claim_id}: live statement contains promotion wording")
    print("phase4 prerequisite/lifecycle/terminal taxonomy boundaries [ok]")


def main() -> None:
    print(FAMILY)
    report, coverage = check_core_and_reports()
    check_coverage(report, coverage)
    check_mutations(report, coverage)
    check_family_and_docs()
    check_lifecycle_and_registry(report)
    print("P5 PHASE 4 CHECKS PASS")


if __name__ == "__main__":
    main()
