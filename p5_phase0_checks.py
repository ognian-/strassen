#!/usr/bin/env python3
"""Plan-5 Phase-0 registry, taxonomy, semantic-history, and ordering gate."""

from __future__ import annotations

import json
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from verification import require, require_rejected
from validate_claims import (
    _canonical_json_sha256,
    validate_cited_review_ids,
    validate_finding_domains,
    validate_historical_threads,
    validate_registry,
    validate_registry_taxonomy,
    validate_retirement_records,
    validate_review_registry,
    validate_status,
    validate_taxonomy_deferrals,
)
from p5_phase7_checks import (
    EXPECTED_NORMATIVE_ROWS_SHA256 as PHASE7_TAXONOMY_ROWS_SHA256,
    validate_live_unsigned_phase7_successor,
)


ROOT = Path(__file__).resolve().parent
BASELINE_STATUSES = {
    "P0-SANDWICH-64": "comp",
    "P0-CHART-NONDESCENT": "comp_chart",
    "P0-FACTOR-MATROIDS": "comp",
    "P0-CUBE-SUBGROUP": "comp_chart",
    "P0-SHORT-MOVE-PROFILE": "comp_chart",
    "P0-N3-LOCAL-SAMPLE": "empirical",
    "P0-UNSIGNED-SUPPORT-NONDESCENT": "comp_chart",
    "P0-SIGNED-GRAM-DESCENT": "open",
    "P0-CENSUS-SCOPE": "open",
    "P0-KNOT-BRIDGE": "open",
    "P0-RATIONAL-NORMAL-FORM": "open",
    "P0-DEFORMATION-SCOPE": "open",
    "P0-REGISTRY-INTEGRITY": "comp",
    "P0-DELSARTE-NEGATIVE": "comp_negative",
}
PHASE0_NOT_CLEAR_AUDITS = {
    "P5A-P0-MATH-1", "P5A-P0-ENG-1",
    "P5A-P0-MATH-2", "P5A-P0-ENG-2",
    "P5A-P0-MATH-3",
    "P5A-P0-MATH-4", "P5A-P0-ENG-4",
    "P5A-P0-MATH-5", "P5A-P0-ENG-5",
}
PHASE0_CLEAR_AUDITS = {
    "P5A-P0-ENG-3", "P5A-P0-MATH-6", "P5A-P0-ENG-6",
}
PHASE0_AUDITS = PHASE0_NOT_CLEAR_AUDITS | PHASE0_CLEAR_AUDITS
PHASE0_FINAL_REVIEW_IDS = ["P5A-P0-MATH-6", "P5A-P0-ENG-6"]
PHASE0_MATH_CLOSURES = [
    "P5A0-MATH-B01", "P5A0-MATH-B02", "P5A0-MATH-M01",
    "P5A0-MATH-M02", "P5A0-MATH-M03", "P5A0-MATH-M04",
    "P5A0-MATH-MIN01", "P5A0-MATH-B02-R2", "P5A0-MATH-M01-R2",
    "P5A0-MATH-M03-R2", "P5A0-MATH-M04-R2", "P5A0-MATH-R2-M01",
    "P5A0-MATH-R3-M01", "P5A0-MATH-R3-M02",
    "P5A0-MATH-R3-M01-R4", "P5A0-MATH-R3-M01-R5",
]
PHASE0_ENG_CLOSURES = [
    "P5-P0-ENG-005", "P5-P0-ENG-006",
    "P5-P0-ENG-005-R5", "P5-P0-ENG-006-R5",
]


def load_json(path: str) -> object:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def rehash_taxonomy(data: dict) -> None:
    data["normative_rows_sha256"] = _canonical_json_sha256(
        data["normative_rows"])


def rehash_history(data: dict) -> None:
    data["inventory_sha256"] = _canonical_json_sha256({
        "threads": data["threads"],
        "policy_exclusions": data["policy_exclusions"],
    })


def row(data: dict, row_id: str) -> dict:
    return next(item for item in data["normative_rows"]
                if item["id"] == row_id)


def validate_taxonomy_fixture(
    data: dict, registry: dict, plan: str, reviews: dict, research: str,
    status: dict,
) -> None:
    validate_registry_taxonomy(
        data, registry, plan, reviews, research, status)


def retirement_review_fixture(reviews: dict) -> dict:
    fixture = deepcopy(reviews)
    fixture["reviews"].extend(({
        "id": "P5A-P0-RETIRE-MATH",
        "phase": 0,
        "role": "mathematics_scope",
        "reviewer": "/root/p5a_retire_math",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-REGISTRY"],
        "findings": [],
        "closes": [],
    }, {
        "id": "P5A-P0-RETIRE-ENG",
        "phase": 0,
        "role": "engineering",
        "reviewer": "/root/p5a_retire_eng",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-REGISTRY"],
        "findings": [],
        "closes": [],
    }))
    return fixture


def valid_retirement_status(status: dict) -> dict:
    fixture = deepcopy(status)
    retirement_row = next(item for item in fixture["deliverables"]
                          if item["id"] == "P5A-REGISTRY")
    retirement_row["waiver"] = {
        "type": "retirement",
        "target_row": "RR-P0-CENSUS-VALID",
        "phase": 0,
        "deliverable_id": "P5A-REGISTRY",
        "rationale": "Mutation-only fixture for the typed retirement path.",
        "changed_artifacts": ["registry_taxonomy.json"],
        "reviewer_ids": ["P5A-P0-RETIRE-MATH", "P5A-P0-RETIRE-ENG"],
    }
    return fixture


def prerequisite_deferral_fixture(
    taxonomy: dict, status: dict, reviews: dict,
) -> tuple[dict, dict, dict]:
    taxonomy_fixture = deepcopy(taxonomy)
    status_fixture = deepcopy(status)
    reviews_fixture = deepcopy(reviews)
    for status_row in status_fixture["deliverables"]:
        if not status_row["id"].startswith("P5A-"):
            continue
        if status_row["phase"] <= 4:
            status_row["state"] = "complete"
        elif status_row["phase"] == 5:
            # A signed prerequisite deferral is legal only after its
            # activation deliverable has reached a reviewed terminal.
            status_row["state"] = "complete"
        else:
            status_row["state"] = "pending"
    reviews_fixture["reviews"].extend(({
        "id": "P5A-P5-PREREQ-MATH",
        "phase": 5,
        "role": "mathematics_scope",
        "reviewer": "/root/p5a_phase5_prereq_math",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
        "findings": [],
        "closes": [],
    }, {
        "id": "P5A-P5-PREREQ-ENG",
        "phase": 5,
        "role": "engineering",
        "reviewer": "/root/p5a_phase5_prereq_eng",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
        "findings": [],
        "closes": [],
    }))
    correspondence = row(
        taxonomy_fixture, "RR-P5-MOVE-CORRESPONDENCE/V1")
    correspondence["deferral"] = {
        "type": "prerequisite",
        "scope": "Conditional V1 target blocked before attempt activation.",
        "rationale": "Constructor V1 ended THM-NEG, so no correspondence "
                     "attempt was instantiated and the target remains OPEN.",
        "prerequisite_row": "RR-P5-DIAGRAM-CONSTRUCTION/V1",
        "prerequisite_terminal": "THM-NEG",
        "terminal_record": "fixtures/p5-prerequisite/terminal-record.json",
        "terminal_record_sha256":
            "2bcda71cd747cb9981826f2f025d2ada5288b19eacbbfd65a9336190faaea51d",
        "phase": 5,
        "deliverable_id": "P5A-DIAGRAM-MATROID",
        "reviewer_ids": [
            "P5A-P5-PREREQ-MATH", "P5A-P5-PREREQ-ENG"],
    }
    return taxonomy_fixture, status_fixture, reviews_fixture


