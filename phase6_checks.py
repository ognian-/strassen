#!/usr/bin/env python3
"""Optimization-safe gates for the pinned external ``n=3`` corpus phase.

The default gate is strictly offline.  It validates the closed provenance
manifest, cache failure modes, schemas, bounded report contracts, and the
absence of redistributed coefficient fixtures.  Supplying an absolute
``--external-cache`` runs the exact four-scheme experiment; with
``--require-complete-corpus``, a missing cache object is a hard failure.
"""

from __future__ import annotations

import argparse
import ast
from contextlib import contextmanager
from copy import copy, deepcopy
import json
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
from unittest.mock import patch

from brent import (
    check_brent,
    matrix_multiplication_target,
    mutate_factor_coefficient,
    naive_decomposition,
)
from exact_linalg import Q, Z
from equivalence import FactorSymmetryWitness
import n3_corpus as corpus
import n3_experiment as n3_experiment
import n3_sparse_tangent as sparse_tangent
from n3_experiment import (
    EXPECTED_SEVEN_SLOT_RESTRICTIONS,
    GF2,
    GF2SieveFingerprint,
    MAX_FACTOR_RANK_QUERIES,
    N3ExperimentError,
    OrderedReorientationCoverage,
    PINNED_ENTRY_ORDER,
    REPORT_SECTION_ORDER,
    CoordinateRestrictionRecord,
    bounded_factor_matroid_report,
    build_n3_corpus_report,
    coordinate_m2_restriction_report,
    gf2_sieve_fingerprint,
    projective_chart_fingerprint,
)
from scheme_io import parse_published_expression
from tensor_scheme import (
    AnalysisContext,
    Decomposition,
    MatrixFormat,
    RankOneTerm,
    TensorSpace,
)
from verification import VerificationError, require, require_rejected


ROOT = Path(__file__).resolve().parent
MANIFEST_PATH = ROOT / "data" / "n3" / "manifest.json"
FORMAT_333 = MatrixFormat(3, 3, 3)
TARGET_Z = matrix_multiplication_target(FORMAT_333, Z)

EXPECTED_ENTRIES = {
    "courtois-bard-hulme": {
        "sha256": "6a1445b377c9e8ccd2c393972162204d1cb48cafe237749f8e777394fffb695e",
        "content_length": 997,
        "etag": "\"3e5-5ac2b0e893ec0\"",
        "expansion_weight": 263,
        "seven": 1,
        "modular_rank": 539,
        "modular_nullity": 82,
        "modular_quotient": 12,
        "jacobian_nnz": 3294,
    },
    "laderman": {
        "sha256": "6ef8c30ae29570e24435aeb7e268dff8263f63eedd75a5234e5db78b7429e6e1",
        "content_length": 933,
        "etag": "\"3a5-5ac2b0e893ec0\"",
        "expansion_weight": 219,
        "seven": 4,
        "rational_rank": 545,
        "rational_nullity": 76,
        "rational_quotient": 6,
        "jacobian_nnz": 2781,
    },
    "oh-kim-moon": {
        "sha256": "dc553d6a57a7c1df78489410a9512a9e08065576884ef86e113cdddff92ff87b",
        "content_length": 1128,
        "etag": "\"468-5ac2b0e893ec0\"",
        "expansion_weight": 403,
        "seven": 1,
        "modular_rank": 536,
        "modular_nullity": 85,
        "modular_quotient": 15,
        "jacobian_nnz": 4239,
    },
    "smirnov": {
        "sha256": "9d17465cc4b804c4d3de505b69323f82795a1a3615aa1f929fd1e7698d01ac54",
        "content_length": 840,
        "etag": "\"348-5ac2b0e893ec0\"",
        "expansion_weight": 163,
        "seven": 4,
        "modular_rank": 534,
        "modular_nullity": 87,
        "modular_quotient": 17,
        "jacobian_nnz": 2421,
    },
}


class _HostileString(str):
    def __eq__(self, other: object) -> bool:
        return True

    def __ne__(self, other: object) -> bool:
        return False

    __hash__ = str.__hash__


def require_equal(actual: object, expected: object, label: str) -> None:
    require(actual == expected, f"{label}: got {actual!r}, expected {expected!r}")


def _entry_id(entry: object) -> str:
    require(type(entry) is corpus.N3CorpusEntry,
            "manifest entry is not the exact corpus-entry type")
    require(type(entry.entry_id) is str and bool(entry.entry_id),
            "manifest entry lacks an exact ID")
    return entry.entry_id


def _entry_digest(entry: object) -> str:
    require(type(entry) is corpus.N3CorpusEntry,
            "manifest entry is not the exact corpus-entry type")
    require(type(entry.sha256) is str and len(entry.sha256) == 64,
            "manifest entry lacks an exact SHA-256")
    return entry.sha256


def _manifest_entries(manifest: object) -> tuple[object, ...]:
    require(type(manifest) is corpus.N3CorpusManifest,
            "manifest is not the exact corpus-manifest type")
    entries = manifest.entries
    require(type(entries) is tuple, "manifest entries are not a canonical tuple")
    require_equal(len(entries), 4, "manifest corpus size")
    return entries


def _write_temp_manifest(directory: Path, value: object, name: str) -> Path:
    path = directory / name
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    return path