def main() -> None:
    schema = load_json("claims_registry.schema.json")
    registry = load_json("claims_registry.json")
    taxonomy = load_json("registry_taxonomy.json")
    historical = load_json("historical_threads.json")
    status = load_json("implementation_status.json")
    reviews = load_json("reviews/reviews.json")
    findings = load_json("reviews/finding-domains.json")
    plan = (ROOT / "plan-5.md").read_text(encoding="utf-8")
    research = (ROOT / "research-registry.md").read_text(encoding="utf-8")
    round4_math_record = (ROOT / "reviews/p5-phase-0-math-4.md").read_text(
        encoding="utf-8")
    round4_eng_record = (ROOT / "reviews/p5-phase-0-eng-4.md").read_text(
        encoding="utf-8")
    round5_math_record = (ROOT / "reviews/p5-phase-0-math-5.md").read_text(
        encoding="utf-8")
    round5_eng_record = (ROOT / "reviews/p5-phase-0-eng-5.md").read_text(
        encoding="utf-8")
    round6_math_record = (ROOT / "reviews/p5-phase-0-math-6.md").read_text(
        encoding="utf-8")
    round6_eng_record = (ROOT / "reviews/p5-phase-0-eng-6.md").read_text(
        encoding="utf-8")
    round4_math_normalized = " ".join(round4_math_record.split())
    round4_eng_normalized = " ".join(round4_eng_record.split())
    round5_math_normalized = " ".join(round5_math_record.split())
    round5_eng_normalized = " ".join(round5_eng_record.split())
    round6_math_normalized = " ".join(round6_math_record.split())
    round6_eng_normalized = " ".join(round6_eng_record.split())

    require(schema["properties"]["schema_version"]["const"] == 2,
            "claim schema is not version 2")
    claim_schema = schema["properties"]["claims"]["items"]
    required_claim_fields = set(claim_schema["required"])
    require({"parent_row", "restricted_instance_of", "deferral", "waiver"}
            <= required_claim_fields,
            "claim schema omits Plan-5 relationship/waiver fields")
    retirement_schema = claim_schema["properties"]["waiver"]["oneOf"][1]
    require(set(retirement_schema["required"]) == {
        "type", "target_row", "phase", "deliverable_id", "rationale",
        "changed_artifacts", "reviewer_ids",
    } and retirement_schema["properties"]["type"]["const"] == "retirement",
            "retirement schema lacks target/phase/deliverable/review binding")

    validate_registry(registry)
    validate_status(status, review_data=reviews)
    review_index = validate_review_registry(reviews)
    validate_finding_domains(findings, reviews)
    require({"P5-R1", "P5-R2", "P5-R3"} <= set(review_index),
            "plan-5 source-review records do not resolve")
    require(PHASE0_NOT_CLEAR_AUDITS <= set(review_index)
            and all(review_index[review_id]["outcome"] == "not_clear"
                    for review_id in PHASE0_NOT_CLEAR_AUDITS),
            "Phase-0 NOT-CLEAR audits were erased or rewritten")
    require(PHASE0_CLEAR_AUDITS <= set(review_index)
            and all(review_index[review_id]["outcome"] == "clear"
                    for review_id in PHASE0_CLEAR_AUDITS),
            "Phase-0 CLEAR audits were erased or rewritten")
    opened_review_ids = {
        event["review_id"] for event in findings["events"]
        if event["event"] == "opened"
    }
    closed_review_ids = {
        event["review_id"] for event in findings["events"]
        if event["event"] == "closed"
    }
    require(PHASE0_NOT_CLEAR_AUDITS <= opened_review_ids,
            "Phase-0 findings lack authoritative opened events")
    require(PHASE0_CLEAR_AUDITS <= closed_review_ids,
            "Phase-0 finding closures lack authoritative closed events")

    round3_eng = review_index["P5A-P0-ENG-3"]
    require(round3_eng["reviewer"] == "/root/phase0_eng_review"
            and round3_eng["role"] == "engineering"
            and round3_eng["counts"] == {
                "blockers": 0, "majors": 0, "minors": 0}
            and round3_eng["reviewed_deliverables"] == ["P5A-REGISTRY"]
            and set(round3_eng["closes"]) == {
                "P5-P0-ENG-001", "P5-P0-ENG-001-R2",
                "P5-P0-ENG-002", "P5-P0-ENG-003",
                "P5-P0-ENG-003-R2", "P5-P0-ENG-004",
                "P5-P0-ENG-004-R2"},
            "Round-3 engineering CLEAR provenance regressed")
    round3_math = review_index["P5A-P0-MATH-3"]
    require(round3_math["reviewer"] == "/root/phase0_math_review"
            and round3_math["role"] == "mathematics_scope"
            and round3_math["counts"] == {
                "blockers": 0, "majors": 2, "minors": 0}
            and round3_math["reviewed_deliverables"] == ["P5A-REGISTRY"]
            and round3_math["findings"] == [
                "P5A0-MATH-R3-M01", "P5A0-MATH-R3-M02"]
            and round3_math["closes"] == [],
            "Round-3 mathematics NOT-CLEAR provenance regressed")
    round4_math = review_index["P5A-P0-MATH-4"]
    require(round4_math["reviewer"] == "/root/phase0_math_review"
            and round4_math["role"] == "mathematics_scope"
            and round4_math["counts"] == {
                "blockers": 0, "majors": 1, "minors": 0}
            and round4_math["reviewed_deliverables"] == ["P5A-REGISTRY"]
            and round4_math["findings"] == ["P5A0-MATH-R3-M01-R4"]
            and round4_math["closes"] == [],
            "Round-4 mathematics NOT-CLEAR provenance regressed")
    round4_eng = review_index["P5A-P0-ENG-4"]
    require(round4_eng["reviewer"] == "/root/phase0_eng_review"
            and round4_eng["role"] == "engineering"
            and round4_eng["counts"] == {
                "blockers": 0, "majors": 2, "minors": 0}
            and round4_eng["reviewed_deliverables"] == ["P5A-REGISTRY"]
            and round4_eng["findings"] == [
                "P5-P0-ENG-005", "P5-P0-ENG-006"]
            and round4_eng["closes"] == [],
            "Round-4 engineering NOT-CLEAR provenance regressed")
    require("P5A0-MATH-R3-M01` remains substantively open" in
            round4_math_normalized
            and "Every other mathematics finding from rounds 1 through 3 is "
                "substantively closed" in round4_math_normalized,
            "Round-4 mathematics prose lost its substantive lifecycle boundary")
    require("P5A-P0-ENG-3` remain closed" in round4_eng_normalized
            and "all 16 maximal-scope deferral rationales remains valid" in
                round4_eng_normalized,
            "Round-4 engineering prose rewrote valid Round-3 closures")
    round5_math = review_index["P5A-P0-MATH-5"]
    require(round5_math["reviewer"] == "/root/phase0_math_review"
            and round5_math["role"] == "mathematics_scope"
            and round5_math["counts"] == {
                "blockers": 0, "majors": 1, "minors": 0}
            and round5_math["reviewed_deliverables"] == ["P5A-REGISTRY"]
            and round5_math["findings"] == ["P5A0-MATH-R3-M01-R5"]
            and round5_math["closes"] == [],
            "Round-5 mathematics NOT-CLEAR provenance regressed")
    round5_eng = review_index["P5A-P0-ENG-5"]
    require(round5_eng["reviewer"] == "/root/phase0_eng_review"
            and round5_eng["role"] == "engineering"
            and round5_eng["counts"] == {
                "blockers": 0, "majors": 2, "minors": 0}
            and round5_eng["reviewed_deliverables"] == ["P5A-REGISTRY"]
            and round5_eng["findings"] == [
                "P5-P0-ENG-005-R5", "P5-P0-ENG-006-R5"]
            and round5_eng["closes"] == [],
            "Round-5 engineering NOT-CLEAR provenance regressed")
    require("P5A0-MATH-R3-M01` and its round-4 continuation "
            "`P5A0-MATH-R3-M01-R4` remain substantively open" in
            round5_math_normalized,
            "Round-5 mathematics prose lost the continuing open finding")
    require("P5A-P0-ENG-3` remain closed" in round5_eng_normalized,
            "Round-5 engineering prose rewrote valid Round-3 closures")

    round6_math = review_index["P5A-P0-MATH-6"]
    require(round6_math["reviewer"] == "/root/phase0_math_review"
            and round6_math["role"] == "mathematics_scope"
            and round6_math["outcome"] == "clear"
            and round6_math["counts"] == {
                "blockers": 0, "majors": 0, "minors": 0}
            and round6_math["reviewed_deliverables"] == ["P5A-REGISTRY"]
            and round6_math["findings"] == []
            and round6_math["closes"] == PHASE0_MATH_CLOSURES,
            "Round-6 mathematics CLEAR provenance regressed")
    round6_eng = review_index["P5A-P0-ENG-6"]
    require(round6_eng["reviewer"] == "/root/phase0_eng_review"
            and round6_eng["role"] == "engineering"
            and round6_eng["outcome"] == "clear"
            and round6_eng["counts"] == {
                "blockers": 0, "majors": 0, "minors": 0}
            and round6_eng["reviewed_deliverables"] == ["P5A-REGISTRY"]
            and round6_eng["findings"] == []
            and round6_eng["closes"] == PHASE0_ENG_CLOSURES,
            "Round-6 engineering CLEAR provenance regressed")
    require("No finding remains open in the Phase-0 mathematics/scope review "
            "domain" in round6_math_normalized
            and "does not authorize or report any Phase-1 implementation" in
                round6_math_normalized,
            "Round-6 mathematics prose lost its final scope boundary")
    require("P5A-P0-ENG-3` remain closed" in round6_eng_normalized
            and "Phase 1 remains pending and empty" in round6_eng_normalized,
            "Round-6 engineering prose lost prior closures or phase boundary")

    p5_row = next(item for item in status["deliverables"]
                  if item["id"] == "P5A-REGISTRY")
    require(p5_row["state"] == "complete"
            and p5_row["acceptance"] == [
                "python p5_phase0_checks.py",
                "python -O p5_phase0_checks.py"]
            and p5_row["evidence"] == ["evidence/p5-phase-0.json"]
            and p5_row["review_ids"] == PHASE0_FINAL_REVIEW_IDS
            and p5_row["waiver"] is None,
            "Phase-0 completion status is not exactly review/evidence bound")
    required_audit_artifacts = {
        "reviews/finding-domains.json", "reviews/p5-phase-0-math-1.md",
        "reviews/p5-phase-0-eng-1.md", "reviews/p5-phase-0-math-2.md",
        "reviews/p5-phase-0-eng-2.md", "reviews/p5-phase-0-math-3.md",
        "reviews/p5-phase-0-eng-3.md", "reviews/p5-phase-0-math-4.md",
        "reviews/p5-phase-0-eng-4.md", "reviews/p5-phase-0-math-5.md",
        "reviews/p5-phase-0-eng-5.md",
        "reviews/p5-phase-0-math-6.md", "reviews/p5-phase-0-eng-6.md",
        "fixtures/p5-prerequisite/constructor-obstruction.json",
        "fixtures/p5-prerequisite/terminal-record.json",
    }
    require(required_audit_artifacts <= set(p5_row["artifacts"]),
            "Phase-0 deliverable omits its recorded audit artifacts")

    disposition_ids = validate_registry_taxonomy(
        taxonomy, registry, plan, reviews, research, status,
        require_signed_deferrals=p5_row["state"] == "complete")
    validate_historical_threads(
        historical, registry, taxonomy, disposition_ids)
    validate_retirement_records(registry, status, taxonomy, reviews)
    validate_cited_review_ids(reviews, plan, research,
                              json.dumps(registry, sort_keys=True))
    current_statuses = {
        claim["id"]: claim["status"] for claim in registry["claims"]
    }
    require(all(current_statuses.get(claim_id) == claim_status
                for claim_id, claim_status in BASELINE_STATUSES.items()),
            "Phase 0 changed a carried-forward mathematical claim status")

    pending = [item["id"] for item in taxonomy["normative_rows"]
               if item["deferral"] is not None
               and not item["deferral"]["reviewer_ids"]]
    require(not pending, "completed Phase 0 retains unsigned deferrals")
    phase1_row = next(item for item in status["deliverables"]
                      if item["id"] == "P5A-SYMMETRY")
    require(phase1_row["state"] == "complete"
            and phase1_row["evidence"] == ["evidence/p5-phase-1.json"]
            and phase1_row["review_ids"]
            == ["P5A-P1-MATH-3", "P5A-P1-ENG-3"]
            and phase1_row["waiver"] is None,
            "Phase-1 completion is not bound to its final reviews/evidence")
    phase2_row = next(item for item in status["deliverables"]
                      if item["id"] == "P5A-PROP-SIGNATURE")
    if taxonomy["normative_rows_sha256"] == PHASE7_TAXONOMY_ROWS_SHA256:
        validate_live_unsigned_phase7_successor(taxonomy)
    else:
        require(phase2_row["state"] == "pending"
                and not phase2_row["artifacts"]
                and not phase2_row["evidence"]
                and not phase2_row["review_ids"]
                and phase2_row["waiver"] is None,
                "Phase 2 started during Phase-1 closeout")

    prerequisite_taxonomy, prerequisite_status, prerequisite_reviews = \
        prerequisite_deferral_fixture(taxonomy, status, reviews)

    terminal_record_path = "fixtures/p5-prerequisite/terminal-record.json"
    obstruction_path = \
        "fixtures/p5-prerequisite/constructor-obstruction.json"
    terminal_record_fixture = load_json(terminal_record_path)
    obstruction_fixture = load_json(obstruction_path)
    if taxonomy["normative_rows_sha256"] == PHASE7_TAXONOMY_ROWS_SHA256:
        # Preserve the historical fixture bytes while rebinding the in-memory
        # Phase-7 regression copy to the reviewed final Plan-5 bytes.
        obstruction_fixture["source_expression"]["sha256"] = sha256(
            (ROOT / "plan-5.md").read_bytes()).hexdigest()

    def with_terminal_documents(
        terminal_record: dict,
        certificate: dict | None = None,
    ) -> tuple[dict, dict[str, object]]:
        terminal_copy = deepcopy(terminal_record)
        overrides: dict[str, object] = {terminal_record_path: terminal_copy}
        if certificate is not None:
            certificate_copy = deepcopy(certificate)
            terminal_copy["certificate"]["sha256"] = \
                _canonical_json_sha256(certificate_copy)
            overrides[terminal_copy["certificate"]["path"]] = \
                certificate_copy
        taxonomy_copy = deepcopy(prerequisite_taxonomy)
        fixture_deferral = row(
            taxonomy_copy, "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"]
        fixture_deferral["terminal_record_sha256"] = \
            _canonical_json_sha256(terminal_copy)
        return taxonomy_copy, overrides

    prerequisite_taxonomy, fixture_overrides = with_terminal_documents(
        terminal_record_fixture, obstruction_fixture)
    validate_taxonomy_deferrals(
        prerequisite_taxonomy, prerequisite_reviews, prerequisite_status,
        allow_fixture=True, document_overrides=fixture_overrides)
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            prerequisite_taxonomy, prerequisite_reviews, prerequisite_status,
            document_overrides=fixture_overrides),
        label="fixture-only prerequisite evidence enters production mode")

    disguised_record = deepcopy(terminal_record_fixture)
    disguised_record["fixture_only"] = False
    disguised_certificate = deepcopy(obstruction_fixture)
    disguised_certificate["fixture_only"] = False
    disguised_taxonomy, disguised_overrides = with_terminal_documents(
        disguised_record, disguised_certificate)
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            disguised_taxonomy, prerequisite_reviews, prerequisite_status,
            allow_fixture=True, document_overrides=disguised_overrides),
        label="fixture paths are disguised as production evidence")

    for invalid_terminal_path in (
        "claims_registry.json", "historical_threads.json",
        "evidence/phase-5.json",
    ):
        malformed = deepcopy(prerequisite_taxonomy)
        invalid_deferral = row(
            malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"]
        invalid_deferral["terminal_record"] = invalid_terminal_path
        invalid_deferral["terminal_record_sha256"] = sha256(
            (ROOT / invalid_terminal_path).read_bytes()).hexdigest()
        require_rejected(
            lambda malformed=malformed: validate_taxonomy_deferrals(
                malformed, prerequisite_reviews, prerequisite_status,
                allow_fixture=True),
            label=f"arbitrary terminal JSON is rejected: {invalid_terminal_path}")

    terminal_binding_mutations = (
        ("row_id", "RR-P5-MOVE-CORRESPONDENCE/V1", "wrong row"),
        ("terminal", "EXP_INCONCLUSIVE", "wrong terminal"),
        ("phase", 4, "wrong phase"),
        ("deliverable_id", "P5A-SYNDROME-CENSUS", "wrong deliverable"),
        ("review_ids", ["P5A-P5-PREREQ-ENG", "P5A-P5-PREREQ-MATH"],
         "wrong review IDs"),
    )
    for field, value, label in terminal_binding_mutations:
        malformed_record = deepcopy(terminal_record_fixture)
        malformed_record[field] = value
        malformed, overrides = with_terminal_documents(malformed_record)
        require_rejected(
            lambda malformed=malformed, overrides=overrides:
                validate_taxonomy_deferrals(
                    malformed, prerequisite_reviews, prerequisite_status,
                    allow_fixture=True, document_overrides=overrides),
            label=f"terminal record has {label}")

    malformed_record = deepcopy(terminal_record_fixture)
    malformed_record.pop("row_id")
    malformed, overrides = with_terminal_documents(malformed_record)
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True, document_overrides=overrides),
        label="terminal record is missing a required field")
    malformed_record = deepcopy(terminal_record_fixture)
    malformed_record["unexpected"] = "field"
    malformed, overrides = with_terminal_documents(malformed_record)
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True, document_overrides=overrides),
        label="terminal record has an extra field")

    malformed_record = deepcopy(terminal_record_fixture)
    malformed_record["certificate"]["kind"] = \
        "constructor_coverage_ledger"
    malformed, overrides = with_terminal_documents(malformed_record)
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True, document_overrides=overrides),
        label="terminal record cites the wrong certificate kind")
    malformed_record = deepcopy(terminal_record_fixture)
    malformed_record["certificate"]["sha256"] = "0" * 64
    malformed, overrides = with_terminal_documents(malformed_record)
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True, document_overrides=overrides),
        label="terminal record cites the wrong certificate hash")

    malformed_certificate = deepcopy(obstruction_fixture)
    malformed_certificate["source_expression"]["row_id"] = \
        "RR-P5-MOVE-CORRESPONDENCE/V1"
    malformed, overrides = with_terminal_documents(
        terminal_record_fixture, malformed_certificate)
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True, document_overrides=overrides),
        label="constructor obstruction has wrong bound content")
    malformed_certificate = deepcopy(obstruction_fixture)
    malformed_certificate["source_expression"]["sha256"] = "0" * 64
    malformed, overrides = with_terminal_documents(
        terminal_record_fixture, malformed_certificate)
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True, document_overrides=overrides),
        label="constructor obstruction has wrong content-file hash")
    malformed_certificate = deepcopy(obstruction_fixture)
    malformed_certificate.pop("obstruction")
    malformed, overrides = with_terminal_documents(
        terminal_record_fixture, malformed_certificate)
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True, document_overrides=overrides),
        label="constructor obstruction is missing a required field")
    malformed_certificate = deepcopy(obstruction_fixture)
    malformed_certificate["unexpected"] = "field"
    malformed, overrides = with_terminal_documents(
        terminal_record_fixture, malformed_certificate)
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True, document_overrides=overrides),
        label="constructor obstruction has an extra field")

    constructor_row = row(
        prerequisite_taxonomy, "RR-P5-DIAGRAM-CONSTRUCTION/V1")
    exp_certificate = {
        "schema_version": 1,
        "certificate_type": "constructor_coverage_ledger",
        "fixture_only": True,
        "row_id": constructor_row["id"],
        "terminal": "EXP_INCONCLUSIVE",
        "ledger_schema": "P5-COVERAGE-LEDGER-V1",
        "universe_id": constructor_row["coverage"]["universe_id"],
        "declared_cap": constructor_row["coverage"]["cap"],
        "branches": [],
        "complete": True,
    }
    verification_hash = sha256((ROOT / "verification.py").read_bytes()).hexdigest()
    for position, branch_id in enumerate(
            constructor_row["coverage"]["branch_ids"]):
        capped = position == 0
        exp_certificate["branches"].append({
            "row_id": constructor_row["id"],
            "universe_id": constructor_row["coverage"]["universe_id"],
            "branch_id": branch_id,
            "disposition": (
                "capped-inconclusive" if capped else "exact-positive"),
            "cap": constructor_row["coverage"]["cap"] if capped else None,
            "evidence": [{
                "path": "verification.py", "sha256": verification_hash}],
            "unexplored": ["fixture-only unresolved frontier"] if capped else [],
        })
    exp_record = deepcopy(terminal_record_fixture)
    exp_record["terminal"] = "EXP_INCONCLUSIVE"
    exp_record["certificate"]["kind"] = "constructor_coverage_ledger"
    exp_taxonomy, exp_overrides = with_terminal_documents(
        exp_record, exp_certificate)
    row(exp_taxonomy, "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"][
        "prerequisite_terminal"] = "EXP_INCONCLUSIVE"
    validate_taxonomy_deferrals(
        exp_taxonomy, prerequisite_reviews, prerequisite_status,
        allow_fixture=True, document_overrides=exp_overrides)
    incomplete_certificate = deepcopy(exp_certificate)
    incomplete_certificate["branches"].pop()
    incomplete_taxonomy, incomplete_overrides = with_terminal_documents(
        exp_record, incomplete_certificate)
    row(incomplete_taxonomy, "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"][
        "prerequisite_terminal"] = "EXP_INCONCLUSIVE"
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            incomplete_taxonomy, prerequisite_reviews, prerequisite_status,
            allow_fixture=True, document_overrides=incomplete_overrides),
        label="EXP constructor ledger omits a declared branch")
    incomplete_certificate = deepcopy(exp_certificate)
    incomplete_certificate["branches"][0]["unexplored"] = []
    incomplete_taxonomy, incomplete_overrides = with_terminal_documents(
        exp_record, incomplete_certificate)
    row(incomplete_taxonomy, "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"][
        "prerequisite_terminal"] = "EXP_INCONCLUSIVE"
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            incomplete_taxonomy, prerequisite_reviews, prerequisite_status,
            allow_fixture=True, document_overrides=incomplete_overrides),
        label="EXP constructor ledger omits its unexplored frontier")

    malformed = deepcopy(prerequisite_taxonomy)
    row(malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")["role"] = "attempt"
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True),
        label="prerequisite deferral is attached to a nonconditional role")
    malformed_reviews = deepcopy(prerequisite_reviews)
    synthetic_review_index = {
        item["id"]: item for item in malformed_reviews["reviews"]}
    synthetic_review_index["P5A-P5-PREREQ-ENG"]["reviewer"] = \
        synthetic_review_index["P5A-P5-PREREQ-MATH"]["reviewer"]
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            prerequisite_taxonomy, malformed_reviews, prerequisite_status,
            allow_fixture=True),
        label="prerequisite deferral repeats one reviewer identity")
    malformed_reviews = deepcopy(prerequisite_reviews)
    next(item for item in malformed_reviews["reviews"]
         if item["id"] == "P5A-P5-PREREQ-MATH")["phase"] = 4
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            prerequisite_taxonomy, malformed_reviews, prerequisite_status,
            allow_fixture=True),
        label="prerequisite deferral review has the wrong phase")
    malformed_reviews = deepcopy(prerequisite_reviews)
    next(item for item in malformed_reviews["reviews"]
         if item["id"] == "P5A-P5-PREREQ-ENG")[
             "reviewed_deliverables"] = ["P5A-SYNDROME-CENSUS"]
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            prerequisite_taxonomy, malformed_reviews, prerequisite_status,
            allow_fixture=True),
        label="prerequisite deferral review has the wrong deliverable")
    malformed = deepcopy(prerequisite_taxonomy)
    row(malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"][
        "phase"] = 4
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True),
        label="prerequisite deferral carries the wrong phase")
    malformed = deepcopy(prerequisite_taxonomy)
    row(malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"][
        "deliverable_id"] = "P5A-SYNDROME-CENSUS"
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True),
        label="prerequisite deferral carries the wrong deliverable")
    malformed = deepcopy(prerequisite_taxonomy)
    row(malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"][
        "prerequisite_terminal"] = "THM"
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True),
        label="activation THM is used as a prerequisite failure")
    malformed = deepcopy(prerequisite_taxonomy)
    row(malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"][
        "rationale"] = "The constructor cap stopped correspondence."
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True),
        label="failed prerequisite is mislabeled as a cap")
    malformed = deepcopy(prerequisite_taxonomy)
    row(malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"][
        "prerequisite_row"] = "RR-P5-MOVE-CORRESPONDENCE"
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True),
        label="prerequisite deferral cites the wrong prerequisite row")
    malformed = deepcopy(prerequisite_taxonomy)
    row(malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"].pop(
        "terminal_record")
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True),
        label="prerequisite deferral omits its terminal record")
    malformed = deepcopy(prerequisite_taxonomy)
    row(malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")["deferral"][
        "terminal_record"] = "evidence/no-such-constructor-terminal.json"
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True),
        label="prerequisite deferral cites a nonexistent terminal record")
    malformed_status = deepcopy(prerequisite_status)
    next(item for item in malformed_status["deliverables"]
         if item["id"] == "P5A-DIAGRAM-MATROID")["state"] = "pending"
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            prerequisite_taxonomy, prerequisite_reviews, malformed_status,
            allow_fixture=True),
        label="prerequisite deferral binds a pending Phase-5 deliverable")
    malformed = deepcopy(prerequisite_taxonomy)
    row(malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")[
        "activation_contract"]["nonactivation_disposition"] = \
        "EXP_INCONCLUSIVE"
    require_rejected(
        lambda: validate_taxonomy_deferrals(
            malformed, prerequisite_reviews, prerequisite_status,
            allow_fixture=True),
        label="failed prerequisite fabricates correspondence EXP terminal")

    malformed_registry = deepcopy(registry)
    malformed_registry["claims"][0]["parent_row"] = "RR-DANGLING-PARENT"
    require_rejected(
        lambda: validate_registry(malformed_registry, check_files=False),
        label="claim has a dangling v2 parent row")
    malformed_registry = deepcopy(registry)
    first, second = malformed_registry["claims"][:2]
    first["parent_row"] = second["id"]
    second["parent_row"] = first["id"]
    require_rejected(
        lambda: validate_registry(malformed_registry, check_files=False),
        label="two live claims form an indirect parent cycle")
    malformed_registry = deepcopy(registry)
    first, second, third = malformed_registry["claims"][:3]
    first["parent_row"] = second["id"]
    first["restricted_instance_of"] = third["id"]
    require_rejected(
        lambda: validate_registry(malformed_registry, check_files=False),
        label="scalar claim parent and restricted target diverge")
    malformed_registry = deepcopy(registry)
    open_claim = next(claim for claim in malformed_registry["claims"]
                      if claim["status"] == "open")
    open_claim["deferral"] = {"rationale": "", "reviewer_ids": []}
    require_rejected(
        lambda: validate_registry(malformed_registry, check_files=False),
        label="claim has an empty v2 deferral rationale")
    malformed_registry = deepcopy(registry)
    malformed_registry["claims"][0]["waiver"] = {
        "type": "general", "target_row": malformed_registry["claims"][0]["id"],
        "phase": 0, "deliverable_id": "P5A-REGISTRY",
        "rationale": "not a retirement",
        "changed_artifacts": ["claims_registry.json"],
        "reviewer_ids": ["P0-MATH-3", "P0-ENG-3"],
    }
    require_rejected(
        lambda: validate_registry(malformed_registry, check_files=False),
        label="claim uses a non-retirement waiver type")

    taxonomy_mutations: list[tuple[str, dict, str]] = []
    malformed = deepcopy(taxonomy)
    row(malformed, "RR-P0-CENSUS-VALID/U2-GF2-WLE4")[
        "analysis_context"].pop("term_locus")
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("typed child loses one context field", malformed,
                               research))
    malformed = deepcopy(taxonomy)
    row(malformed, "RR-P0-CENSUS-VALID/U2-GF2-WLE4")[
        "allowed_terminal_states"] = ["THM"]
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("child terminal-state contract is weakened",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    row(malformed, "RR-P0-CENSUS-VALID/U2-GF2-WLE4")[
        "evidence_contract"]["mutation_fixture_required"] = False
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("child loses mutation evidence", malformed,
                               research))
    malformed = deepcopy(taxonomy)
    row(malformed, "RR-P0-CENSUS-VALID/U2-GF2-WLE4")[
        "coverage"]["branch_ids"].pop()
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("closed coverage universe loses one branch",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    row(malformed,
        "RR-P0-CENSUS-MODULI/U2-GF2-FULL-STABILIZER-ORBITS")[
            "analysis_context"]["support_locus"] = \
        "support-cap-two 1,000-column dictionary"
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("cap-free census child regresses to cap-two",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    malformed["normative_rows"] = [item for item in malformed["normative_rows"]
                                    if item["id"] !=
                                    "RR-P0-CENSUS-VALID/U2-GF2-W5-6"]
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("one of several census children is deleted",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    malformed["normative_rows"] = [item for item in malformed["normative_rows"]
                                    if item["id"] !=
                                    "RR-P7-EXACT-LASSERRE-BOUND/FORMULATION"]
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("deferred Lasserre formulation is deleted",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    malformed["normative_rows"] = [item for item in malformed["normative_rows"]
                                    if item["id"] !=
                                    "RR-P6-STRUCTURED-U3-ISD-LIFT"]
    malformed["research_open_ids"].remove("RR-P6-STRUCTURED-U3-ISD-LIFT")
    malformed["additional_row_ids"].remove("RR-P6-STRUCTURED-U3-ISD-LIFT")
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("structured U3 research row is deleted",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    first = malformed["normative_rows"][0]
    first["scope"] = "Plausible replacement with a recomputed file digest."
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("taxonomy row is silently replaced", malformed,
                               research))
    malformed = deepcopy(taxonomy)
    a = row(malformed, "RR-P0-CENSUS-VALID/U2-GF2-WLE4")
    b = row(malformed, "RR-P0-CENSUS-VALID/U2-GF2-W5-6")
    a["parent_rows"] = [b["id"]]
    a["restricted_instance_of"] = [b["id"]]
    b["parent_rows"] = [a["id"]]
    b["restricted_instance_of"] = [a["id"]]
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("taxonomy relationship cycle", malformed,
                               research))
    malformed = deepcopy(taxonomy)
    related = row(malformed,
                  "RR-FOUNDATION-TK/AUT-EPSILON-FINITE-ATTEMPT")
    related["role"] = "restricted_instance"
    related["restricted_instance_of"] = ["RR-FOUNDATION-TK"]
    related["allowed_terminal_states"] = [
        "THM", "THM-NEG", "EXP_INCONCLUSIVE"]
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("finite Aut(epsilon) falsely becomes TK child",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    row(malformed,
        "P5-UNIVERSAL-SUBSTITUTION-ELIMINATION/U2-Q-THETA-SIGN-CUBE")[
            "coverage"]["cap"] = "Sample 100 scalar assignments."
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("rational substitution universe is sampled",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    theta = row(malformed,
                "P5-UNIVERSAL-SUBSTITUTION-ELIMINATION/U2-Q-THETA-SIGN-CUBE")
    theta["analysis_context"]["coefficient_locus"] = "generic coefficients"
    theta["analysis_context"]["support_locus"] = "generic support"
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("theta sign-cube context becomes generic",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    row(malformed, "RR-P6-STRUCTURED-U3-ISD-LIFT")[
        "coverage"]["branch_ids"].pop()
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("structured U3 loses a support-profile branch",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    u3 = row(malformed, "RR-P6-STRUCTURED-U3-ISD-LIFT")
    u3["analysis_context"]["characteristic"] = 2
    u3["analysis_context"]["term_locus"] = "unspecified hit"
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("structured U3 loses target/lift hit semantics",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    constructor = row(malformed, "RR-P5-DIAGRAM-CONSTRUCTION/V1")
    correspondence = row(malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")
    constructor["evidence_contract"]["negative"] = \
        correspondence["evidence_contract"]["negative"]
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("correspondence obstruction negates constructor",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    row(malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")["role"] = "attempt"
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("conditional correspondence is activated early",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    correspondence = row(malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")
    correspondence["parent_rows"].remove("RR-P5-DIAGRAM-CONSTRUCTION/V1")
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("correspondence loses constructor prerequisite",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    row(malformed, "RR-P5-MOVE-CORRESPONDENCE/V1")["evidence_contract"][
        "inconclusive"] = (
            "A failed constructor prerequisite terminates the correspondence "
            "attempt EXP_INCONCLUSIVE and consumes its cap.")
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("failed prerequisite becomes attempt terminal",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    tower = row(malformed, "RR-P7-SYNDROME-TOWER-CENSUS")[
        "analysis_context"]
    tower["base_ring"] = "arbitrary base"
    tower["characteristic"] = "unrestricted"
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("syndrome tower context becomes generic",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    row(malformed,
        "RR-P7-SYNDROME-TOWER-CENSUS/K1-SOLVED-WEIGHTS")[
            "analysis_context"]["support_locus"] = "generic coset"
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("K1 solved context becomes generic", malformed,
                               research))
    malformed = deepcopy(taxonomy)
    k2_context = row(malformed,
                     "RR-P7-SYNDROME-TOWER-CENSUS/K2-WLE3")[
                         "analysis_context"]
    k2_context["matrix_format"] = "<2,2,2>"
    k2_context["term_locus"] = "aggregate coverage through weight 3"
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("K2 loses tensor format and per-term coverage",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    row(malformed, "RR-P7-TOWER-ASYMPTOTICS")["analysis_context"][
        "base_ring"] = "arbitrary base"
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("tower asymptotics context becomes generic",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    row(malformed, "RR-P5-FRAMED-VIRTUAL-SIGNATURE-ESCAPE")[
        "analysis_context"]["matrix_format"] = "<2,2,2>"
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("signature escape is falsely fixed U2",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    row(malformed, "RR-P5-SIGNED-GRAM-DETERMINANT-GROWTH")[
        "analysis_context"]["matrix_format"] = "<2,2,2>"
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("determinant growth loses its tensor tower",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    row(malformed, "RR-P6-STRUCTURED-U3-ISD-LIFT")["analysis_context"][
        "equivalence_group"] = "eight ordered support profiles"
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("U3 profiles become an equivalence group",
                               malformed, research))
    malformed = deepcopy(taxonomy)
    row(malformed, "RR-P5-GREENE-SLICES")["coverage"][
        "branch_ids"].append("AFFINE-GOAL-COSET")
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("affine coset is folded into Greene", malformed,
                               research))
    malformed = deepcopy(taxonomy)
    greene_context = row(malformed, "RR-P5-GREENE-SLICES")[
        "analysis_context"]
    greene_context["base_ring"] = "arbitrary base"
    greene_context["characteristic"] = "unrestricted"
    rehash_taxonomy(malformed)
    taxonomy_mutations.append(("binary Greene context becomes generic",
                               malformed, research))
    added_research = research + (
        "\n| `RR-P5-UNTAXONOMIZED-TEST` | New OPEN test row. | None. |\n")
    taxonomy_mutations.append(("new markdown OPEN row lacks taxonomy",
                               deepcopy(taxonomy), added_research))
    for label, fixture, fixture_research in taxonomy_mutations:
        require_rejected(
            lambda fixture=fixture, fixture_research=fixture_research:
                validate_taxonomy_fixture(
                    fixture, registry, plan, reviews, fixture_research,
                    status),
            label=label)
    conflated_plan = plan.replace(
        "Terminal states (independent per attempt row, per contract rule 4)",
        "Terminal states (exactly one, per contract rule 4)").replace(
            "counterexample is inadmissible evidence for constructor THM-NEG",
            "counterexample closes both rows negatively")
    require_rejected(
        lambda: validate_registry_taxonomy(
            taxonomy, registry, conflated_plan, reviews, research, status),
        label="authoritative Plan-5 text conflates V1 terminal states")
    failed_prerequisite_terminal_plan = plan.replace(
        "no\n  correspondence attempt was instantiated or executed",
        "the correspondence attempt receives EXP inconclusive")
    require(failed_prerequisite_terminal_plan != plan,
            "failed-prerequisite plan mutation did not match source text")
    require_rejected(
        lambda: validate_registry_taxonomy(
            taxonomy, registry, failed_prerequisite_terminal_plan, reviews,
            research, status),
        label="failed constructor prerequisite becomes correspondence terminal")
    fake_prerequisite_terminal_research = research.replace(
        "Constructor THM-NEG or EXP inconclusive instantiates no "
        "correspondence attempt; the conditional target remains OPEN and "
        "requires the typed signed prerequisite deferral.",
        "Constructor THM-NEG or EXP inconclusive gives correspondence an "
        "EXP-inconclusive attempt terminal.")
    require(fake_prerequisite_terminal_research != research,
            "failed-prerequisite research mutation did not match source text")
    require_rejected(
        lambda: validate_registry_taxonomy(
            taxonomy, registry, plan, reviews,
            fake_prerequisite_terminal_research, status),
        label="research prose fabricates EXP terminal on failed prerequisite")
    appended_contradiction = research + (
        "\nNormative contradiction: a failed constructor prerequisite gives "
        "the unstarted correspondence target an EXP terminal.\n")
    require_rejected(
        lambda: validate_registry_taxonomy(
            taxonomy, registry, plan, reviews, appended_contradiction, status),
        label="research registry accepts an appended terminal contradiction")
    paraphrased_fake_terminal = research.replace(
        "Constructor THM-NEG or EXP inconclusive instantiates no "
        "correspondence attempt and supplies no correspondence terminal;",
        "After a nonactivating constructor result, record the correspondence "
        "target as experimentally unresolved;")
    require(paraphrased_fake_terminal != research,
            "research paraphrase mutation did not match source text")
    require_rejected(
        lambda: validate_registry_taxonomy(
            taxonomy, registry, plan, reviews, paraphrased_fake_terminal,
            status),
        label="research registry accepts a paraphrased fake EXP terminal")

    malformed = deepcopy(taxonomy)
    deferred = next(item for item in malformed["normative_rows"]
                    if item["deferral"] is not None)
    deferred["deferral"]["reviewer_ids"] = ["P0-MATH-3"]
    rehash_taxonomy(malformed)
    require_rejected(
        lambda: validate_taxonomy_fixture(
            malformed, registry, plan, reviews, research, status),
        label="deferral carries only one reviewer signature")
    malformed = deepcopy(taxonomy)
    malformed["claim_bindings"].pop()
    require_rejected(
        lambda: validate_taxonomy_fixture(
            malformed, registry, plan, reviews, research, status),
        label="live OPEN claim silently loses its taxonomy binding")

    history_mutations: list[tuple[str, dict, dict]] = []
    malformed_history = deepcopy(historical)
    malformed_history["threads"][0]["disposition"] = "RR-NOT-REGISTERED"
    rehash_history(malformed_history)
    history_mutations.append(("historical thread has dangling disposition",
                              malformed_history, taxonomy))
    malformed_history = deepcopy(historical)
    for thread in malformed_history["threads"]:
        if thread["kind"] == "research":
            thread["disposition"] = "RR-P5-EXACT-WORD-DISTANCE-DSTAR"
    rehash_history(malformed_history)
    history_mutations.append(("historical markers are mass-remapped",
                              malformed_history, taxonomy))
    malformed_history = deepcopy(historical)
    malformed_history["threads"][0]["anchor_text"] = ""
    rehash_history(malformed_history)
    history_mutations.append(("historical thread has a blank anchor",
                              malformed_history, taxonomy))
    malformed_history = deepcopy(historical)
    beam = next(item for item in malformed_history["threads"]
                if item["source_file"] == "plan-1.md"
                and item["line_anchor"] == "L144")
    beam["disposition"] = "RR-P5-EXACT-WORD-DISTANCE-DSTAR"
    rehash_history(malformed_history)
    history_mutations.append(("beam-performance thread is mapped to d-star",
                              malformed_history, taxonomy))
    malformed_history = deepcopy(historical)
    dual = next(item for item in malformed_history["threads"]
                if item["source_file"] == "plan-3.md"
                and item["line_anchor"] == "L264")
    dual["disposition"] = "RR-P5-EXACT-WORD-DISTANCE-DSTAR"
    rehash_history(malformed_history)
    history_mutations.append(("dual-shell thread is mapped to d-star",
                              malformed_history, taxonomy))
    for source, anchor, correct_disposition, wrong_disposition, label in (
        ("plan-2.md", "L153", "RR-P5-SIGNED-GRAM-DETERMINANT-GROWTH",
         "RR-P7-TOWER-ASYMPTOTICS",
         "determinant-growth proxy is mapped to tower asymptotics"),
        ("plan-2.md", "L358", "RR-P5-SIGNED-GRAM-DETERMINANT-GROWTH",
         "RR-P7-TOWER-ASYMPTOTICS",
         "signed determinant-growth law is mapped to tower asymptotics"),
        ("theory.md", "L558", "RR-P5-FRAMED-VIRTUAL-SIGNATURE-ESCAPE",
         "RR-P0-SIGNED-GRAM-DESCENT",
         "framed signature escape is mapped to signed-Gram descent"),
    ):
        malformed_history = deepcopy(historical)
        semantic_thread = next(
            item for item in malformed_history["threads"]
            if item["source_file"] == source
            and item["line_anchor"] == anchor
            and item["disposition"] == correct_disposition)
        semantic_thread["disposition"] = wrong_disposition
        rehash_history(malformed_history)
        history_mutations.append((label, malformed_history, taxonomy))
    malformed_history = deepcopy(historical)
    malformed_history["threads"] = [
        item for item in malformed_history["threads"]
        if not (item["source_file"] == "plan-4.md"
                and item["line_anchor"] == "L245"
                and item["disposition"] ==
                "P5-PROJECTIVE-REALIZATION-RIGIDITY")]
    rehash_history(malformed_history)
    history_mutations.append(("realization-rigidity semantic entry is deleted",
                              malformed_history, taxonomy))
    for anchor in ("L572", "L703"):
        malformed_history = deepcopy(historical)
        malformed_history["threads"] = [
            item for item in malformed_history["threads"]
            if not (item["source_file"] == "theory.md"
                    and item["line_anchor"] == anchor
                    and item["disposition"] ==
                    "RR-P7-SYNDROME-TOWER-CENSUS")]
        rehash_history(malformed_history)
        history_mutations.append((
            f"{anchor} loses the syndrome-tower census thread",
            malformed_history, taxonomy))
    malformed_history = deepcopy(historical)
    closure = next(item for item in malformed_history["threads"]
                   if item["kind"] == "closure_provenance")
    closure["source_file"] = "plan-4.md"
    closure["line_anchor"] = "L10"
    closure["anchor_text"] = (ROOT / "plan-4.md").read_text(
        encoding="utf-8").splitlines()[9].strip()
    rehash_history(malformed_history)
    history_mutations.append(("closure provenance uses an arbitrary anchor",
                              malformed_history, taxonomy))
    malformed_history = deepcopy(historical)
    malformed_history["policy_exclusions"].pop()
    rehash_history(malformed_history)
    history_mutations.append(("policy exclusion is silently deleted",
                              malformed_history, taxonomy))
    for label, fixture_history, fixture_taxonomy in history_mutations:
        require_rejected(
            lambda fixture_history=fixture_history,
                   fixture_taxonomy=fixture_taxonomy:
                validate_historical_threads(
                    fixture_history, registry, fixture_taxonomy,
                    disposition_ids),
            label=label)
    malformed_taxonomy = deepcopy(taxonomy)
    linked = next(item for item in malformed_taxonomy["normative_rows"]
                  if item["thread_ids"])
    linked["thread_ids"].pop()
    require_rejected(
        lambda: validate_historical_threads(
            historical, registry, malformed_taxonomy, disposition_ids),
        label="taxonomy loses an inverse historical backlink")
    changed_source = (ROOT / "plan-1.md").read_text(encoding="utf-8") + \
        "\n**OPEN** unregistered semantic history mutation.\n"
    require_rejected(
        lambda: validate_historical_threads(
            historical, registry, taxonomy, disposition_ids,
            source_overrides={"plan-1.md": changed_source}),
        label="new historical OPEN marker lacks a disposition/exclusion")

    bad_status = deepcopy(status)
    phase0_fixture = next(item for item in bad_status["deliverables"]
                          if item["id"] == "P5A-REGISTRY")
    phase0_fixture["state"] = "in_progress"
    phase0_fixture["evidence"] = []
    phase0_fixture["review_ids"] = []
    next(item for item in bad_status["deliverables"]
         if item["id"] == "P5A-SYMMETRY")["state"] = "in_progress"
    phase1_fixture = next(item for item in bad_status["deliverables"]
                          if item["id"] == "P5A-SYMMETRY")
    phase1_fixture["evidence"] = []
    phase1_fixture["review_ids"] = []
    require_rejected(
        lambda: validate_status(
            bad_status, check_files=False, review_data=reviews),
        label="Phase 1 starts while Plan-5 Phase 0 remains in progress")
    for field, value in (
        ("artifacts", ["plan-5.md"]),
        ("evidence", ["evidence/phase-0.json"]),
        ("review_ids", ["P0-MATH-3"]),
        ("waiver", {
            "type": "retirement", "target_row": "RR-P0-CENSUS-VALID",
            "phase": 1, "deliverable_id": "P5A-SYMMETRY",
            "rationale": "Hostile pending-phase fixture.",
            "changed_artifacts": ["registry_taxonomy.json"],
            "reviewer_ids": ["P0-MATH-3", "P0-ENG-3"],
        }),
    ):
        disguised_status = deepcopy(status)
        pending_row = next(
            item for item in disguised_status["deliverables"]
            if item["id"] == "P5A-SYMMETRY")
        pending_row["state"] = "pending"
        pending_row["artifacts"] = []
        pending_row["evidence"] = []
        pending_row["review_ids"] = []
        pending_row["waiver"] = None
        pending_row[field] = value
        require_rejected(
            lambda disguised_status=disguised_status: validate_status(
                disguised_status, check_files=False, review_data=reviews),
            label=f"pending Plan-5 phase carries disguised {field}")

    retirement_reviews = retirement_review_fixture(reviews)
    retirement_status = valid_retirement_status(status)
    validate_status(
        retirement_status, check_files=False, review_data=retirement_reviews)
    validate_retirement_records(
        registry, retirement_status, taxonomy, retirement_reviews)
    pending_retirement_reviews = deepcopy(reviews)
    pending_retirement_reviews["reviews"].extend(({
        "id": "P5A-P6-PENDING-RETIRE-MATH", "phase": 6,
        "role": "mathematics_scope", "reviewer": "/root/p5a_pending_math",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-CLASSIFICATION-ASSEMBLIES"],
        "findings": [], "closes": [],
    }, {
        "id": "P5A-P6-PENDING-RETIRE-ENG", "phase": 6,
        "role": "engineering", "reviewer": "/root/p5a_pending_eng",
        "outcome": "clear",
        "counts": {"blockers": 0, "majors": 0, "minors": 0},
        "reviewed_deliverables": ["P5A-CLASSIFICATION-ASSEMBLIES"],
        "findings": [], "closes": [],
    }))
    pending_retirement_status = deepcopy(status)
    pending_retirement_row = next(
        item for item in pending_retirement_status["deliverables"]
        if item["id"] == "P5A-CLASSIFICATION-ASSEMBLIES")
    pending_retirement_row["state"] = "pending"
    pending_retirement_row["waiver"] = {
        "type": "retirement",
        "target_row": "RR-P6-STRUCTURED-U3-ISD-LIFT",
        "phase": 6,
        "deliverable_id": "P5A-CLASSIFICATION-ASSEMBLIES",
        "rationale": "Hostile signed retirement against a future phase.",
        "changed_artifacts": ["registry_taxonomy.json"],
        "reviewer_ids": [
            "P5A-P6-PENDING-RETIRE-MATH", "P5A-P6-PENDING-RETIRE-ENG"],
    }
    require_rejected(
        lambda: validate_retirement_records(
            registry, pending_retirement_status, taxonomy,
            pending_retirement_reviews),
        label="signed retirement binds a pending future Plan-5 phase")
    malformed_retirement = deepcopy(retirement_status)
    retirement_waiver = next(
        item for item in malformed_retirement["deliverables"]
        if item["id"] == "P5A-REGISTRY")["waiver"]
    retirement_waiver["reviewer_ids"].pop()
    require_rejected(
        lambda: validate_retirement_records(
            registry, malformed_retirement, taxonomy, retirement_reviews),
        label="retirement lacks one independent reviewer")
    malformed_retirement = deepcopy(retirement_status)
    retirement_waiver = next(
        item for item in malformed_retirement["deliverables"]
        if item["id"] == "P5A-REGISTRY")["waiver"]
    retirement_waiver["reviewer_ids"][1] = "P5A-FAKE-REVIEW"
    require_rejected(
        lambda: validate_retirement_records(
            registry, malformed_retirement, taxonomy, retirement_reviews),
        label="retirement cites a fabricated reviewer")
    malformed_retirement = deepcopy(retirement_status)
    retirement_waiver = next(
        item for item in malformed_retirement["deliverables"]
        if item["id"] == "P5A-REGISTRY")["waiver"]
    retirement_waiver["phase"] = 5
    require_rejected(
        lambda: validate_retirement_records(
            registry, malformed_retirement, taxonomy, retirement_reviews),
        label="retirement carries the wrong actual phase")
    malformed_retirement = deepcopy(retirement_status)
    retirement_waiver = next(
        item for item in malformed_retirement["deliverables"]
        if item["id"] == "P5A-REGISTRY")["waiver"]
    retirement_waiver["deliverable_id"] = "P5A-DIAGRAM-MATROID"
    retirement_waiver["phase"] = 5
    require_rejected(
        lambda: validate_retirement_records(
            registry, malformed_retirement, taxonomy, retirement_reviews),
        label="retirement is bound to the wrong deliverable")
    malformed_retirement = deepcopy(retirement_status)
    retirement_waiver = next(
        item for item in malformed_retirement["deliverables"]
        if item["id"] == "P5A-REGISTRY")["waiver"]
    retirement_waiver["changed_artifacts"] = ["no-such-retirement-artifact.md"]
    require_rejected(
        lambda: validate_retirement_records(
            registry, malformed_retirement, taxonomy, retirement_reviews),
        label="retirement cites a nonexistent changed artifact")
    malformed_retirement = deepcopy(retirement_status)
    retirement_waiver = next(
        item for item in malformed_retirement["deliverables"]
        if item["id"] == "P5A-REGISTRY")["waiver"]
    retirement_waiver["target_row"] = "RR-P6-RANK23-LANDSCAPE"
    require_rejected(
        lambda: validate_retirement_records(
            registry, malformed_retirement, taxonomy, retirement_reviews),
        label="retirement conflicts with a live deferral")

    require_rejected(
        lambda: validate_cited_review_ids(
            reviews, plan.replace("P5-R3", "P5-RX"),
            research.replace("P5-R3", "P5-RX")),
        label="cited Plan-5 source-review ID no longer resolves")

    print(f"registry taxonomy: PASS ({len(taxonomy['normative_rows'])} typed rows; "
          f"{len(taxonomy['research_open_ids'])} research OPEN rows)")
    print(f"historical semantic lint: PASS "
          f"({len(historical['threads'])} threads; "
          f"{len(historical['policy_exclusions'])} policy exclusions)")
    if pending:
        print("deferral reviewer sign-off: PENDING "
              f"({len(pending)} rationales; P5A-REGISTRY remains in_progress)")
    else:
        print("deferral reviewer sign-off: PASS")
    print("P5 PHASE 0 CHECKS PASS")


if __name__ == "__main__":
    main()