def check_closed_manifest() -> object:
    raw = MANIFEST_PATH.read_bytes()
    require(len(raw) < 65_536, "n=3 manifest exceeds its hard byte ceiling")
    data = json.loads(raw)
    require(type(data) is dict, "n=3 manifest is not an exact object")
    require_equal(
        set(data),
        {"schema_version", "kind", "corpus_id", "catalogue", "format",
         "cache_policy", "entries"},
        "manifest top-level keys",
    )
    require_equal(data["schema_version"], 1, "manifest schema version")
    require_equal(data["kind"], "pinned_n3_integer_scheme_corpus", "manifest kind")
    require_equal(data["corpus_id"], "jku-classic-rank23-2026-08-07",
                  "manifest corpus ID")
    format_data = data["format"]
    require(type(format_data) is dict, "manifest format is not an object")
    require_equal(format_data["format_id"], "jku_exp_trace_abc_v1",
                  "manifest source format")
    require_equal(format_data["term_count"], 23, "manifest term count")
    require_equal(format_data["brent_equation_count"], 729,
                  "manifest Brent count")
    require_equal(format_data["third_factor_transform"],
                  "W_internal[i,k]=C_source[k,i] (mandatory transpose)",
                  "manifest source-to-internal convention")
    require_equal(data["cache_policy"]["network_access"], "explicit_fetch_only",
                  "manifest network policy")
    require_equal(data["cache_policy"]["repository_coefficient_fixtures"],
                  "forbidden", "manifest redistribution policy")
    entries = data["entries"]
    require(type(entries) is list, "manifest entry table is not an array")
    require_equal(tuple(entry["id"] for entry in entries), PINNED_ENTRY_ORDER,
                  "manifest entry order")
    for entry in entries:
        expected = EXPECTED_ENTRIES[entry["id"]]
        for field in ("sha256", "content_length", "etag", "expansion_weight"):
            require_equal(entry[field], expected[field],
                          f"{entry['id']} manifest {field}")
        require_equal(entry["last_modified"],
                      "Thu, 06 Aug 2020 01:03:31 GMT",
                      f"{entry['id']} Last-Modified")
        require_equal(entry["source_ring"], "Z", f"{entry['id']} source ring")
        require_equal(entry["term_count"], 23, f"{entry['id']} term count")
        require_equal(entry["coefficient_set"], [-1, 0, 1],
                      f"{entry['id']} coefficient set")
        require_equal(entry["license_status"], "unknown",
                      f"{entry['id']} license status")
        require_equal(entry["redistribution_permission"], "not_found",
                      f"{entry['id']} redistribution status")
        require(entry["local_fixture"] is None,
                f"{entry['id']} unexpectedly embeds a local coefficient fixture")
        require(entry["source_url"].startswith(
            "http://www.algebra.uni-linz.ac.at/research/matrix-multiplication/"
        ), f"{entry['id']} source URL left the pinned origin")
        require(type(entry["citation"]) is dict and entry["citation"]["year"] > 1900,
                f"{entry['id']} original-paper citation is malformed")

    manifest = corpus.load_n3_manifest(MANIFEST_PATH)
    require_equal(manifest.to_data(), data, "typed manifest serialization")
    parsed_entries = _manifest_entries(manifest)
    require_equal(tuple(_entry_id(entry) for entry in parsed_entries),
                  PINNED_ENTRY_ORDER, "typed manifest entry order")
    for entry in parsed_entries:
        require_equal(_entry_digest(entry), EXPECTED_ENTRIES[_entry_id(entry)]["sha256"],
                      f"{_entry_id(entry)} typed manifest digest")

    for mutator, label in (
        (lambda item: item["entries"][0].__setitem__("sha256", "0" * 64),
         "source digest mutation"),
        (lambda item: item["entries"][0].__setitem__("content_length", 998),
         "source length mutation"),
        (lambda item: item["entries"][0].__setitem__("source_url",
                                                      "http://example.invalid/a.exp"),
         "source origin mutation"),
        (lambda item: item["format"].__setitem__("third_factor_transform", "identity"),
         "third-factor convention mutation"),
        (lambda item: item["entries"][0].__setitem__("license_status", "MIT"),
         "unsupported license claim"),
        (lambda item: item.__setitem__("extra", True), "extra manifest key"),
    ):
        mutated = deepcopy(data)
        mutator(mutated)
        require_rejected(
            lambda mutated=mutated: corpus.validate_n3_manifest(mutated),
            label=label,
            error=corpus.N3ManifestError,
        )
    reversed_entries = deepcopy(data)
    reversed_entries["entries"].reverse()
    require_rejected(
        lambda: corpus.validate_n3_manifest(reversed_entries),
        label="manifest entry reorder",
        error=corpus.N3ManifestError,
    )

    with TemporaryDirectory(prefix="phase6-manifest-") as temp_name:
        temp = Path(temp_name)
        duplicate = raw.decode("ascii").replace(
            '"schema_version": 1,',
            '"schema_version": 1,\n  "schema_version": 1,',
            1,
        )
        duplicate_path = temp / "duplicate.json"
        duplicate_path.write_text(duplicate, encoding="ascii")
        require_rejected(
            lambda: corpus.load_n3_manifest(duplicate_path),
            label="duplicate manifest key",
            error=corpus.N3ManifestError,
        )
        malformed_path = _write_temp_manifest(temp, {"schema_version": 1},
                                               "malformed.json")
        require_rejected(
            lambda: corpus.load_n3_manifest(malformed_path),
            label="truncated manifest schema",
            error=corpus.N3ManifestError,
        )
    return manifest


def check_offline_cache_contract(manifest: object) -> None:
    entries = _manifest_entries(manifest)

    def forbid_network(*args: object, **kwargs: object) -> object:
        raise VerificationError("an offline Phase-6 path attempted network access")

    with TemporaryDirectory(prefix="phase6-cache-") as temp_name:
        cache = Path(temp_name).resolve()
        with patch.object(socket, "create_connection", side_effect=forbid_network):
            for entry in entries:
                entry_id = _entry_id(entry)
                require_rejected(
                    lambda entry_id=entry_id: corpus.resolve_cached_scheme(
                        entry_id, cache, manifest_path=MANIFEST_PATH
                    ),
                    label=f"missing optional cache object {entry_id}",
                    error=corpus.N3CacheMissingError,
                )
                require_rejected(
                    lambda entry_id=entry_id: corpus.import_cached_scheme(
                        entry_id, cache, manifest_path=MANIFEST_PATH
                    ),
                    label=f"missing optional imported scheme {entry_id}",
                    error=corpus.N3CacheMissingError,
                )

            first = entries[0]
            corrupt_path = cache / f"{_entry_digest(first)}.exp"
            corrupt_path.write_bytes(b"not the pinned scheme\n")
            require_rejected(
                lambda: corpus.resolve_cached_scheme(
                    _entry_id(first), cache, manifest_path=MANIFEST_PATH
                ),
                label="present corrupt cache object",
                error=corpus.N3CacheCorruptError,
            )


def check_static_safety_and_local_nonclaims() -> None:
    phase6_sources = (
        ROOT / "n3_corpus.py",
        ROOT / "n3_sparse_tangent.py",
        ROOT / "n3_experiment.py",
        ROOT / "phase6_checks.py",
    )
    for path in phase6_sources:
        require(path.is_file(), f"Phase-6 source is missing: {path.name}")
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        require(not any(isinstance(node, ast.Assert) for node in ast.walk(tree)),
                f"{path.name} uses correctness assert")
    experiment_tree = ast.parse(
        (ROOT / "n3_experiment.py").read_text(encoding="utf-8")
    )
    forbidden_imports = {"urllib", "requests", "httpx", "socket"}
    for node in ast.walk(experiment_tree):
        if isinstance(node, ast.Import):
            require(not any(alias.name.split(".")[0] in forbidden_imports
                            for alias in node.names),
                    "n3_experiment imports a network module")
        elif isinstance(node, ast.ImportFrom) and node.module is not None:
            require(node.module.split(".")[0] not in forbidden_imports,
                    "n3_experiment imports a network module")

    data_files = tuple(path for path in (ROOT / "data" / "n3").rglob("*")
                       if path.is_file())
    require_equal(data_files, (MANIFEST_PATH,),
                  "repository n=3 data files (raw/normalized fixtures forbidden)")

    coverage = OrderedReorientationCoverage("Q")
    coverage_data = coverage.to_data()
    require(coverage_data["available"] is False
            and coverage_data["complete_circuit_enumeration"] is False,
            "ordered-circuit cap was promoted to complete data")
    require_rejected(
        lambda: OrderedReorientationCoverage("Q", available=True),
        label="complete oriented circuits on ground size 23",
        error=N3ExperimentError,
    )
    forged_coverage = copy(coverage)
    object.__setattr__(forged_coverage, "ground_size", 22)
    require_rejected(
        forged_coverage.to_data,
        label="copied ordered-reorientation coverage with mutated ground size",
        error=N3ExperimentError,
    )
    restriction = CoordinateRestrictionRecord((0, 1), (0, 2), (1, 2), 7, True)
    restriction_data = restriction.to_data()
    require(restriction_data["seven_slot_coordinate_restriction"] is True,
            "coordinate restriction record lost its precise predicate")
    require_rejected(
        lambda: CoordinateRestrictionRecord((0, 0), (0, 2), (1, 2), 7, True),
        label="duplicate coordinate restriction indices",
        error=N3ExperimentError,
    )
    forged_restriction = copy(restriction)
    object.__setattr__(forged_restriction, "canonical_target_verified", 1)
    require_rejected(
        forged_restriction.to_data,
        label="copied coordinate restriction with non-Boolean verification flag",
        error=N3ExperimentError,
    )
    require_equal(MAX_FACTOR_RANK_QUERIES, 6147, "bounded factor-rank query count")
    require_equal(EXPECTED_SEVEN_SLOT_RESTRICTIONS,
                  {entry_id: data["seven"] for entry_id, data
                   in EXPECTED_ENTRIES.items()},
                  "registered coordinate-restriction counts")

    naive = naive_decomposition(FORMAT_333, Z)
    require_equal(naive.slot_count, 27, "synthetic n=3 negative slot count")
    require_rejected(
        lambda: gf2_sieve_fingerprint(naive),
        label="non-pinned 27-slot source admitted to corpus sieve",
        error=N3ExperimentError,
    )
    require_rejected(
        lambda: gf2_sieve_fingerprint(naive.base_change(GF2)),
        label="GF(2)-only source promoted without integral parent",
        error=N3ExperimentError,
    )


def _context_from_section(section: dict[str, object], label: str) -> AnalysisContext:
    raw = section.get("analysis_context")
    require(type(raw) is dict, f"{label} omitted a strict analysis context")
    require_equal(set(raw), set(AnalysisContext._KEYS), f"{label} context keys")
    context = AnalysisContext.from_json(raw)
    require_equal(context.to_json(), raw, f"{label} context round trip")
    return context


def _tangent_numbers(data: dict[str, object]) -> tuple[int, int, int, int, int]:
    """Read the stable semantic tangent fields across serializer nesting."""

    sources = [data]
    for key in ("jacobian", "rank_certificate", "action", "summary"):
        value = data.get(key)
        if type(value) is dict:
            sources.append(value)

    def find(*keys: str) -> int:
        for source in sources:
            for key in keys:
                value = source.get(key)
                if type(value) is int:
                    return value
        raise VerificationError(f"tangent report omitted semantic fields {keys!r}")

    rank = find(
        "jacobian_rank", "jacobian_rank_in_named_field", "rank", "coefficient_rank"
    )
    nullity = find(
        "jacobian_nullity", "jacobian_nullity_in_named_field", "nullity"
    )
    action_rank = find(
        "orbit_tangent_rank", "orbit_tangent_rank_in_named_field", "action_rank"
    )
    stabilizer = find(
        "stabilizer_Lie_dimension",
        "stabilizer_Lie_dimension_in_named_field",
        "stabilizer_dimension",
    )
    quotient = find(
        "first_order_quotient_dimension",
        "first_order_quotient_dimension_in_named_field",
        "quotient_dimension",
    )
    return rank, nullity, action_rank, stabilizer, quotient


class _PinnedStubResponse:
    def __init__(
        self,
        entry: corpus.N3CorpusEntry,
        payload: bytes,
        *,
        status: int = 200,
        final_url: str | None = None,
        header_overrides: dict[str, str] | None = None,
    ) -> None:
        self.status = status
        self._final_url = entry.source_url if final_url is None else final_url
        self.headers = {
            "ETag": entry.etag,
            "Last-Modified": entry.last_modified,
            "Content-Length": str(entry.content_length),
            "Content-Encoding": "identity",
        }
        if header_overrides is not None:
            self.headers.update(header_overrides)
        self._payload = payload
        self._offset = 0
        self.closed = False

    def geturl(self) -> str:
        return self._final_url

    def read(self, requested_bytes: int) -> bytes:
        require(type(requested_bytes) is int and 0 < requested_bytes <= 1024,
                "fetcher made an unbounded stub read")
        start = self._offset
        self._offset = min(len(self._payload), start + requested_bytes)
        return self._payload[start:self._offset]

    def close(self) -> None:
        self.closed = True


def check_deterministic_fetch_contract(
    cache: Path,
    entries: dict[str, object],
    fetch_scheme: object = corpus.fetch_scheme,
) -> None:
    entry = entries[PINNED_ENTRY_ORDER[0]]
    require(type(entry) is corpus.N3CorpusEntry,
            "fetch-stub test requires the exact entry record")
    payload = corpus.resolve_cached_scheme(
        entry.entry_id, cache, manifest_path=MANIFEST_PATH
    ).read_bytes()

    def forbid_network(*args: object, **kwargs: object) -> object:
        raise VerificationError("stubbed explicit fetch attempted a real network connection")

    response = _PinnedStubResponse(entry, payload)

    def opener(request: object) -> _PinnedStubResponse:
        require(request.full_url == entry.source_url, "fetch request URL changed")
        require(request.get_method() == "GET", "fetch request method changed")
        require(request.get_header("Accept-encoding") == "identity",
                "fetch request omitted identity encoding")
        return response

    with TemporaryDirectory(prefix="phase6-fetch-success-") as temp_name:
        with patch.object(socket, "create_connection", side_effect=forbid_network):
            installed = fetch_scheme(
                entry.entry_id,
                Path(temp_name),
                manifest_path=MANIFEST_PATH,
                opener=opener,
            )
        require_equal(installed.read_bytes(), payload, "stub-fetched cache bytes")
        require(response.closed, "successful stub response was not closed")

    for response_factory, label in (
        (
            lambda: _PinnedStubResponse(
                entry,
                bytes((payload[0] ^ 1,)) + payload[1:],
            ),
            "same-length one-byte fetch-body corruption",
        ),
        (
            lambda: _PinnedStubResponse(
                entry, payload, header_overrides={"ETag": '"changed"'}
            ),
            "changed fetch ETag",
        ),
        (
            lambda: _PinnedStubResponse(
                entry,
                payload,
                header_overrides={"Last-Modified": "Thu, 01 Jan 1970 00:00:00 GMT"},
            ),
            "changed fetch Last-Modified",
        ),
        (
            lambda: _PinnedStubResponse(
                entry,
                payload,
                header_overrides={"Content-Length": str(entry.content_length + 1)},
            ),
            "changed fetch Content-Length",
        ),
        (
            lambda: _PinnedStubResponse(
                entry, payload, final_url="http://example.invalid/redirect.exp"
            ),
            "redirected fetch URL",
        ),
        (
            lambda: _PinnedStubResponse(
                entry, payload, header_overrides={"Content-Encoding": "gzip"}
            ),
            "compressed fetch payload",
        ),
        (lambda: _PinnedStubResponse(entry, payload, status=206),
         "non-200 fetch status"),
    ):
        with TemporaryDirectory(prefix="phase6-fetch-negative-") as temp_name:
            candidate = response_factory()
            with patch.object(socket, "create_connection", side_effect=forbid_network):
                require_rejected(
                    lambda candidate=candidate, temp_name=temp_name: fetch_scheme(
                        entry.entry_id,
                        Path(temp_name),
                        manifest_path=MANIFEST_PATH,
                        opener=lambda request: candidate,
                    ),
                    label=label,
                    error=corpus.N3FetchError,
                )
            require(candidate.closed, f"{label} response was not closed")
            require(not any(Path(temp_name).iterdir()),
                    f"{label} installed an unverified cache object")


@contextmanager
def _offline_network_guard():
    def forbid_network(*args: object, **kwargs: object) -> object:
        raise VerificationError("cached Phase-6 analysis attempted network access")

    with (
        patch.object(socket, "create_connection", side_effect=forbid_network),
        patch.object(socket, "socket", side_effect=forbid_network),
        patch.object(corpus, "fetch_scheme", side_effect=forbid_network),
        patch.object(corpus, "fetch_corpus", side_effect=forbid_network),
    ):
        yield


def _check_external_corpus_body(cache: Path, *, require_complete: bool) -> None:
    require(cache.is_absolute(), "external cache path must be absolute")
    imported = []
    missing = []
    manifest = corpus.load_n3_manifest(MANIFEST_PATH)
    entries = {_entry_id(entry): entry for entry in _manifest_entries(manifest)}
    for entry_id in PINNED_ENTRY_ORDER:
        try:
            imported.append(corpus.import_cached_scheme(
                entry_id, cache, manifest_path=MANIFEST_PATH
            ))
        except corpus.N3CacheMissingError:
            missing.append(entry_id)
    if missing:
        require(not require_complete,
                f"required external fixtures are missing: {', '.join(missing)}")
        print("external fixtures: OPTIONAL MISSING (" + ", ".join(missing) + ")")
        return

    check_deterministic_fetch_contract(cache, entries)

    with TemporaryDirectory() as directory:
        copied_manifest_path = _write_temp_manifest(
            Path(directory),
            json.loads(MANIFEST_PATH.read_text(encoding="utf-8")),
            "copied-manifest.json",
        )
        require_rejected(
            lambda: build_n3_corpus_report(
                [imported[0]],
                cache_dir=cache,
                manifest_path=copied_manifest_path,
            ),
            label="pinned report authorized by a caller-selected manifest copy",
            error=N3ExperimentError,
        )

    require_rejected(
        lambda: build_n3_corpus_report(
            [imported[0], imported[0]],
            cache_dir=cache,
            manifest_path=MANIFEST_PATH,
        ),
        label="duplicate pinned corpus entry",
        error=N3ExperimentError,
    )
    require_rejected(
        lambda: build_n3_corpus_report(
            list(reversed(imported)),
            cache_dir=cache,
            manifest_path=MANIFEST_PATH,
        ),
        label="reordered pinned corpus",
        error=N3ExperimentError,
    )
    corpus_report = build_n3_corpus_report(
        imported,
        cache_dir=cache,
        manifest_path=MANIFEST_PATH,
    )
    reports = corpus_report["reports"]
    require(type(reports) is list and len(reports) == 4,
            "full corpus report omitted per-scheme reports")
    cross_summary = corpus_report["cross_corpus_summary"]
    require(type(cross_summary) is dict,
            "full corpus report omitted its bounded cross-corpus summary")
    summary_rows = cross_summary["per_entry_table"]
    require(type(summary_rows) is list and len(summary_rows) == 4,
            "cross-corpus summary table has the wrong shape")
    require_equal(tuple(row["entry_id"] for row in summary_rows),
                  PINNED_ENTRY_ORDER, "cross-corpus summary order")
    for row in summary_rows:
        entry_id = row["entry_id"]
        expected = EXPECTED_ENTRIES[entry_id]
        require_equal(row["bounded_simultaneous_subset_count"], 2048,
                      f"{entry_id} summary bounded subset count")
        require(type(row["bounded_factor_profile_sha256_in_declared_color_order"])
                is str
                and len(row[
                    "bounded_factor_profile_sha256_in_declared_color_order"
                ]) == 64,
                f"{entry_id} summary factor-profile digest is malformed")
        require_equal(
            row["seven_slot_coordinate_restriction_count"],
            expected["seven"],
            f"{entry_id} summary restriction count",
        )
        if entry_id == "laderman":
            require_equal(row["tangent_coefficient_field"], "Q",
                          "Laderman summary tangent field")
            require_equal(
                tuple(row[
                    "tangent_tuple_rank_nullity_action_stabilizer_quotient"
                ]),
                (545, 76, 70, 3, 6),
                "Laderman summary tangent tuple",
            )
        else:
            require_equal(row["tangent_coefficient_field"], "GF(1000003)",
                          f"{entry_id} summary tangent field")
            require_equal(
                tuple(row[
                    "tangent_tuple_rank_nullity_action_stabilizer_quotient"
                ]),
                (
                    expected["modular_rank"],
                    expected["modular_nullity"],
                    70,
                    3,
                    expected["modular_quotient"],
                ),
                f"{entry_id} summary tangent tuple",
            )
    require_equal(len(cross_summary["pairwise_GF2_sieve_comparisons"]), 6,
                  "cross-corpus pairwise sieve coverage")
    for comparison in cross_summary["pairwise_GF2_sieve_comparisons"]:
        require(comparison["conclusion"] in {
            "inconclusive_collision", "GF(2)-scoped_obstruction_only"
        }, "cross-corpus sieve comparison has an overstrong conclusion")
        require(comparison["rational_equivalence_conclusion"] == "OPEN"
                and comparison["rational_inequivalence_conclusion"] == "OPEN",
                "cross-corpus sieve comparison made a rational conclusion")
    require(cross_summary["cross_field_tangent_comparison_permitted"] is False
            and cross_summary["GF2_difference_is_rational_inequivalence"] is False
            and cross_summary["GF2_collision_is_rational_equivalence"] is False,
            "cross-corpus summary escaped its field/nonclaim scope")
    for entry_id, imported_scheme, report in zip(
        PINNED_ENTRY_ORDER, imported, reports
    ):
        require(type(imported_scheme) is corpus.ImportedN3Scheme,
                f"{entry_id} import is not the exact corpus record")
        decomposition = imported_scheme.decomposition
        require(type(decomposition) is Decomposition,
                f"{entry_id} imported decomposition is not canonical")
        require_equal(decomposition.space.ring, Z, f"{entry_id} source ring")
        require_equal(decomposition.slot_count, 23, f"{entry_id} slot count")
        check = check_brent(decomposition, TARGET_Z)
        require(check.valid and not check.failing_coordinates,
                f"{entry_id} failed the 729 integral Brent equations")
        require_equal(decomposition.space.coordinate_count, 729,
                      f"{entry_id} Brent coordinate count")

        cached_path = corpus.resolve_cached_scheme(
            entry_id, cache, manifest_path=MANIFEST_PATH
        )
        raw = cached_path.read_bytes()
        require_equal(len(raw), EXPECTED_ENTRIES[entry_id]["content_length"],
                      f"{entry_id} cached byte length")
        untransposed = parse_published_expression(raw, FORMAT_333, ring=Z)
        untransposed_check = check_brent(untransposed, TARGET_Z)
        require_equal(len(untransposed_check.failing_coordinates), 36,
                      f"{entry_id} mandatory third-factor transpose negative")

        term_index = 0
        factor_index = 0
        coefficient_index = next(
            index for index, value in enumerate(
                decomposition.terms[term_index].factors[factor_index]
            ) if value != 0
        )
        mutated = mutate_factor_coefficient(
            decomposition, term_index, factor_index, coefficient_index, 1
        )
        require(not check_brent(mutated, TARGET_Z).valid,
                f"{entry_id} one-coefficient corruption passed Brent")

        rational = corpus.base_change_scheme(imported_scheme, Q)
        reduced = corpus.base_change_scheme(imported_scheme, GF2)
        require(type(rational) is corpus.BaseChangedN3Scheme
                and type(reduced) is corpus.BaseChangedN3Scheme,
                f"{entry_id} base-change records are not exact")
        require_equal(rational.decomposition.space.ring, Q,
                      f"{entry_id} integral-to-Q base change")
        require_equal(reduced.decomposition.space.ring, GF2,
                      f"{entry_id} integral-to-GF2 base change")
        require_rejected(
            lambda reduced=reduced: corpus.base_change_scheme(reduced, Q),
            label=f"{entry_id} GF2-to-Q without integral parent",
            error=corpus.N3CorpusError,
        )
        if entry_id == "laderman":
            forged_space = TensorSpace(
                rational.decomposition.space.ring,
                rational.decomposition.space.factors,
                _HostileString(rational.decomposition.space.name),
            )
            forged_name_source = Decomposition(
                forged_space,
                tuple(
                    RankOneTerm(forged_space, term.factors)
                    for term in rational.decomposition.terms
                ),
            )
            require_rejected(
                lambda: bounded_factor_matroid_report(forged_name_source),
                label="hostile tensor-space string subclass",
                error=N3ExperimentError,
            )
        ranks = bounded_factor_matroid_report(rational.decomposition)
        require_equal(ranks.simultaneous_rank_query(()), (0, 0, 0),
                      f"{entry_id} empty bounded factor-rank query")
        require_equal(ranks.simultaneous_rank_query(tuple(range(23))),
                      ranks.full_ground_ranks,
                      f"{entry_id} full bounded factor-rank query")
        require_rejected(
            lambda ranks=ranks: ranks.simultaneous_rank_query((0, 1, 2, 3)),
            label=f"{entry_id} out-of-contract factor-rank query",
            error=N3ExperimentError,
        )
        if entry_id == "laderman":
            forged_ranks = copy(ranks)
            object.__setattr__(
                forged_ranks, "rank_query_count", ranks.rank_query_count + 1
            )
            require_rejected(
                forged_ranks.to_data,
                label="copied bounded factor report with mutated query account",
                error=N3ExperimentError,
            )
            chart = projective_chart_fingerprint(rational.decomposition)
            forged_chart = copy(chart)
            forged_pivots = list(chart.pivot_coordinates)
            first_pivots = list(forged_pivots[0])
            first_pivots[0] = (first_pivots[0] + 1) % 9
            forged_pivots[0] = tuple(first_pivots)
            object.__setattr__(
                forged_chart, "pivot_coordinates", tuple(forged_pivots)
            )
            require_rejected(
                forged_chart.to_data,
                label="copied projective fingerprint with mutated pivot",
                error=N3ExperimentError,
            )

        require(type(report) is dict, f"{entry_id} report is not an exact object")
        top_context = _context_from_section(report, f"{entry_id} top-level report")
        require_equal(
            (top_context.base_ring, top_context.characteristic, report["analysis_field"]),
            ("Q", 0, "Q"),
            f"{entry_id} top-level analysis field/context",
        )
        require_equal(report["entry_id"], entry_id, f"{entry_id} report identity")
        require_equal(report["integral_Brent_equations_verified"], 729,
                      f"{entry_id} report Brent count")
        require(report["tensor_rank_claimed_exact"] is False,
                f"{entry_id} promoted presentation length to exact tensor rank")
        require_equal(tuple(report["section_order"]), REPORT_SECTION_ORDER,
                      f"{entry_id} intrinsic-first section order")
        sections = report["sections"]
        require(type(sections) is list and len(sections) == 6,
                f"{entry_id} report section shape")
        by_name = {section["name"]: section["data"] for section in sections}
        require_equal(tuple(section["name"] for section in sections),
                      REPORT_SECTION_ORDER, f"{entry_id} serialized section order")
        section_contexts = {
            section["name"]: _context_from_section(
                section["data"], f"{entry_id} {section['name']} section"
            )
            for section in sections
        }
        for name in (
            "factor_matroids", "quiver", "ordered_reorientation",
            "realization_fingerprint", "normalized_chart_shadows",
        ):
            require_equal(
                (
                    section_contexts[name].base_ring,
                    section_contexts[name].characteristic,
                ),
                ("Q", 0),
                f"{entry_id} {name} analysis field/context",
            )
        factors = by_name["factor_matroids"]
        factor_context = section_contexts["factor_matroids"]
        require_equal(factor_context.base_ring, "Q", f"{entry_id} factor-rank field")
        require_equal(factors["rank_query_count"], 6147,
                      f"{entry_id} factor-rank coverage")
        require_equal(len(factors["bounded_rank_records"]), 2048,
                      f"{entry_id} bounded simultaneous subset coverage")
        require_equal(
            tuple(profile["simultaneous_subset_count"]
                  for profile in factors["profiles"]),
            (1, 23, 253, 1771),
            f"{entry_id} bounded factor-rank profile sizes",
        )
        require(factors["complete_rank_table"] is False
                and factors["complete_circuits"] is False
                and factors["circuit_enumeration_attempted"] is False,
                f"{entry_id} claimed a complete 23-element matroid scan")
        require_equal(by_name["quiver"]["coefficient_ring"], "Q",
                      f"{entry_id} quiver field")
        require_equal(by_name["ordered_reorientation"]["coefficient_field"], "Q",
                      f"{entry_id} ordered-reorientation field")
        require(by_name["ordered_reorientation"]["available"] is False,
                f"{entry_id} promoted unavailable ordered circuits")
        realization = by_name["realization_fingerprint"]
        require(realization["canonical_chart"] is False
                and realization["rational_equivalence_witness"] is False,
                f"{entry_id} realization chart was promoted")
        require(sections[-1]["name"] == "normalized_chart_shadows"
                and by_name["normalized_chart_shadows"]["chart_only"] is True
                and by_name["normalized_chart_shadows"]["canonical_chart"] is False
                and by_name["normalized_chart_shadows"][
                    "normalization_preserves_each_rank_one_tensor"
                ] is True,
                f"{entry_id} chart shadows are not final/noncanonical")
        require_equal(by_name["normalized_chart_shadows"]["signed_coefficient_ring"],
                      "Q", f"{entry_id} chart coefficient field")

        sieve = report["finite_field_sieve"]
        sieve_context = _context_from_section(sieve, f"{entry_id} GF2 sieve")
        require_equal((sieve_context.base_ring, sieve_context.characteristic),
                      ("GF(2)", 2), f"{entry_id} sieve field/context")
        require(sieve["complete_normal_form"] is False
                and sieve["rational_inequivalence_certificate"] is False
                and sieve["rational_equivalence_certificate"] is False,
                f"{entry_id} GF2 sieve escaped its field/nonclaim scope")
        require(sieve["integral_parent_verified"] is True
                and sieve["integral_parent_ring"] == "Z"
                and sieve["reduction_map"]
                == "canonical_coefficientwise_reduction_Z_to_GF(2)"
                and type(sieve["integral_parent_decomposition_sha256"]) is str
                and len(sieve["integral_parent_decomposition_sha256"]) == 64,
                f"{entry_id} GF2 sieve lost its exact integral-parent binding")
        if entry_id == "laderman":
            base_sieve_certificate = gf2_sieve_fingerprint(decomposition)
            base_sieve_digest = base_sieve_certificate.digest
            require_rejected(
                lambda: GF2SieveFingerprint(
                    reduced.decomposition,
                    reduced.decomposition,
                    base_sieve_certificate.integral_parent_decomposition_sha256,
                    base_sieve_certificate.factor_profiles,
                    base_sieve_certificate.full_ground_ranks,
                    base_sieve_certificate.quiver_signature,
                    base_sieve_certificate.digest,
                ),
                label="GF2-only typed sieve certificate without integral parent",
                error=N3ExperimentError,
            )
            forged_sieve_parent = copy(base_sieve_certificate)
            object.__setattr__(
                forged_sieve_parent, "integral_parent", reduced.decomposition
            )
            require_rejected(
                forged_sieve_parent.to_data,
                label="copied GF2 sieve with its integral parent replaced by GF2 data",
                error=N3ExperimentError,
            )
            forged_sieve_parent_digest = copy(base_sieve_certificate)
            object.__setattr__(
                forged_sieve_parent_digest,
                "integral_parent_decomposition_sha256",
                "0" * 64,
            )
            require_rejected(
                forged_sieve_parent_digest.to_data,
                label="copied GF2 sieve with mutated integral-parent digest",
                error=N3ExperimentError,
            )
            forged_sieve_digest = copy(base_sieve_certificate)
            object.__setattr__(forged_sieve_digest, "digest", "0" * 64)
            require_rejected(
                forged_sieve_digest.to_data,
                label="copied GF2 sieve with mutated invariant digest",
                error=N3ExperimentError,
            )
            for label, symmetry in (
                ("cyclic", FactorSymmetryWitness.cyclic(FORMAT_333)),
                (
                    "transpose",
                    FactorSymmetryWitness.transpose_symmetry(FORMAT_333),
                ),
            ):
                transformed = symmetry.apply(decomposition)
                require(check_brent(transformed, TARGET_Z).valid,
                        f"Laderman {label} symmetry left the Brent target")
                require_equal(
                    gf2_sieve_fingerprint(transformed).digest,
                    base_sieve_digest,
                    f"Laderman GF2 sieve under {label} factor symmetry",
                )

        restriction = report["coordinate_restriction_predicate"]
        restriction_context = _context_from_section(
            restriction, f"{entry_id} coordinate restriction"
        )
        require_equal(
            (restriction_context.base_ring, restriction_context.characteristic),
            ("Z", 0),
            f"{entry_id} restriction base ring/context",
        )
        require_equal(restriction["predicate_category"], "coordinate_restriction",
                      f"{entry_id} restriction predicate category")
        require_equal(restriction["checked_restriction_count"], 27,
                      f"{entry_id} restriction coverage")
        require_equal(restriction["seven_slot_restriction_count"],
                      EXPECTED_ENTRIES[entry_id]["seven"],
                      f"{entry_id} seven-slot coordinate restrictions")
        require(restriction["called_minor"] is False
                and restriction["called_direct_summand"] is False
                and restriction["called_global_Strassen_classification"] is False,
                f"{entry_id} coordinate restriction was relabeled")
        if entry_id == "laderman":
            typed_restriction = coordinate_m2_restriction_report(decomposition)
            forged_restriction_report = copy(typed_restriction)
            object.__setattr__(
                forged_restriction_report,
                "records",
                typed_restriction.records[:-1],
            )
            require_rejected(
                forged_restriction_report.to_data,
                label="copied coordinate restriction report with omitted coverage",
                error=N3ExperimentError,
            )
        require(report["legacy_controls"]["block_26_in_corpus"] is False,
                f"{entry_id} admitted block-26 to the corpus gate")

        tangent = by_name["tangent_and_stabilizer"]
        tangent_context = section_contexts["tangent_and_stabilizer"]
        rank_value, nullity, action_rank, stabilizer, quotient = _tangent_numbers(tangent)
        require_equal(tangent["source_sha256"], EXPECTED_ENTRIES[entry_id]["sha256"],
                      f"{entry_id} tangent provenance digest")
        source_binding = tangent.get("corpus_source_binding")
        require(
            type(source_binding) is dict
            and source_binding.get("entry_id") == entry_id
            and source_binding.get("raw_source_sha256")
            == EXPECTED_ENTRIES[entry_id]["sha256"]
            and source_binding.get("rational_decomposition_sha256")
            == sparse_tangent.n3_source_sha256(rational.decomposition, FORMAT_333)
            and source_binding.get("cache_payload_revalidated") is True
            and tangent.get("source_sha256_scope")
            == "closed_manifest_cache_payload_bytes"
            and tangent.get("raw_source_provenance_verified") is True
            and tangent.get("pinned_corpus_identity_verified") is True,
            f"{entry_id} tangent lacks a closed raw/internal source binding",
        )
        require_equal(
            report.get("source_binding"),
            source_binding,
            f"{entry_id} top-level closed source binding",
        )
        require_equal(tangent["jacobian_nnz"],
                      EXPECTED_ENTRIES[entry_id]["jacobian_nnz"],
                      f"{entry_id} sparse Jacobian nnz")
        require_equal(action_rank, 70, f"{entry_id} action tangent rank")
        require_equal(stabilizer, 3, f"{entry_id} stabilizer dimension")
        require(tangent["first_order_only"] is True
                and tangent["local_dimension_inferred"] is False
                and tangent["coarse_moduli_dimension_inferred"] is False
                and tangent["component_dimension_inferred"] is False
                and tangent["smoothness_proved"] is False
                and tangent["global_rigidity_or_classification_proved"] is False,
                f"{entry_id} tangent report escaped first-order scope")
        if entry_id == "laderman":
            require_equal(
                (tangent_context.base_ring, tangent_context.characteristic),
                ("Q", 0),
                "Laderman tangent field/context",
            )
            require_equal((rank_value, nullity, quotient), (545, 76, 6),
                          "Laderman exact Q tangent tuple")
            require_equal(tangent.get("coefficient_field"), "Q",
                          "Laderman tangent field")
            require(tangent["rank_lower_and_upper_witnesses_match"] is True,
                    "Laderman rational rank lacks matching bounds")
            rank_certificate = tangent["rank_certificate"]
            require(type(rank_certificate) is dict
                    and rank_certificate["bounds_match"] is True
                    and rank_certificate["lower_witness"]["independently_verified"] is True
                    and rank_certificate["upper_witness"]["independently_verified"] is True,
                    "Laderman rational rank certificate is not independently checkable")
            require_equal(rank_certificate["lower_witness"]["minor_size"], 545,
                          "Laderman modular lower-bound minor size")
            require_equal(rank_certificate["lower_witness"]["field"],
                          "GF(1000003)",
                          "Laderman lower-bound witness field")
            require_equal(rank_certificate["upper_witness"]["dependency_vector_count"],
                          76, "Laderman exact dependency count")
            require_equal(rank_certificate["upper_witness"]["dependency_nnz"],
                          1302, "Laderman canonical dependency nnz")
            require_equal(
                rank_certificate["upper_witness"]["maximum_dependency_bit_length"],
                2,
                "Laderman canonical dependency bit length",
            )
            require_equal(rank_certificate["source_sha256"],
                          EXPECTED_ENTRIES[entry_id]["sha256"],
                          "Laderman raw-source rank binding")
            require(
                rank_certificate.get("raw_source_provenance_verified") is True
                and rank_certificate.get("pinned_corpus_identity_verified") is True
                and rank_certificate.get("corpus_source_binding") == source_binding,
                "Laderman rank certificate lacks its closed corpus binding",
            )
            require(rank_certificate["decomposition_sha256"]
                    != rank_certificate["source_sha256"],
                    "Laderman raw and canonical source digests were conflated")

            exact_certificate_report = sparse_tangent.build_exact_q_tangent_report(
                rational.decomposition,
                FORMAT_333,
            )
            internal_source_sha256 = sparse_tangent.n3_source_sha256(
                rational.decomposition, FORMAT_333
            )
            raw_source_sha256 = EXPECTED_ENTRIES[entry_id]["sha256"]
            require_rejected(
                lambda: exact_certificate_report.to_data(
                    expected_source_sha256=raw_source_sha256
                ),
                label="generic exact-Q report self-authorizing a raw-source digest",
                error=sparse_tangent.N3SparseTangentError,
            )
            require_rejected(
                lambda: exact_certificate_report.to_data(
                    expected_source_sha256="0" * 64
                ),
                label="exact-Q report with a caller-coherent fake source digest",
                error=sparse_tangent.N3SparseTangentError,
            )
            jacobian = exact_certificate_report.jacobian
            forged_construction = copy(jacobian)
            object.__setattr__(forged_construction, "construction", "forged")
            require_rejected(
                lambda: sparse_tangent.verify_sparse_brent_jacobian(
                    forged_construction, rational.decomposition, FORMAT_333
                ),
                label="mutated sparse Jacobian construction claim",
                error=sparse_tangent.N3SparseTangentError,
            )
            require_rejected(
                forged_construction.to_data,
                label="serialized sparse Jacobian with mutated construction claim",
                error=sparse_tangent.N3SparseTangentError,
            )
            forged_jacobian_source = copy(jacobian)
            object.__setattr__(forged_jacobian_source, "source", decomposition)
            require_rejected(
                lambda: sparse_tangent.verify_sparse_brent_jacobian(
                    forged_jacobian_source, rational.decomposition, FORMAT_333
                ),
                label="sparse Jacobian storing another typed source",
                error=sparse_tangent.N3SparseTangentError,
            )
            forged_jacobian = copy(jacobian)
            object.__setattr__(forged_jacobian, "nnz", jacobian.nnz + 1)
            require_rejected(
                lambda: sparse_tangent.verify_sparse_brent_jacobian(
                    forged_jacobian, rational.decomposition, FORMAT_333
                ),
                label="mutated Laderman sparse Jacobian certificate",
                error=sparse_tangent.N3SparseTangentError,
            )
            action = exact_certificate_report.action_certificate
            forged_action = copy(action)
            object.__setattr__(forged_action, "action_rank", action.action_rank - 1)
            require_rejected(
                lambda: sparse_tangent.verify_sparse_action_tangents(
                    forged_action, rational.decomposition, FORMAT_333
                ),
                label="mutated Laderman infinitesimal-action certificate",
                error=sparse_tangent.N3SparseTangentError,
            )
            for field, delta, ceiling in (
                ("elimination_row_updates", 1, sparse_tangent.MAX_N3_ROW_UPDATES),
                (
                    "elimination_scalar_updates",
                    -1,
                    sparse_tangent.MAX_N3_SCALAR_UPDATES,
                ),
                (
                    "elimination_peak_echelon_nnz",
                    1,
                    sparse_tangent.MAX_N3_ECHELON_NNZ,
                ),
            ):
                original = getattr(action, field)
                replacement = original + delta
                require(0 <= replacement <= ceiling,
                        f"action {field} mutation left the in-ceiling test range")
                forged_account = copy(action)
                object.__setattr__(forged_account, field, replacement)
                require_rejected(
                    lambda forged_account=forged_account: (
                        sparse_tangent.verify_sparse_action_tangents(
                            forged_account, rational.decomposition, FORMAT_333
                        )
                    ),
                    label=f"in-ceiling {delta:+d} action account mutation for {field}",
                    error=sparse_tangent.N3SparseTangentError,
                )
            forged_action_ceiling = copy(action)
            object.__setattr__(
                forged_action_ceiling,
                "elimination_row_updates",
                sparse_tangent.MAX_N3_ROW_UPDATES + 1,
            )
            require_rejected(
                lambda: sparse_tangent.verify_sparse_action_tangents(
                    forged_action_ceiling, rational.decomposition, FORMAT_333
                ),
                label="above-ceiling action resource account",
                error=sparse_tangent.N3SparseTangentError,
            )
            lower = exact_certificate_report.rank_certificate.lower_witness
            forged_lower = copy(lower)
            object.__setattr__(
                forged_lower,
                "row_indices",
                (lower.row_indices[1],) + lower.row_indices[1:],
            )
            require_rejected(
                lambda: sparse_tangent.verify_modular_minor_lower_witness(
                    forged_lower, rational.decomposition, FORMAT_333
                ),
                label="mutated Laderman modular lower-minor witness",
                error=sparse_tangent.N3SparseTangentError,
            )
            for field, delta, ceiling in (
                ("modular_row_updates", 1, sparse_tangent.MAX_N3_ROW_UPDATES),
                (
                    "modular_scalar_updates",
                    -1,
                    sparse_tangent.MAX_N3_SCALAR_UPDATES,
                ),
                (
                    "modular_peak_echelon_nnz",
                    1,
                    sparse_tangent.MAX_N3_ECHELON_NNZ,
                ),
            ):
                original = getattr(lower, field)
                replacement = original + delta
                require(0 <= replacement <= ceiling,
                        f"lower witness {field} mutation left the in-ceiling test range")
                forged_account = copy(lower)
                object.__setattr__(forged_account, field, replacement)
                require_rejected(
                    lambda forged_account=forged_account: (
                        sparse_tangent.verify_modular_minor_lower_witness(
                            forged_account, rational.decomposition, FORMAT_333
                        )
                    ),
                    label=f"in-ceiling {delta:+d} lower account mutation for {field}",
                    error=sparse_tangent.N3SparseTangentError,
                )
            forged_lower_ceiling = copy(lower)
            object.__setattr__(
                forged_lower_ceiling,
                "modular_row_updates",
                sparse_tangent.MAX_N3_ROW_UPDATES + 1,
            )
            require_rejected(
                lambda: sparse_tangent.verify_modular_minor_lower_witness(
                    forged_lower_ceiling, rational.decomposition, FORMAT_333
                ),
                label="above-ceiling lower-witness resource account",
                error=sparse_tangent.N3SparseTangentError,
            )
            upper = exact_certificate_report.rank_certificate.upper_witness
            first_vector = list(upper.dependency_vectors[0])
            first_column, first_value = first_vector[0]
            first_vector[0] = (first_column, Q.add(first_value, Q.one))
            mutated_vectors = list(upper.dependency_vectors)
            mutated_vectors[0] = tuple(first_vector)
            forged_upper = copy(upper)
            object.__setattr__(
                forged_upper, "dependency_vectors", tuple(mutated_vectors)
            )
            require_rejected(
                lambda: sparse_tangent.verify_rational_kernel_upper_witness(
                    forged_upper, rational.decomposition, FORMAT_333
                ),
                label="mutated Laderman rational dependency witness",
                error=sparse_tangent.N3SparseTangentError,
            )
            for field, delta, ceiling in (
                ("exact_row_updates", 1, sparse_tangent.MAX_N3_ROW_UPDATES),
                (
                    "exact_scalar_updates",
                    -1,
                    sparse_tangent.MAX_N3_SCALAR_UPDATES,
                ),
                (
                    "exact_peak_echelon_nnz",
                    1,
                    sparse_tangent.MAX_N3_ECHELON_NNZ,
                ),
                (
                    "exact_maximum_echelon_bit_length",
                    -1,
                    sparse_tangent.MAX_N3_SCALAR_BIT_LENGTH,
                ),
            ):
                original = getattr(upper, field)
                replacement = original + delta
                require(0 <= replacement <= ceiling,
                        f"upper witness {field} mutation left the in-ceiling test range")
                forged_account = copy(upper)
                object.__setattr__(forged_account, field, replacement)
                require_rejected(
                    lambda forged_account=forged_account: (
                        sparse_tangent.verify_rational_kernel_upper_witness(
                            forged_account, rational.decomposition, FORMAT_333
                        )
                    ),
                    label=f"in-ceiling {delta:+d} upper account mutation for {field}",
                    error=sparse_tangent.N3SparseTangentError,
                )
            forged_upper_ceiling = copy(upper)
            object.__setattr__(
                forged_upper_ceiling,
                "exact_row_updates",
                sparse_tangent.MAX_N3_ROW_UPDATES + 1,
            )
            require_rejected(
                lambda: sparse_tangent.verify_rational_kernel_upper_witness(
                    forged_upper_ceiling, rational.decomposition, FORMAT_333
                ),
                label="above-ceiling upper-witness resource account",
                error=sparse_tangent.N3SparseTangentError,
            )
            rank_certificate_object = exact_certificate_report.rank_certificate
            forged_rank_provenance = copy(rank_certificate_object)
            object.__setattr__(
                forged_rank_provenance, "source_sha256", "0" * 64
            )
            require_rejected(
                lambda: sparse_tangent.verify_rational_rank_certificate(
                    forged_rank_provenance,
                    rational.decomposition,
                    FORMAT_333,
                    expected_source_sha256="0" * 64,
                ),
                label="rational rank certificate self-authorizing a fake digest",
                error=sparse_tangent.N3SparseTangentError,
            )
            forged_exact_provenance = copy(exact_certificate_report)
            object.__setattr__(
                forged_exact_provenance,
                "rank_certificate",
                forged_rank_provenance,
            )
            require_rejected(
                lambda: forged_exact_provenance.to_data(
                    expected_source_sha256="0" * 64
                ),
                label="exact-Q enclosing report self-authorizing a fake digest",
                error=sparse_tangent.N3SparseTangentError,
            )
            forged_exact_context = copy(exact_certificate_report)
            mutated_context = copy(exact_certificate_report.analysis_context)
            object.__setattr__(mutated_context, "relation_kind", "forged")
            object.__setattr__(
                forged_exact_context, "analysis_context", mutated_context
            )
            require_rejected(
                lambda: forged_exact_context.to_data(
                    expected_source_sha256=internal_source_sha256
                ),
                label="exact-Q report with mutated analysis context",
                error=sparse_tangent.N3SparseTangentError,
            )
        else:
            require_equal(
                (tangent_context.base_ring, tangent_context.characteristic),
                ("GF(1000003)", 1_000_003),
                f"{entry_id} tangent field/context",
            )
            require_equal(
                (rank_value, nullity, quotient),
                (EXPECTED_ENTRIES[entry_id]["modular_rank"],
                 EXPECTED_ENTRIES[entry_id]["modular_nullity"],
                 EXPECTED_ENTRIES[entry_id]["modular_quotient"]),
                f"{entry_id} modular tangent tuple",
            )
            require_equal(tangent.get("coefficient_field"), "GF(1000003)",
                          f"{entry_id} modular tangent field")
            require(tangent["rational_rank_inferred"] is False
                    and tangent["characteristic_zero_rank_inferred"] is False
                    and tangent["lift_verified_by_this_report"] is False,
                    f"{entry_id} modular tangent data escaped its named field")
            require_equal(tangent["reduction_kind"],
                          "declared_coefficientwise_reduction_from_Q",
                          f"{entry_id} modular reduction provenance")
            require(
                tangent.get("scheme_name") == entry_id
                and tangent.get("scheme_name_scope")
                == "closed_manifest_entry_identity"
                and tangent.get("corpus_scheme_identity_verified") is True,
                f"{entry_id} modular scheme identity lacks its corpus binding",
            )
            if entry_id == "courtois-bard-hulme":
                internal_source_sha256 = sparse_tangent.n3_source_sha256(
                    rational.decomposition, FORMAT_333
                )
                raw_source_sha256 = EXPECTED_ENTRIES[entry_id]["sha256"]
                modular_report = sparse_tangent.build_modular_tangent_report(
                    rational.decomposition,
                    FORMAT_333,
                    prime=1_000_003,
                    scheme_name=entry_id,
                )
                require_rejected(
                    lambda: modular_report.to_data(
                        expected_source_sha256=raw_source_sha256,
                        expected_scheme_name=entry_id,
                    ),
                    label="generic modular report self-authorizing a raw digest",
                    error=sparse_tangent.N3SparseTangentError,
                )
                forged_modular_source = copy(modular_report)
                object.__setattr__(
                    forged_modular_source,
                    "modular_source",
                    rational.decomposition,
                )
                require_rejected(
                    lambda: sparse_tangent.verify_modular_tangent_report(
                        forged_modular_source,
                        rational.decomposition,
                        FORMAT_333,
                        expected_source_sha256=internal_source_sha256,
                        expected_scheme_name=entry_id,
                    ),
                    label="modular report storing a non-modular source",
                    error=sparse_tangent.N3SparseTangentError,
                )
                forged_scheme_name = copy(modular_report)
                object.__setattr__(forged_scheme_name, "scheme_name", "forged")
                require_rejected(
                    lambda: forged_scheme_name.to_data(
                        expected_source_sha256=internal_source_sha256,
                        expected_scheme_name=entry_id,
                    ),
                    label="copied modular report with mutated scheme name",
                    error=sparse_tangent.N3SparseTangentError,
                )
                forged_modular_context = copy(modular_report)
                mutated_context = copy(modular_report.analysis_context)
                object.__setattr__(mutated_context, "relation_kind", "forged")
                object.__setattr__(
                    forged_modular_context, "analysis_context", mutated_context
                )
                require_rejected(
                    lambda: forged_modular_context.to_data(
                        expected_source_sha256=internal_source_sha256,
                        expected_scheme_name=entry_id,
                    ),
                    label="copied modular report with mutated analysis context",
                    error=sparse_tangent.N3SparseTangentError,
                )
                forged_modular_provenance = copy(modular_report)
                object.__setattr__(
                    forged_modular_provenance, "source_sha256", "0" * 64
                )
                require_rejected(
                    lambda: sparse_tangent.verify_modular_tangent_report(
                        forged_modular_provenance,
                        rational.decomposition,
                        FORMAT_333,
                        expected_source_sha256="0" * 64,
                        expected_scheme_name=entry_id,
                    ),
                    label="modular report self-authorizing a fake digest",
                    error=sparse_tangent.N3SparseTangentError,
                )
                forged_joint_identity = copy(modular_report)
                object.__setattr__(
                    forged_joint_identity, "scheme_name", "smirnov"
                )
                object.__setattr__(
                    forged_joint_identity,
                    "analysis_context",
                    sparse_tangent._modular_context(1_000_003, "smirnov"),
                )
                require_rejected(
                    lambda: forged_joint_identity.to_data(
                        expected_source_sha256=internal_source_sha256,
                        expected_scheme_name=entry_id,
                    ),
                    label="joint modular scheme/context relabel against expected entry",
                    error=sparse_tangent.N3SparseTangentError,
                )
                require_rejected(
                    lambda: n3_experiment._bind_tangent_report_data(
                        forged_joint_identity,
                        rational,
                        cache_dir=cache,
                        manifest_path=MANIFEST_PATH,
                    ),
                    label="joint modular relabel against cache-verified corpus binding",
                    error=N3ExperimentError,
                )
                for field, delta, ceiling in (
                    (
                        "elimination_row_updates",
                        1,
                        sparse_tangent.MAX_N3_ROW_UPDATES,
                    ),
                    (
                        "elimination_scalar_updates",
                        -1,
                        sparse_tangent.MAX_N3_SCALAR_UPDATES,
                    ),
                    (
                        "elimination_peak_echelon_nnz",
                        1,
                        sparse_tangent.MAX_N3_ECHELON_NNZ,
                    ),
                ):
                    original = getattr(modular_report, field)
                    replacement = original + delta
                    require(0 <= replacement <= ceiling,
                            f"modular {field} mutation left the in-ceiling test range")
                    forged_account = copy(modular_report)
                    object.__setattr__(forged_account, field, replacement)
                    require_rejected(
                        lambda forged_account=forged_account: (
                            sparse_tangent.verify_modular_tangent_report(
                                forged_account,
                                rational.decomposition,
                                FORMAT_333,
                                expected_source_sha256=internal_source_sha256,
                                expected_scheme_name=entry_id,
                            )
                        ),
                        label=f"in-ceiling {delta:+d} modular account mutation for {field}",
                        error=sparse_tangent.N3SparseTangentError,
                    )
                forged_modular_ceiling = copy(modular_report)
                object.__setattr__(
                    forged_modular_ceiling,
                    "elimination_row_updates",
                    sparse_tangent.MAX_N3_ROW_UPDATES + 1,
                )
                require_rejected(
                    lambda: sparse_tangent.verify_modular_tangent_report(
                        forged_modular_ceiling,
                        rational.decomposition,
                        FORMAT_333,
                        expected_source_sha256=internal_source_sha256,
                        expected_scheme_name=entry_id,
                    ),
                    label="above-ceiling modular report resource account",
                    error=sparse_tangent.N3SparseTangentError,
                )

    require(corpus_report["complete_pinned_corpus"] is True,
            "full cache report did not close the pinned corpus")
    require_equal(tuple(corpus_report["entry_order"]), PINNED_ENTRY_ORDER,
                  "full corpus report order")
    require(corpus_report["landscape_wide_classification"] is False
            and corpus_report["rational_pairwise_inequivalence"] == "OPEN"
            and corpus_report["complete_degeneration_neighborhood"] == "OPEN",
            "cross-corpus report escaped its research boundary")
    print("phase6 external corpus gate: PASS (4 pinned schemes)")


def check_external_corpus(cache: Path, *, require_complete: bool) -> None:
    with _offline_network_guard():
        _check_external_corpus_body(cache, require_complete=require_complete)


def run() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--external-cache", type=Path)
    parser.add_argument("--require-complete-corpus", action="store_true")
    arguments = parser.parse_args()
    require(not arguments.require_complete_corpus or arguments.external_cache is not None,
            "--require-complete-corpus requires --external-cache")
    if arguments.external_cache is not None:
        require(arguments.external_cache.is_absolute(),
                "--external-cache must be an absolute path")

    manifest = check_closed_manifest()
    check_offline_cache_contract(manifest)
    check_static_safety_and_local_nonclaims()
    print("phase6 offline provenance/cache/schema gate: PASS")

    if arguments.external_cache is None:
        print("external fixtures: OPTIONAL MISSING (offline gate made no network request)")
    else:
        check_external_corpus(
            arguments.external_cache.resolve(),
            require_complete=arguments.require_complete_corpus,
        )
    print("phase6 checks: PASS")


if __name__ == "__main__":
    run()
