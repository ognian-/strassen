#!/usr/bin/env python3
"""Optimization-safe acceptance gates for Phase 7 legacy reconciliation."""

from __future__ import annotations

import ast
from copy import copy
from fractions import Fraction
import importlib
from itertools import combinations, product
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from brent import naive_decomposition, strassen_decomposition
from chart_context import (
    ChartContext,
    ChartContextError,
    SchemeDocumentIdentity,
    SUPPORT_SCRIPT_FILENAMES,
    SUPPORT_SCRIPT_MANIFEST,
    SupportScriptContext,
    SupportScriptManifest,
    analysis_context_for,
    canonical_chart_context,
    chart_context_for,
    scheme_document_identity,
    support_script_context,
    support_script_manifest,
    verify_support_script_manifest,
)
from exact_linalg import BaseRing, Q, Z
from equivalence import SandwichWitness
from legacy_interfaces import (
    DelsarteNegativeResult,
    DualCharacterWitness,
    LegacyInterfaceError,
    MAX_LASSERRE_AGGREGATE_ITEMS,
    MAX_LASSERRE_SCALAR_BITS,
    RationalLasserreCertificate,
    bounded_dual_shell,
    exact_conservation_profile,
    legacy_alias_manifest,
    phase5_support_filtration_adapter,
    syndrome_aware_tower,
    syndrome_valid_coset,
    verified_delsarte_negative,
    verify_conservation_result,
    verify_delsarte_negative,
    verify_dual_character_witness,
    verify_dual_shell_result,
    verify_rational_lasserre_certificate,
    verify_support_filtration_adapter,
    verify_syndrome_aware_tower,
    verify_syndrome_valid_coset,
)
from intrinsic_report import (
    CHART_SECTION,
    IntrinsicReport,
    IntrinsicReportError,
    ReportSection,
    build_intrinsic_report,
    intrinsic_chart_context,
)
from scheme_io import (
    LiftMetadata,
    SchemeDocument,
    SourceMetadata,
    source_sha256,
    verified_analysis_context,
)
from support_gram import (
    LEGACY_VISUALIZATION_ALIASES,
    NON_QUOTIENT_QUANTITIES,
    SupportGramError,
    build_support_gram_visualization,
    support_gram_chart_context,
    verify_support_gram_visualization,
)
from tensor_scheme import AnalysisContext, Decomposition, MatrixFormat, RankOneTerm
from u3_lift import (
    U3LiftCertificate,
    U3LiftError,
    U3LiftExport,
    U3LiftRequest,
    U3LiftVerification,
    U3SolverUnavailable,
    build_naive_u3_lift_export,
    export_u3_lift_instance,
    run_u3_lift,
    u3_lift_chart_context,
    verify_u3_lift_certificate,
    verify_u3_lift_export,
)
from verification import VerificationError, require, require_rejected


ROOT = Path(__file__).resolve().parent
FORMAT_222 = MatrixFormat(2, 2, 2)
FORMAT_333 = MatrixFormat(3, 3, 3)
GF2 = BaseRing.prime_field(2)


class _HostileString(str):
    def __eq__(self, other: object) -> bool:
        return True

    def __ne__(self, other: object) -> bool:
        return False

    __hash__ = str.__hash__


class _HostileInt(int):
    def __eq__(self, other: object) -> bool:
        return True

    def __ne__(self, other: object) -> bool:
        return False

    __hash__ = int.__hash__


def require_equal(actual: object, expected: object, label: str) -> None:
    require(actual == expected, f"{label}: got {actual!r}, expected {expected!r}")


def _document(decomposition: Decomposition, label: str) -> SchemeDocument:
    matrix_format = FORMAT_222
    text = f"Phase-7 exact visualization fixture: {label}"
    return SchemeDocument(
        decomposition,
        matrix_format,
        verified_analysis_context(
            decomposition,
            matrix_format,
            equivalence_group=(
                "term gauge, simultaneous summand permutation, sandwich, and "
                "legal square factor symmetries"
            ),
        ),
        SourceMetadata(text, source_sha256(text)),
        LiftMetadata("native exact Phase-7 fixture", decomposition.space.ring, None),
    )


def check_chart_context_manifest() -> None:
    manifest = support_script_manifest()
    verification = verify_support_script_manifest(manifest)
    require(verification.valid, "support-script manifest did not verify")
    require_equal(verification.entry_count, len(SUPPORT_SCRIPT_FILENAMES),
                  "support-script manifest count")
    require_equal(len(SUPPORT_SCRIPT_FILENAMES), 36,
                  "reviewed support-instrument inventory size")
    require_equal(manifest, SUPPORT_SCRIPT_MANIFEST, "frozen manifest copy")
    require_equal(
        tuple(entry.filename for entry in manifest.entries),
        SUPPORT_SCRIPT_FILENAMES,
        "support-script manifest order",
    )
    require_equal(tuple(sorted(SUPPORT_SCRIPT_FILENAMES)), SUPPORT_SCRIPT_FILENAMES,
                  "support-script manifest filename order")
    required_historical = {
        "audit1_factor_matroids.py", "coset_macwilliams.py", "delsarte_lp.py",
        "gadget_group.py", "geometry_score.py", "isd_decode.py",
        "intrinsic_report.py", "knot_invariants.py", "laderman_link.py", "lift_check.py",
        "linking_signed.py", "n3_experiment.py", "n3_sparse_tangent.py",
        "orbit_census.py", "secondary_syzygies.py", "sufficiency.py",
        "support_filtration.py", "syzygy_basis.py", "syzygy_graph.py",
        "terry_form_check.py", "tower_meinardus.py", "uniform_search.py",
    }
    require(required_historical <= set(SUPPORT_SCRIPT_FILENAMES),
            "support-script manifest omitted a reviewed support instrument")
    require(all((ROOT / filename).is_file() for filename in SUPPORT_SCRIPT_FILENAMES),
            "support-script manifest names a missing repository artifact")

    expected_population_kinds = {
        "representative_support", "finite_chart_subsets",
        "syndrome_valid_algorithms", "finite_field_orbits",
        "infinite_field_moduli_strata",
    }
    observed_population_kinds = set()
    canonical_modules: dict[str, object] = {}
    for entry in manifest.entries:
        require(type(entry) is SupportScriptContext,
                f"{entry.filename} manifest row uses an extensible type")
        context = chart_context_for(entry.filename)
        require(type(context) is ChartContext,
                f"{entry.filename} omitted the strict ChartContext wrapper")
        require_equal(analysis_context_for(entry.filename), context.analysis_context,
                      f"{entry.filename} algebraic context view")
        data = context.to_data()
        require(data["chart_only"] is True,
                f"{entry.filename} omitted chart_only=true")
        require(data["descends_to_algorithm_equivalence"] is False,
                f"{entry.filename} falsely claimed quotient descent")
        require(type(data["chart_id"]) is str and bool(data["chart_id"]),
                f"{entry.filename} omitted chart identity")
        require(type(data["provenance"]) is str and bool(data["provenance"]),
                f"{entry.filename} omitted provenance")
        require(type(data["support_cap"]) in {int, str},
                f"{entry.filename} omitted explicit support-cap scope")
        require(type(data["coverage_scope"]) is str and bool(data["coverage_scope"]),
                f"{entry.filename} omitted coverage scope")
        observed_population_kinds.add(context.population_kind)
        module = canonical_modules.setdefault(
            entry.canonical_module, importlib.import_module(entry.canonical_module)
        )
        require(callable(getattr(module, entry.canonical_api, None)),
                f"{entry.filename} canonical entry point is not callable")
    require_equal(observed_population_kinds, expected_population_kinds,
                  "census population-kind separation")

    knot = support_script_context("knot_invariants.py")
    require(knot.instrument_kind == "support_gram_visualization"
            and knot.topology_bridge_status == "OPEN",
            "historical knot script was not renamed/topology-quarantined")
    tower = chart_context_for("tower_meinardus.py")
    require(tower.population_kind == "finite_chart_subsets"
            and tower.syndrome_enforced is False,
            "historical tower subset census was relabeled syndrome-valid")
    valid_coset = chart_context_for("isd_decode.py")
    require(valid_coset.population_kind == "syndrome_valid_algorithms"
            and valid_coset.syndrome_enforced is True,
            "valid-coset instrument omitted its syndrome")
    intrinsic_row = support_script_context("intrinsic_report.py")
    require(
        intrinsic_row.canonical_module == "intrinsic_report"
        and intrinsic_row.canonical_api == "build_intrinsic_report"
        and intrinsic_row.instrument_kind == "chart_support_statistics"
        and intrinsic_row.runtime_specialization_required is True
        and intrinsic_row.historical_executable is False,
        "direct intrinsic-report chart path lacks its exact manifest row",
    )
    tangent = chart_context_for("n3_sparse_tangent.py")
    require(
        "decomposition-local" in tangent.coverage_scope
        and "unpinned" in tangent.coverage_scope
        and "no raw source identity" in tangent.coverage_scope
        and "caller-supplied pinned" not in tangent.coverage_scope,
        "n3 sparse-tangent manifest row overstates source identity",
    )

    context = chart_context_for("knot_invariants.py")
    for field, bad in (
        ("provenance", ""),
        ("support_cap", 0),
        ("population_kind", "syndrome_valid_algorithms"),
        ("chart_only", False),
        ("descends_to_algorithm_equivalence", True),
    ):
        forged = copy(context)
        object.__setattr__(forged, field, bad)
        require_rejected(
            lambda forged=forged: canonical_chart_context(forged),
            label=f"forged ChartContext {field}",
            error=ChartContextError,
        )
    require_rejected(
        lambda: ChartContext(
            context.analysis_context,
            _HostileString(context.chart_id),
            context.provenance,
            context.support_cap,
            context.population_kind,
            context.coverage_scope,
            context.population_complete,
            context.syndrome_enforced,
        ),
        label="hostile chart-ID string subclass",
        error=ChartContextError,
    )
    require_rejected(
        lambda: chart_context_for("unregistered_support_script.py"),
        label="unregistered support script",
        error=ChartContextError,
    )
    forged_manifest = copy(manifest)
    object.__setattr__(forged_manifest, "entries", manifest.entries[:-1])
    require_rejected(
        lambda: verify_support_script_manifest(forged_manifest),
        label="incomplete copied support manifest",
        error=ChartContextError,
    )
    require_rejected(
        lambda: SupportScriptManifest(1, tuple(reversed(manifest.entries))),
        label="reordered support manifest",
        error=ChartContextError,
    )


def check_intrinsic_chart_source_binding() -> None:
    document = _document(strassen_decomposition(Z), "direct intrinsic chart binding")
    identity = scheme_document_identity(document)
    context = intrinsic_chart_context(document)
    report = build_intrinsic_report(document, include_chart_statistics=True)
    require(report.section_order[-1] == CHART_SECTION,
            "direct intrinsic chart section is not last")
    chart_data = report.sections[-1].data
    require_equal(chart_data["chart_context"], context.to_data(),
                  "direct intrinsic strict ChartContext")
    require_equal(chart_data["source_binding"], identity.to_data(),
                  "direct intrinsic verified source binding")
    require(
        identity.declared_external_source_sha256 == document.source.sha256
        and identity.verified_internal_document_sha256 != document.source.sha256,
        "declared external digest was confused with verified internal identity",
    )

    source = (ROOT / "intrinsic_report.py").read_text(encoding="utf-8")
    tree = ast.parse(source, filename="intrinsic_report.py")
    builder = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "build_intrinsic_report"
    )
    derivation = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_derive_report_sections"
    )
    builder_calls = {
        node.func.id
        for node in ast.walk(builder)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    derivation_calls = {
        node.func.id
        for node in ast.walk(derivation)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }
    require(
        {"canonical_scheme_document", "_derive_report_sections", "IntrinsicReport"}
        <= builder_calls
        and {"chart_statistics", "intrinsic_chart_context", "scheme_document_identity"}
        <= derivation_calls,
        "direct intrinsic chart branch bypasses canonical source/context derivation",
    )

    reordered = SchemeDocument(
        Decomposition(
            document.decomposition.space,
            tuple(reversed(document.decomposition.terms)),
        ),
        document.matrix_format,
        document.context,
        document.source,
        document.lift,
    )
    reordered_report = build_intrinsic_report(
        reordered, include_chart_statistics=True
    )
    reordered_identity = scheme_document_identity(reordered)
    require(
        reordered_identity.verified_internal_ordered_decomposition_sha256
        != identity.verified_internal_ordered_decomposition_sha256
        and reordered_identity.declared_external_source_sha256
        == identity.declared_external_source_sha256
        and reordered_report.sections[-1].data["chart_context"]
        != chart_data["chart_context"],
        "same-metadata slot reordering did not change direct intrinsic identity/context",
    )

    def forged_report(
        base: IntrinsicReport,
        field: str,
        replacement: object,
    ) -> IntrinsicReport:
        copied_data = dict(base.sections[-1].data)
        copied_data[field] = replacement
        return IntrinsicReport(
            base.sections[:-1] + (ReportSection(CHART_SECTION, copied_data),),
            True,
            base.source,
        )

    mutated_binding = dict(identity.to_data())
    mutated_binding["verified_internal_document_sha256"] = "0" * 64
    require_rejected(
        lambda: forged_report(report, "source_binding", mutated_binding),
        label="direct intrinsic copied source digest mutation",
        error=IntrinsicReportError,
    )
    mutated_context = dict(context.to_data())
    mutated_context["provenance"] = "coherent-looking copied provenance mutation"
    require_rejected(
        lambda: forged_report(report, "chart_context", mutated_context),
        label="direct intrinsic copied ChartContext mutation",
        error=IntrinsicReportError,
    )
    require_rejected(
        lambda: forged_report(
            reordered_report, "chart_context", context.to_data()
        ),
        label="direct intrinsic same-metadata reordered source/context reuse",
        error=IntrinsicReportError,
    )
    require_rejected(
        lambda: forged_report(
            reordered_report, "source_binding", identity.to_data()
        ),
        label="direct intrinsic same-metadata reordered source/digest reuse",
        error=IntrinsicReportError,
    )

    coherent_pair = dict(report.sections[-1].data)
    coherent_pair["chart_context"] = (
        reordered_report.sections[-1].data["chart_context"]
    )
    coherent_pair["source_binding"] = (
        reordered_report.sections[-1].data["source_binding"]
    )
    require_rejected(
        lambda: IntrinsicReport(
            report.sections[:-1] + (ReportSection(CHART_SECTION, coherent_pair),),
            True,
            report.source,
        ),
        label="coherent paired chart-context/source-binding substitution",
        error=IntrinsicReportError,
    )

    naive_document = _document(
        naive_decomposition(FORMAT_222, Z),
        "eight-slot naive direct intrinsic chart binding",
    )
    naive_report = build_intrinsic_report(
        naive_document,
        include_chart_statistics=True,
    )
    naive_pair = dict(report.sections[-1].data)
    naive_pair["chart_context"] = naive_report.sections[-1].data["chart_context"]
    naive_pair["source_binding"] = naive_report.sections[-1].data["source_binding"]
    require(
        report.source is not None
        and report.source.decomposition.slot_count == 7
        and naive_pair["source_binding"]["ordered_slot_count"] == 8,
        "seven-slot retained payload/eight-slot copied binding fixture is malformed",
    )
    require_rejected(
        lambda: IntrinsicReport(
            report.sections[:-1] + (ReportSection(CHART_SECTION, naive_pair),),
            True,
            report.source,
        ),
        label=(
            "seven-slot Strassen payload with coherent eight-slot naive "
            "chart-context/source-binding pair"
        ),
        error=IntrinsicReportError,
    )
    require_rejected(
        lambda: IntrinsicReport(report.sections, True, reordered),
        label="intrinsic report retained source replacement",
        error=IntrinsicReportError,
    )

    copied_source_report = copy(report)
    object.__setattr__(copied_source_report, "source", reordered)
    require_rejected(
        lambda: copied_source_report.to_data(),
        label="copied intrinsic report source replacement at serialization",
        error=IntrinsicReportError,
    )
    mutated_source = copy(report.source)
    object.__setattr__(mutated_source, "decomposition", reordered.decomposition)
    mutated_source_report = copy(report)
    object.__setattr__(mutated_source_report, "source", mutated_source)
    require_rejected(
        lambda: mutated_source_report.dumps(indent=None),
        label="copied retained SchemeDocument decomposition mutation",
        error=IntrinsicReportError,
    )

    mutated_section = copy(report.sections[1])
    mutated_section_data = dict(mutated_section.data)
    mutated_section_data["simultaneous_ground_order"] = False
    object.__setattr__(mutated_section, "data", mutated_section_data)
    mutated_sections_report = copy(report)
    object.__setattr__(
        mutated_sections_report,
        "sections",
        (report.sections[0], mutated_section) + report.sections[2:],
    )
    require_rejected(
        lambda: mutated_sections_report.to_data(),
        label="copied frozen intrinsic section mutation",
        error=IntrinsicReportError,
    )

    report_without_chart = build_intrinsic_report(document)
    copied_intrinsic_only = copy(report_without_chart)
    object.__setattr__(copied_intrinsic_only, "source", reordered)
    require_rejected(
        lambda: copied_intrinsic_only.to_data(),
        label="chart-free intrinsic report source replacement",
        error=IntrinsicReportError,
    )

    changed_source = SourceMetadata(
        document.source.label + " (metadata mutation)",
        source_sha256(document.source.label + " (metadata mutation)"),
    )
    metadata_document = SchemeDocument(
        document.decomposition,
        document.matrix_format,
        document.context,
        changed_source,
        document.lift,
    )
    require(
        intrinsic_chart_context(metadata_document).to_data() != context.to_data(),
        "source-metadata mutation reused a direct intrinsic ChartContext",
    )

    class _SchemeDocumentSubclass(SchemeDocument):
        pass

    subclassed = _SchemeDocumentSubclass(
        document.decomposition,
        document.matrix_format,
        document.context,
        document.source,
        document.lift,
    )
    require_rejected(
        lambda: build_intrinsic_report(subclassed, include_chart_statistics=True),
        label="direct intrinsic hostile SchemeDocument subclass",
        error=IntrinsicReportError,
    )

    class _ReportSectionSubclass(ReportSection):
        pass

    subclassed_section = _ReportSectionSubclass(
        report.sections[0].name,
        report.sections[0].data,
    )
    require_rejected(
        lambda: IntrinsicReport(
            (subclassed_section,) + report.sections[1:],
            True,
            report.source,
        ),
        label="intrinsic report hostile ReportSection subclass",
        error=IntrinsicReportError,
    )

    class _IntrinsicReportSubclass(IntrinsicReport):
        pass

    subclassed_report = _IntrinsicReportSubclass(
        report.sections,
        True,
        report.source,
    )
    require_rejected(
        lambda: subclassed_report.to_data(),
        label="hostile IntrinsicReport subclass serialization",
        error=IntrinsicReportError,
    )


def check_support_gram_visualization() -> None:
    sparse_document = _document(strassen_decomposition(Z), "sparse Strassen over Z")
    sparse_context = support_gram_chart_context(sparse_document)
    sparse = build_support_gram_visualization(sparse_document, sparse_context)
    verified = verify_support_gram_visualization(sparse)
    require(verified.valid, "support-Gram visualization did not verify")
    require_equal(verified.node_count, 7, "support-Gram node count")
    require_equal(verified.edge_count, 12, "support-Gram edge count")
    require_equal(verified.support_gram_determinant, 18900,
                  "support-Gram Strassen determinant")
    data = sparse.to_data()
    require(data["intrinsic_first"] is True,
            "support-Gram report omitted intrinsic-first marker")
    require_equal(
        data["section_order"][-1],
        "support_gram_visualization",
        "support-Gram final report section",
    )
    chart_data = data["sections"][-1]["data"]
    require(chart_data["chart_context"] == sparse_context.to_data(),
            "support-Gram report omitted full strict chart context")
    require_equal(chart_data["source_binding"], sparse.source_identity.to_data(),
                  "support-Gram report omitted verified document/decomposition identity")
    require_equal(sparse.source_identity, scheme_document_identity(sparse_document),
                  "support-Gram typed source identity")
    require(chart_data["chart_only"] is True
            and chart_data["descends_to_algorithm_equivalence"] is False,
            "support-Gram output escaped its chart boundary")
    require(chart_data["topology_bridge_status"] == "OPEN"
            and chart_data["embedded_link_constructed"] is False
            and chart_data["reidemeister_bridge_verified"] is False
            and chart_data["algorithmic_knot_or_link_invariant"] is False,
            "support-Gram output revived an unsupported topology claim")
    require_equal(
        set(chart_data["quotient_invariant_status"]),
        set(NON_QUOTIENT_QUANTITIES),
        "support-Gram non-quotient quantity inventory",
    )
    require(all(value is False
                for value in chart_data["quotient_invariant_status"].values()),
            "support-Gram statistic was promoted to a quotient invariant")
    require_equal(tuple(chart_data["legacy_aliases"]), LEGACY_VISUALIZATION_ALIASES,
                  "support-Gram historical alias metadata")
    require_equal(sparse.to_json(indent=None), sparse.to_json(indent=None),
                  "deterministic support-Gram serialization")

    reordered_document = SchemeDocument(
        Decomposition(
            sparse_document.decomposition.space,
            tuple(reversed(sparse_document.decomposition.terms)),
        ),
        sparse_document.matrix_format,
        sparse_document.context,
        sparse_document.source,
        sparse_document.lift,
    )
    reordered_context = support_gram_chart_context(reordered_document)
    reordered_identity = scheme_document_identity(reordered_document)
    require(
        reordered_context.to_data() != sparse_context.to_data()
        and reordered_identity.verified_internal_ordered_decomposition_sha256
        != sparse.source_identity.verified_internal_ordered_decomposition_sha256,
        "same-metadata support-Gram slot reordering reused its source identity",
    )
    require_rejected(
        lambda: build_support_gram_visualization(reordered_document, sparse_context),
        label="same-metadata support-Gram slot reorder/context reuse",
        error=SupportGramError,
    )

    gauged_term = (
        sparse_document.decomposition.terms[0]
        .scale_factor(0, -1)
        .scale_factor(1, -1)
    )
    gauged_document = SchemeDocument(
        sparse_document.decomposition.replace_term(0, gauged_term),
        sparse_document.matrix_format,
        sparse_document.context,
        sparse_document.source,
        sparse_document.lift,
    )
    gauged_context = support_gram_chart_context(gauged_document)
    gauged_identity = scheme_document_identity(gauged_document)
    require(
        gauged_context.to_data() != sparse_context.to_data()
        and gauged_identity.verified_internal_ordered_decomposition_sha256
        != sparse.source_identity.verified_internal_ordered_decomposition_sha256,
        "coefficient mutation reused a support-Gram decomposition identity",
    )
    require_rejected(
        lambda: build_support_gram_visualization(gauged_document, sparse_context),
        label="support-Gram coefficient mutation/context reuse",
        error=SupportGramError,
    )

    metadata_text = sparse_document.source.label + " (changed metadata)"
    metadata_document = SchemeDocument(
        sparse_document.decomposition,
        sparse_document.matrix_format,
        sparse_document.context,
        SourceMetadata(metadata_text, source_sha256(metadata_text)),
        sparse_document.lift,
    )
    metadata_context = support_gram_chart_context(metadata_document)
    metadata_identity = scheme_document_identity(metadata_document)
    require(
        metadata_context.to_data() != sparse_context.to_data()
        and metadata_identity.verified_internal_document_sha256
        != sparse.source_identity.verified_internal_document_sha256
        and metadata_identity.verified_internal_ordered_decomposition_sha256
        == sparse.source_identity.verified_internal_ordered_decomposition_sha256,
        "support-Gram external metadata was not separated from decomposition identity",
    )
    require_rejected(
        lambda: build_support_gram_visualization(metadata_document, sparse_context),
        label="support-Gram source-metadata mutation/context reuse",
        error=SupportGramError,
    )

    sandwich = SandwichWitness(
        FORMAT_222,
        Q,
        ((-3, -1), (3, 2)),
        ((-2, -1), (-1, 2)),
        ((-2, 1), (1, 1)),
    )
    dense_decomposition = sandwich.apply(strassen_decomposition(Q))
    dense_document = _document(dense_decomposition, "same-orbit dense Strassen over Q")
    dense_context = support_gram_chart_context(dense_document)
    dense = build_support_gram_visualization(dense_document, dense_context)
    dense_verified = verify_support_gram_visualization(dense)
    require_equal(dense_verified.support_gram_determinant, 0,
                  "same-orbit dense support-Gram determinant")
    require_equal(dense.statistics.support_gram,
                  tuple(tuple(64 for _ in range(7)) for _ in range(7)),
                  "same-orbit dense support-Gram matrix")
    require(not dense.statistics.wheel_w7.detected,
            "same-orbit dense K7 was mislabeled W7")
    require(sparse.statistics.support_gram_determinant
            != dense.statistics.support_gram_determinant,
            "support-Gram same-orbit non-descent witness disappeared")

    require_rejected(
        lambda: build_support_gram_visualization(sparse_document),  # type: ignore[call-arg]
        label="support-Gram build without explicit ChartContext",
        error=TypeError,
    )
    require_rejected(
        lambda: build_support_gram_visualization(sparse_document, dense_context),
        label="support-Gram source/context mismatch",
        error=SupportGramError,
    )
    for field, bad in (
        ("topology_bridge_status", "CLOSED"),
        ("algorithmic_knot_or_link_invariant", True),
        ("descends_to_algorithm_equivalence", True),
    ):
        forged = copy(sparse)
        object.__setattr__(forged, field, bad)
        require_rejected(
            lambda forged=forged: verify_support_gram_visualization(forged),
            label=f"forged support-Gram {field}",
            error=SupportGramError,
        )
    forged_statistics = copy(sparse.statistics)
    object.__setattr__(forged_statistics, "support_gram_determinant", 18901)
    forged_visualization = copy(sparse)
    object.__setattr__(forged_visualization, "statistics", forged_statistics)
    require_rejected(
        lambda: verify_support_gram_visualization(forged_visualization),
        label="copied visualization with mutated determinant",
        error=SupportGramError,
    )
    forged_nodes = copy(sparse)
    object.__setattr__(forged_nodes, "nodes", sparse.nodes[:-1])
    require_rejected(
        lambda: verify_support_gram_visualization(forged_nodes),
        label="copied visualization with missing renderer node",
        error=SupportGramError,
    )
    forged_digest = copy(sparse.source_identity)
    object.__setattr__(
        forged_digest, "verified_internal_ordered_decomposition_sha256", "0" * 64
    )
    forged_binding = copy(sparse)
    object.__setattr__(forged_binding, "source_identity", forged_digest)
    require_rejected(
        lambda: verify_support_gram_visualization(forged_binding),
        label="copied support-Gram ordered-decomposition digest mutation",
        error=SupportGramError,
    )
    copied_identity = copy(sparse)
    object.__setattr__(copied_identity, "source_identity", dense.source_identity)
    require_rejected(
        lambda: verify_support_gram_visualization(copied_identity),
        label="support-Gram source identity copied from another report",
        error=SupportGramError,
    )
    copied_report = copy(sparse)
    object.__setattr__(copied_report, "intrinsic_report", dense.intrinsic_report)
    require_rejected(
        lambda: verify_support_gram_visualization(copied_report),
        label="support-Gram intrinsic report copied from another source",
        error=SupportGramError,
    )

    class _SupportSchemeDocumentSubclass(SchemeDocument):
        pass

    subclassed_document = _SupportSchemeDocumentSubclass(
        sparse_document.decomposition,
        sparse_document.matrix_format,
        sparse_document.context,
        sparse_document.source,
        sparse_document.lift,
    )
    require_rejected(
        lambda: support_gram_chart_context(subclassed_document),
        label="support-Gram hostile SchemeDocument subclass",
        error=SupportGramError,
    )

    hostile_term = copy(sparse_document.decomposition.terms[0])
    hostile_factors = [list(factor) for factor in hostile_term.factors]
    hostile_factors[0][0] = _HostileInt(hostile_factors[0][0])
    object.__setattr__(
        hostile_term,
        "factors",
        tuple(tuple(factor) for factor in hostile_factors),
    )
    hostile_decomposition = copy(sparse_document.decomposition)
    object.__setattr__(
        hostile_decomposition,
        "terms",
        (hostile_term,) + sparse_document.decomposition.terms[1:],
    )
    hostile_document = copy(sparse_document)
    object.__setattr__(hostile_document, "decomposition", hostile_decomposition)
    require_rejected(
        lambda: support_gram_chart_context(hostile_document),
        label="support-Gram hostile scalar subclass",
        error=SupportGramError,
    )

    class _IdentitySubclass(SchemeDocumentIdentity):
        pass

    subclassed_identity = _IdentitySubclass(
        sparse.source_identity.verified_internal_document_sha256,
        sparse.source_identity.verified_internal_ordered_decomposition_sha256,
        sparse.source_identity.declared_external_source_label,
        sparse.source_identity.declared_external_source_sha256,
        sparse.source_identity.ordered_slot_count,
    )
    hostile_identity = copy(sparse)
    object.__setattr__(hostile_identity, "source_identity", subclassed_identity)
    require_rejected(
        lambda: verify_support_gram_visualization(hostile_identity),
        label="support-Gram hostile source-identity subclass",
        error=SupportGramError,
    )


def _positive_u3_certificate(
    export: object,
    scalars: tuple[Fraction, ...] | None = None,
) -> U3LiftCertificate:
    canonical = verify_u3_lift_export(export)  # type: ignore[arg-type]
    factors = tuple(
        tuple(
            tuple(1 if index in support else 0 for index in range(9))
            for support in term.supports
        )
        for term in canonical.terms
    )
    values = scalars or (Fraction(1),) * canonical.term_count
    return U3LiftCertificate(
        canonical.export_sha256,
        "phase7_exact_returned_fixture",
        factors,  # type: ignore[arg-type]
        values,
        canonical.chart_context,
    )


def check_u3_lift_interface() -> None:
    import u3_lift as module

    require("export_u3_lift_instance" in module.__all__
            and "u3_lift_chart_context" in module.__all__,
            "generic U3 exporter/context helper is not public")
    export = build_naive_u3_lift_export()
    canonical = verify_u3_lift_export(export)
    require_equal(canonical.term_count, 27, "naive U3 exported term count")
    require_equal(canonical.nonzero_term_count, 27, "naive U3 nonzero term count")
    require_equal(canonical.equation_count, 729, "U3 Brent equation count")
    require_equal(canonical.monomial_count, 27, "naive U3 nonzero monomial count")
    require_equal(canonical.variable_count, 108, "naive U3 variable count")
    export_data = canonical.to_data()
    require(export_data["all_729_brent_equations_exported"] is True
            and export_data["all_terms_nonzero"] is True,
            "U3 export omitted completeness/nonzero markers")
    require(export_data["solver_neutral"] is True
            and export_data["general_lift_proved"] is False
            and export_data["unsat_proved"] is False,
            "U3 export made a solver/general-lift/UNSAT overclaim")
    require(export_data["chart_context"] == canonical.chart_context.to_data(),
            "U3 export omitted its full strict ChartContext")
    require_equal(
        tuple(equation.ordinal for equation in canonical.equations),
        tuple(range(729)),
        "U3 equation ordinal coverage",
    )
    require_equal(
        len({equation.coordinate for equation in canonical.equations}),
        729,
        "U3 equation coordinate coverage",
    )
    require_equal(canonical.to_json(), canonical.to_json(),
                  "deterministic U3 export serialization")

    certificate = U3LiftCertificate.for_naive_export(canonical)
    verification = verify_u3_lift_certificate(canonical, certificate)
    require(type(verification) is U3LiftVerification and verification.valid,
            "exact returned U3 certificate did not verify")
    verification_data = verification.to_data()
    require_equal(verification_data["equations_verified"], 729,
                  "returned U3 certificate equation coverage")
    require_equal(verification_data["nonzero_terms_verified"], 27,
                  "returned U3 certificate nonzero coverage")
    require(verification_data["general_lift_proved"] is False
            and verification_data["unsat_proved"] is False,
            "returned U3 certificate escaped its fixture scope")

    absent = run_u3_lift(canonical)
    require(type(absent) is U3SolverUnavailable and absent.certificate is None,
            "missing U3 solver did not return explicit absence")
    absent_data = absent.to_data()
    require(absent_data["solver_absent"] is True
            and absent_data["unsat_proved"] is False
            and absent_data["general_lift_proved"] is False,
            "solver absence was promoted to UNSAT/general lifting")
    solver_result = run_u3_lift(canonical, lambda supplied: certificate)
    require(type(solver_result) is U3LiftVerification and solver_result.valid,
            "U3 returned-certificate solver adapter path failed")

    # A genuine non-canned 29-term source: adding two identical GF(2) terms
    # preserves the source tensor, while exact +1/-1 returned scalars cancel.
    naive_source = naive_decomposition(FORMAT_333, GF2)
    extended_source = Decomposition(
        naive_source.space,
        naive_source.terms + (naive_source.terms[0], naive_source.terms[0]),
    )
    extended_context = u3_lift_chart_context(
        chart_id="phase7-u3-29-term-probe",
        provenance="generated naive-27 plus one cancelling GF(2) duplicate pair",
        support_cap=1,
        coverage_scope="all 29 supplied nonzero terms and all 729 Brent equations",
    )
    extended = export_u3_lift_instance(extended_source, extended_context)
    require_equal(extended.term_count, 29, "generic U3 term count")
    require_equal(extended.equation_count, 729, "generic U3 equation count")
    require_equal(extended.variable_count, 116, "generic U3 variable count")
    require(extended.export_sha256 != canonical.export_sha256,
            "generic U3 export reused the canned naive digest")
    extended_certificate = _positive_u3_certificate(
        extended,
        (Fraction(1),) * 27 + (Fraction(1), Fraction(-1)),
    )
    extended_verification = verify_u3_lift_certificate(
        extended, extended_certificate
    )
    require_equal(extended_verification.nonzero_terms_verified, 29,
                  "generic U3 returned-certificate term coverage")

    at_limit = 1 << 4095
    at_limit_certificate = _positive_u3_certificate(
        extended,
        (Fraction(1),) * 27 + (Fraction(at_limit), Fraction(-at_limit)),
    )
    require(
        verify_u3_lift_certificate(extended, at_limit_certificate).valid,
        "mathematically valid U3 certificate at the 4096-bit scalar ceiling failed",
    )

    def reject_copied_certificate_before_hash(
        forged: U3LiftCertificate,
        label: str,
    ) -> None:
        original_stable = module._stable_sha256
        original_sha256 = module.sha256
        calls: list[str] = []

        def forbidden_hash(*arguments: object, **keywords: object) -> object:
            calls.append("hash")
            raise AssertionError(f"{label} reached hashing before bounded preflight")

        module._stable_sha256 = forbidden_hash
        module.sha256 = forbidden_hash
        try:
            require_rejected(
                lambda: verify_u3_lift_certificate(extended, forged),
                label=label,
                error=U3LiftError,
            )
        finally:
            module._stable_sha256 = original_stable
            module.sha256 = original_sha256
        require_equal(calls, [], f"{label} pre-hash call trace")

    scalar_plus_one = copy(at_limit_certificate)
    oversized_scalars = list(at_limit_certificate.term_scalars)
    oversized_scalars[-1] = Fraction(1 << 4096)
    object.__setattr__(scalar_plus_one, "term_scalars", tuple(oversized_scalars))
    reject_copied_certificate_before_hash(
        scalar_plus_one,
        "copied U3 4097-bit scalar",
    )

    for coefficient, label in (
        (2, "copied U3 coefficient two"),
        (_HostileInt(1), "copied U3 hostile integer coefficient"),
        (1 << 5000, "copied U3 huge integer coefficient"),
    ):
        forged = copy(at_limit_certificate)
        forged_factors = [
            [list(factor) for factor in term]
            for term in at_limit_certificate.factor_coefficients
        ]
        forged_factors[0][0][0] = coefficient
        object.__setattr__(
            forged,
            "factor_coefficients",
            tuple(
                tuple(tuple(factor) for factor in term)
                for term in forged_factors
            ),
        )
        reject_copied_certificate_before_hash(forged, label)

    bad_certificate = copy(certificate)
    factors = list(certificate.factor_coefficients)
    first = [list(factor) for factor in factors[0]]
    first[0][0] = -first[0][0]
    factors[0] = tuple(tuple(factor) for factor in first)  # type: ignore[assignment]
    object.__setattr__(bad_certificate, "factor_coefficients", tuple(factors))
    require_rejected(
        lambda: verify_u3_lift_certificate(canonical, bad_certificate),
        label="mutated returned U3 coefficient",
        error=U3LiftError,
    )
    zero_scalars = list(certificate.term_scalars)
    zero_scalars[0] = Fraction(0)
    zero_scalar_certificate = U3LiftCertificate(
        canonical.export_sha256,
        "phase7_zero_scalar_negative",
        certificate.factor_coefficients,
        tuple(zero_scalars),
        canonical.chart_context,
    )
    require_rejected(
        lambda: verify_u3_lift_certificate(canonical, zero_scalar_certificate),
        label="returned U3 certificate with a zero term scalar",
        error=U3LiftError,
    )
    coefficient_two = [
        [list(factor) for factor in term]
        for term in certificate.factor_coefficients
    ]
    coefficient_two[0][0][canonical.terms[0].supports[0][0]] = 2
    require_rejected(
        lambda: U3LiftCertificate(
            canonical.export_sha256,
            "phase7_coefficient_two_negative",
            tuple(
                tuple(tuple(factor) for factor in term)
                for term in coefficient_two
            ),  # type: ignore[arg-type]
            certificate.term_scalars,
            canonical.chart_context,
        ),
        label="returned U3 factor coefficient outside plus-or-minus one",
        error=U3LiftError,
    )
    off_support_factors = [
        [list(factor) for factor in term]
        for term in certificate.factor_coefficients
    ]
    first_support = set(canonical.terms[0].supports[0])
    off_support_index = next(index for index in range(9) if index not in first_support)
    off_support_factors[0][0][off_support_index] = 1
    off_support_certificate = U3LiftCertificate(
        canonical.export_sha256,
        "phase7_off_support_negative",
        tuple(
            tuple(tuple(factor) for factor in term)
            for term in off_support_factors
        ),  # type: ignore[arg-type]
        certificate.term_scalars,
        canonical.chart_context,
    )
    require_rejected(
        lambda: verify_u3_lift_certificate(canonical, off_support_certificate),
        label="returned U3 certificate with an off-support nonzero",
        error=U3LiftError,
    )
    malformed_scalars = list(certificate.term_scalars)
    malformed_scalars[0] = 1.0  # type: ignore[list-item]
    require_rejected(
        lambda: U3LiftCertificate(
            canonical.export_sha256,
            "phase7_malformed_rational_negative",
            certificate.factor_coefficients,
            tuple(malformed_scalars),  # type: ignore[arg-type]
            canonical.chart_context,
        ),
        label="returned U3 certificate with a floating scalar",
        error=U3LiftError,
    )
    wrong_binding = copy(certificate)
    object.__setattr__(wrong_binding, "export_sha256", "0" * 64)
    require_rejected(
        lambda: verify_u3_lift_certificate(canonical, wrong_binding),
        label="returned U3 certificate bound to a different export",
        error=U3LiftError,
    )
    reordered_export = copy(canonical)
    object.__setattr__(
        reordered_export,
        "source",
        Decomposition(canonical.source.space, tuple(reversed(canonical.source.terms))),
    )
    require_rejected(
        lambda: verify_u3_lift_export(reordered_export),
        label="U3 export whose stored source slot order changed",
        error=U3LiftError,
    )
    forged_export = copy(canonical)
    object.__setattr__(forged_export, "general_lift_proved", True)
    require_rejected(
        lambda: verify_u3_lift_export(forged_export),
        label="U3 export with forged general-lift flag",
        error=U3LiftError,
    )
    class _U3SourceSubclass(Decomposition):
        pass

    subclassed_source = _U3SourceSubclass(naive_source.space, naive_source.terms)
    require_rejected(
        lambda: export_u3_lift_instance(subclassed_source, canonical.chart_context),
        label="subclassed U3 source shell",
        error=U3LiftError,
    )
    class _U3CertificateSubclass(U3LiftCertificate):
        pass

    subclassed_certificate = _U3CertificateSubclass(
        certificate.export_sha256,
        certificate.solver_id,
        certificate.factor_coefficients,
        certificate.term_scalars,
        certificate.chart_context,
    )
    require_rejected(
        lambda: verify_u3_lift_certificate(canonical, subclassed_certificate),
        label="subclassed U3 certificate shell",
        error=U3LiftError,
    )
    class _U3ExportSubclass(U3LiftExport):
        pass

    require_rejected(
        lambda: _U3ExportSubclass(
            canonical.request,
            canonical.source,
            canonical.matrix_format,
            canonical.chart_context,
            canonical.terms,
            canonical.equations,
            canonical.solver_neutral,
            canonical.general_lift_proved,
            canonical.unsat_proved,
        ),
        label="subclassed U3 export shell",
        error=U3LiftError,
    )
    require_rejected(
        lambda: U3LiftRequest(max_terms=257),
        label="U3 request above the hard term resource envelope",
        error=U3LiftError,
    )
    tight_equation_request = U3LiftRequest(max_equations=728)
    require_rejected(
        lambda: build_naive_u3_lift_export(tight_equation_request),
        label="U3 export exceeding its declared equation envelope",
        error=U3LiftError,
    )
    oversized_source = Decomposition(
        naive_source.space,
        (naive_source.terms[0],) * 257,
    )
    require_rejected(
        lambda: export_u3_lift_instance(oversized_source, canonical.chart_context),
        label="U3 source above the hard term ceiling",
        error=U3LiftError,
    )
    zero_term = RankOneTerm(
        naive_source.space,
        (
            (0,) * 9,
            naive_source.terms[0].factors[1],
            naive_source.terms[0].factors[2],
        ),
    )
    zero_source = Decomposition(
        naive_source.space,
        (zero_term,) + naive_source.terms[1:],
    )
    require_rejected(
        lambda: export_u3_lift_instance(zero_source, canonical.chart_context),
        label="U3 source with a zero rank-one factor",
        error=U3LiftError,
    )
    identity3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    shear3 = ((1, 1, 0), (0, 1, 0), (0, 0, 1))
    support_two_source = SandwichWitness(
        FORMAT_333, GF2, shear3, identity3, identity3
    ).apply(naive_source)
    wrong_cap = u3_lift_chart_context(
        chart_id="wrong-u3-cap",
        provenance="negative fixture",
        support_cap=1,
        coverage_scope="negative fixture",
    )
    require_rejected(
        lambda: export_u3_lift_instance(support_two_source, wrong_cap),
        label="U3 source/context support-cap mismatch",
        error=U3LiftError,
    )


def _require_bounded_result_metadata(result: object, label: str) -> None:
    data = result.to_data()  # type: ignore[union-attr]
    context = data["chart_context"]
    require(context["chart_only"] is True
            and context["descends_to_algorithm_equivalence"] is False,
            f"{label} escaped its chart context")
    require(type(context["chart_id"]) is str and bool(context["chart_id"])
            and type(context["provenance"]) is str and bool(context["provenance"]),
            f"{label} omitted chart identity/provenance")
    require(type(data["coverage"]) is dict and type(data["resources"]) is dict,
            f"{label} omitted coverage/resource metadata")
    require(type(data["nonclaims"]) is list and bool(data["nonclaims"]),
            f"{label} omitted explicit nonclaims")


def _brute_syndrome_counts(
    columns: tuple[int, ...],
    target: int,
    max_weight: int,
) -> tuple[int, ...]:
    """Independent tiny oracle: direct subsets, no legacy-interface helpers."""

    counts = []
    for weight in range(max_weight + 1):
        valid = 0
        for selected in combinations(range(len(columns)), weight):
            syndrome = 0
            for index in selected:
                syndrome ^= columns[index]
            valid += syndrome == target
        counts.append(valid)
    return tuple(counts)


def _brute_tensor_mask(factors: tuple[int, ...], base_dimension: int) -> int:
    supports = tuple(
        tuple(index for index in range(base_dimension) if mask >> index & 1)
        for mask in factors
    )
    if any(not support for support in supports):
        return 0
    output = 0
    for coordinates in product(*supports):
        index = 0
        for coordinate in coordinates:
            index = index * base_dimension + coordinate
        output |= 1 << index
    return output


def _brute_tower_counts(
    base_columns: tuple[int, ...],
    base_target: int,
    level: int,
    max_weight: int,
) -> tuple[int, ...]:
    """Materialize a tiny product tower independently, then brute-force it."""

    dimension = max(
        1,
        base_target.bit_length(),
        *(column.bit_length() for column in base_columns),
    )
    product_columns = tuple(
        _brute_tensor_mask(tuple(factors), dimension)
        for factors in product(base_columns, repeat=level)
    )
    product_target = _brute_tensor_mask((base_target,) * level, dimension)
    return _brute_syndrome_counts(product_columns, product_target, max_weight)


def check_bounded_legacy_interfaces() -> None:
    import legacy_interfaces as legacy_module

    dual = bounded_dual_shell()
    require_equal(dual.coverage.examined, 43_744, "bounded dual selected coverage")
    require(dual.coverage.exhaustive_within_selection is True
            and dual.coverage.exhaustive_for_ambient is False,
            "bounded dual scan was mislabeled ambient-exhaustive")
    require_equal(dual.observed_minimum_output_weight, 64,
                  "bounded dual observed witness weight")
    require("exact_dual_distance_or_any_dual_distance_lower_bound" in dual.nonclaims,
            "bounded dual scan falsely implied exact dual distance")
    require_equal(verify_dual_shell_result(dual), dual, "bounded dual verification")
    _require_bounded_result_metadata(dual, "bounded dual shell")
    witness = verify_dual_character_witness(dual.minimum_witness)
    require(type(witness) is DualCharacterWitness
            and witness.input_support_coordinates == (0,)
            and witness.input_word == 1
            and witness.sign == -1
            and witness.output_weight == 64,
            "bounded dual minimum witness is not the reviewed lexicographic minimum")
    witness_data = witness.to_data()
    require(
        witness_data["input_word_hex"] == "0000000000000001"
        and len(witness_data["output_word_hex"]) == 250
        and witness_data["output_word_width_bits"] == 1000,
        "bounded dual witness lacks its exact checkable word encoding",
    )
    from gadget_universe import build_universe

    _, dual_columns, dual_goal, _, *_ = build_universe(2, cap=2)
    independent_row_xor = 0
    for coordinate in witness.input_support_coordinates:
        row = sum(
            1 << column_index
            for column_index, column in enumerate(dual_columns)
            if column >> coordinate & 1
        )
        independent_row_xor ^= row
    independent_character = sum(
        1 << column_index
        for column_index, column in enumerate(dual_columns)
        if (column & witness.input_word).bit_count() & 1
    )
    independent_sign = (
        -1 if (dual_goal & witness.input_word).bit_count() & 1 else 1
    )
    require(
        independent_row_xor == witness.output_word == independent_character
        and witness.output_word.bit_count() == witness.output_weight
        and independent_sign == witness.sign,
        "independent dual witness row-XOR/character/sign/weight verification failed",
    )
    linked_row = next(
        row for row in dual.signed_shell_counts
        if row[0] == len(witness.input_support_coordinates)
        and row[1] == witness.output_weight
    )
    require(linked_row[3] > 0,
            "negative minimum dual witness has no linked signed-shell mass")

    witness_mutations = (
        ("scan_max_input_support", 2),
        ("input_support_coordinates", (1,)),
        ("input_word", 2),
        ("output_word", witness.output_word ^ 1),
        ("sign", 1),
        ("output_weight", 65),
    )
    for field, replacement in witness_mutations:
        forged_witness = copy(witness)
        object.__setattr__(forged_witness, field, replacement)
        forged_shell = copy(dual)
        object.__setattr__(forged_shell, "minimum_witness", forged_witness)
        require_rejected(
            lambda forged_shell=forged_shell: verify_dual_shell_result(forged_shell),
            label=f"dual minimum-witness {field} mutation",
            error=LegacyInterfaceError,
        )

    conservation = exact_conservation_profile((3, 5), 6)
    require_equal(conservation.pair_overlap_weight, 1,
                  "exact conservation overlap")
    require_equal(conservation.parity_lower_bound, 1,
                  "exact conservation lower side")
    require(conservation.tight_cover,
            "exact conservation tight-cover fixture changed")
    require("algorithm_or_quotient_invariant" in conservation.nonclaims,
            "conservation profile was promoted to a quotient invariant")
    require_equal(verify_conservation_result(conservation), conservation,
                  "conservation verification")
    _require_bounded_result_metadata(conservation, "conservation profile")
    strict_conservation = exact_conservation_profile((3, 5, 7), 1)
    require_equal(strict_conservation.coverage_histogram, ((2, 2), (3, 1)),
                  "multiplicity-three conservation profile")
    require_equal(strict_conservation.pair_overlap_weight, 5,
                  "strict conservation overlap")
    require_equal(strict_conservation.parity_lower_bound, 3,
                  "strict conservation lower side")
    require(strict_conservation.tight_cover is False
            and strict_conservation.pair_overlap_weight
            > strict_conservation.parity_lower_bound,
            "multiplicity-three conservation fixture did not make inequality strict")
    require_equal(verify_conservation_result(strict_conservation), strict_conservation,
                  "strict conservation verification")

    lasserre_certificate = RationalLasserreCertificate(
        "one_variable_boolean_nonnegativity",
        1,
        1,
        ((1, Fraction(1)),),
        (),
        (),
        (((1, Fraction(1)),),),
        Fraction(0),
    )
    lasserre = verify_rational_lasserre_certificate(lasserre_certificate)
    require(lasserre.valid and lasserre.claimed_lower_bound == 0,
            "exact rational Lasserre identity did not verify")
    _require_bounded_result_metadata(lasserre, "rational Lasserre verifier")
    require("acceptance_of_floating_point_or_solver_status_output" in lasserre.nonclaims,
            "Lasserre interface accepted numerical output as proof")
    require(
        lasserre.resources.scalar_bits_used == 1
        and lasserre.resources.scalar_bits_limit == MAX_LASSERRE_SCALAR_BITS,
        "Lasserre result omitted exact-scalar resource telemetry",
    )
    require_rejected(
        lambda: RationalLasserreCertificate(
            "floating_fixture", 1, 1,
            ((1, 1.0),), (), (), (), Fraction(0),  # type: ignore[arg-type]
        ),
        label="floating-point Lasserre coefficient",
        error=LegacyInterfaceError,
    )
    bad_lasserre = copy(lasserre_certificate)
    object.__setattr__(bad_lasserre, "claimed_lower_bound", Fraction(1))
    require_rejected(
        lambda: verify_rational_lasserre_certificate(bad_lasserre),
        label="mutated Lasserre lower-bound identity",
        error=LegacyInterfaceError,
    )
    bad_objective = copy(lasserre_certificate)
    object.__setattr__(bad_objective, "objective", ((1, Fraction(2)),))
    require_rejected(
        lambda: verify_rational_lasserre_certificate(bad_objective),
        label="Lasserre problem polynomial changed after digest binding",
        error=LegacyInterfaceError,
    )
    bad_sos = copy(lasserre_certificate)
    object.__setattr__(bad_sos, "sos_polynomials", (((0, Fraction(1)),),))
    require_rejected(
        lambda: verify_rational_lasserre_certificate(bad_sos),
        label="Lasserre SOS polynomial identity mutation",
        error=LegacyInterfaceError,
    )
    ideal_certificate = RationalLasserreCertificate(
        "one_variable_exact_ideal_identity",
        1,
        1,
        ((1, Fraction(1)),),
        (((1, Fraction(1)),),),
        (((0, Fraction(1)),),),
        (),
        Fraction(0),
    )
    require(verify_rational_lasserre_certificate(ideal_certificate).valid,
            "exact Lasserre equality-multiplier fixture did not verify")
    bad_multiplier = copy(ideal_certificate)
    object.__setattr__(
        bad_multiplier,
        "constraint_multipliers",
        (((0, Fraction(2)),),),
    )
    require_rejected(
        lambda: verify_rational_lasserre_certificate(bad_multiplier),
        label="Lasserre equality-multiplier mutation",
        error=LegacyInterfaceError,
    )

    square_root = Fraction((1 << 2048) - 1)
    at_limit_lasserre_certificate = RationalLasserreCertificate(
        "phase7_scalar_bit_ceiling_identity",
        1,
        1,
        ((1, square_root * square_root),),
        (),
        (),
        (((1, square_root),),),
        Fraction(0),
    )
    at_limit_lasserre = verify_rational_lasserre_certificate(
        at_limit_lasserre_certificate
    )
    require(
        at_limit_lasserre.valid
        and at_limit_lasserre.resources.scalar_bits_used
        == MAX_LASSERRE_SCALAR_BITS,
        "valid Lasserre identity at the exact-scalar bit ceiling failed",
    )

    aggregate_limit_certificate = RationalLasserreCertificate(
        "phase7_aggregate_item_ceiling_identity",
        1,
        1,
        (),
        (),
        (),
        ((),) * (MAX_LASSERRE_AGGREGATE_ITEMS - 1),
        Fraction(0),
    )
    aggregate_limit = verify_rational_lasserre_certificate(
        aggregate_limit_certificate
    )
    require(
        aggregate_limit.valid
        and aggregate_limit.resources.peak_used == MAX_LASSERRE_AGGREGATE_ITEMS,
        "valid Lasserre certificate at the aggregate raw-item ceiling failed",
    )

    def reject_lasserre_before_digest_or_product(
        forged: RationalLasserreCertificate,
        label: str,
    ) -> None:
        original_digest = legacy_module._stable_sha256
        original_product = legacy_module._multiply_polynomials
        calls: list[str] = []

        def forbidden(*arguments: object, **keywords: object) -> object:
            calls.append("digest-or-product")
            raise AssertionError(f"{label} crossed the hard storage preflight")

        legacy_module._stable_sha256 = forbidden
        legacy_module._multiply_polynomials = forbidden
        try:
            require_rejected(
                lambda: verify_rational_lasserre_certificate(forged),
                label=label,
                error=LegacyInterfaceError,
            )
        finally:
            legacy_module._stable_sha256 = original_digest
            legacy_module._multiply_polynomials = original_product
        require_equal(calls, [], f"{label} preflight hook trace")

    oversized_scalar = copy(at_limit_lasserre_certificate)
    object.__setattr__(
        oversized_scalar,
        "objective",
        ((1, Fraction(1 << MAX_LASSERRE_SCALAR_BITS)),),
    )
    reject_lasserre_before_digest_or_product(
        oversized_scalar,
        "copied Lasserre scalar one bit above the ceiling",
    )

    aggregate_plus_one = copy(aggregate_limit_certificate)
    object.__setattr__(
        aggregate_plus_one,
        "sos_polynomials",
        aggregate_limit_certificate.sos_polynomials + ((),),
    )
    reject_lasserre_before_digest_or_product(
        aggregate_plus_one,
        "copied Lasserre aggregate raw-item count one above the ceiling",
    )

    class _HostileFraction(Fraction):
        pass

    hostile_fraction = copy(lasserre_certificate)
    object.__setattr__(
        hostile_fraction,
        "objective",
        ((1, _HostileFraction(1, 1)),),
    )
    reject_lasserre_before_digest_or_product(
        hostile_fraction,
        "copied Lasserre hostile Fraction subclass",
    )
    require_rejected(
        lambda: legacy_module._stable_sha256(1 << 20_000),
        label="huge JSON integer digest error wrapping",
        error=LegacyInterfaceError,
    )

    forged_resources = copy(at_limit_lasserre.resources)
    object.__setattr__(forged_resources, "scalar_bits_used", 1)
    forged_telemetry = copy(at_limit_lasserre)
    object.__setattr__(forged_telemetry, "resources", forged_resources)
    require_rejected(
        lambda: forged_telemetry.to_data(),
        label="copied Lasserre scalar telemetry mutation",
        error=LegacyInterfaceError,
    )
    copied_certificate = copy(at_limit_lasserre)
    object.__setattr__(copied_certificate, "certificate", lasserre_certificate)
    require_rejected(
        lambda: copied_certificate.to_data(),
        label="Lasserre verification with a copied foreign certificate",
        error=LegacyInterfaceError,
    )

    filtration_cap1 = phase5_support_filtration_adapter(Q, 1)
    require(filtration_cap1.status == "certified_interval"
            and filtration_cap1.lower_bound == 4
            and filtration_cap1.upper_bound == 8
            and filtration_cap1.certified_exact is False,
            "Q cap-one support-filtration interval changed")
    require_equal(verify_support_filtration_adapter(filtration_cap1), filtration_cap1,
                  "Q cap-one support-filtration verification")
    filtration = phase5_support_filtration_adapter(Q, 2)
    require(filtration.status == "certified_interval"
            and filtration.lower_bound == 4 and filtration.upper_bound == 7
            and filtration.certified_exact is False,
            "Phase-5 support-filtration adapter changed its interval semantics")
    require_equal(verify_support_filtration_adapter(filtration), filtration,
                  "support-filtration adapter verification")
    _require_bounded_result_metadata(filtration, "support-filtration adapter")
    unsupported_filtration = phase5_support_filtration_adapter(Z, 2)
    require(unsupported_filtration.status == "inconclusive"
            and unsupported_filtration.lower_bound is None
            and unsupported_filtration.upper_bound is None,
            "unsupported support-filtration field acquired a bound")
    gf3_filtration = phase5_support_filtration_adapter(BaseRing.prime_field(3), 2)
    require(
        gf3_filtration.status == "certified_interval"
        and gf3_filtration.lower_bound == 4
        and gf3_filtration.upper_bound == 7,
        "GF(3) support-filtration interval changed",
    )
    filtration_cases = (
        filtration_cap1,
        filtration,
        unsupported_filtration,
        gf3_filtration,
    )
    payload_contexts = []
    for case in filtration_cases:
        payload_context_data = case.payload.to_data()["analysis_context"]
        payload_context = AnalysisContext.from_json(payload_context_data)
        require(
            type(case.context.analysis_context) is AnalysisContext
            and type(payload_context) is AnalysisContext
            and case.context.analysis_context.to_json() == payload_context.to_json(),
            "support-filtration top-level context is not exactly its Phase-5 payload context",
        )
        require_equal(
            verify_support_filtration_adapter(case),
            case,
            "support-filtration exact payload-context verification",
        )
        payload_contexts.append(json.dumps(
            payload_context.to_json(), sort_keys=True, separators=(",", ":")
        ))
    require_equal(
        len(set(payload_contexts)),
        len(filtration_cases),
        "Q cap1/Q cap2/Z/GF(3) filtration contexts remain distinct",
    )

    for base, replacement, label in (
        (filtration, filtration_cap1.context, "Q cap-two with Q cap-one context"),
        (unsupported_filtration, gf3_filtration.context,
         "Z inconclusive payload with GF(3) context"),
        (gf3_filtration, filtration.context, "GF(3) payload with Q context"),
    ):
        forged_context = copy(base)
        object.__setattr__(forged_context, "context", replacement)
        require_rejected(
            lambda forged_context=forged_context: verify_support_filtration_adapter(
                forged_context
            ),
            label=label,
            error=LegacyInterfaceError,
        )

    coherent_payload_copy = copy(filtration)
    object.__setattr__(coherent_payload_copy, "payload", filtration_cap1.payload)
    object.__setattr__(
        coherent_payload_copy, "payload_sha256", filtration_cap1.payload_sha256
    )
    object.__setattr__(coherent_payload_copy, "context", filtration_cap1.context)
    require_rejected(
        lambda: verify_support_filtration_adapter(coherent_payload_copy),
        label="coherent Phase-5 payload/digest/context copied across support caps",
        error=LegacyInterfaceError,
    )
    false_exact_seven = copy(filtration)
    object.__setattr__(false_exact_seven, "lower_bound", 7)
    object.__setattr__(false_exact_seven, "upper_bound", 7)
    object.__setattr__(false_exact_seven, "certified_exact", True)
    require_rejected(
        lambda: verify_support_filtration_adapter(false_exact_seven),
        label="false exact support-filtration value seven",
        error=LegacyInterfaceError,
    )

    coset = syndrome_valid_coset((1, 2, 3), 3, max_weight=3)
    coset_oracle = _brute_syndrome_counts((1, 2, 3), 3, 3)
    require_equal(coset_oracle, (0, 1, 1, 0),
                  "independent syndrome-valid toy oracle")
    require_equal(coset.valid_counts, coset_oracle,
                  "syndrome-valid toy counts")
    require(coset.context.population_kind == "syndrome_valid_algorithms"
            and coset.context.syndrome_enforced is True
            and coset.coverage.exhaustive_for_ambient is True,
            "syndrome-valid coset metadata is false")
    require_equal(verify_syndrome_valid_coset(coset), coset,
                  "syndrome-valid coset verification")
    _require_bounded_result_metadata(coset, "syndrome-valid coset")

    tower = syndrome_aware_tower((1, 2), 3, level=2, max_weight=4)
    require_equal(tower.product_point_count, 4, "syndrome tower point count")
    tower_oracle = _brute_tower_counts((1, 2), 3, 2, 4)
    require_equal(tower_oracle, (0, 0, 0, 0, 1),
                  "independent level-two tower oracle")
    require_equal(tower.valid_counts, tower_oracle,
                  "syndrome-aware tower versus independent oracle")
    require(tower.context.population_kind == "syndrome_valid_algorithms"
            and tower.context.syndrome_enforced is True,
            "syndrome-aware tower omitted the target syndrome")
    require_equal(verify_syndrome_aware_tower(tower), tower,
                  "syndrome-aware tower verification")
    _require_bounded_result_metadata(tower, "syndrome-aware tower")

    delsarte = verified_delsarte_negative()
    require(type(delsarte) is DelsarteNegativeResult,
            "Delsarte result uses an extensible shell")
    require_equal(delsarte.certified_lower_bound, 1,
                  "Delsarte negative certified lower bound")
    require_equal(delsarte.underdetermined_from_threshold, 2,
                  "Delsarte underdetermination threshold")
    require(delsarte.counterexample_a1 > 1,
            "Delsarte negative counter-witness disappeared")
    require_equal(verify_delsarte_negative(delsarte), delsarte,
                  "Delsarte negative verification")
    _require_bounded_result_metadata(delsarte, "Delsarte negative result")

    mutations = (
        (dual, "observed_minimum_output_weight", 63, verify_dual_shell_result,
         "dual observed minimum mutation"),
        (conservation, "pair_overlap_weight", 2, verify_conservation_result,
         "conservation overlap mutation"),
        (filtration, "upper_bound", 6, verify_support_filtration_adapter,
         "filtration upper-bound mutation"),
        (coset, "valid_counts", (0, 2, 1, 0), verify_syndrome_valid_coset,
         "syndrome count mutation"),
        (tower, "valid_counts", tuple(reversed(tower.valid_counts)),
         verify_syndrome_aware_tower, "tower count mutation"),
        (delsarte, "certified_lower_bound", 7, verify_delsarte_negative,
         "Delsarte conclusion mutation"),
    )
    for original, field, value, verifier, label in mutations:
        forged = copy(original)
        object.__setattr__(forged, field, value)
        require_rejected(
            lambda forged=forged, verifier=verifier: verifier(forged),
            label=label,
            error=LegacyInterfaceError,
        )

    aliases = legacy_alias_manifest()
    require_equal(tuple(alias.legacy_filename for alias in aliases),
                  tuple(sorted(alias.legacy_filename for alias in aliases)),
                  "legacy alias order")
    required_aliases = {
        "coset_macwilliams.py", "delsarte_lp.py", "geometry_score.py",
        "knot_invariants.py", "laderman_link.py", "lift_check.py",
        "linking_signed.py", "orbit_census.py", "support_filtration.py",
        "terry_form_check.py", "tower_meinardus.py",
    }
    require_equal({alias.legacy_filename for alias in aliases}, required_aliases,
                  "closed legacy alias inventory")
    require(all(alias.prohibited_claims for alias in aliases),
            "legacy alias omitted prohibited claims")

    require_rejected(
        lambda: bounded_dual_shell(max_input_support=4),
        label="dual scan above the hard support ceiling",
        error=LegacyInterfaceError,
    )
    require_rejected(
        lambda: syndrome_valid_coset((1,) * 1025, 1, max_weight=1),
        label="syndrome coset above its column ceiling",
        error=LegacyInterfaceError,
    )
    require_rejected(
        lambda: syndrome_aware_tower((1, 2, 3), 1, level=4, max_weight=1),
        label="syndrome tower above its level ceiling",
        error=LegacyInterfaceError,
    )


def _check_unlabeled_reconstruction_endpoint(text: str) -> None:
    markers = (
        "`RR-P2-UNLABELED-K33-RECONSTRUCTION`",
        "isomorphism class of an unlabeled simultaneous factor-matroid triple",
        "distinguished element",
        "three induced colored matchings",
        "colored `K_{3,3}`",
        "every simultaneous ground-set isomorphism",
        "every legal factor permutation",
        "exact counterexample or automorphism obstruction",
        "complete rank-oracle and isomorphism inputs",
        "all relevant isomorphisms and automorphisms",
        "mutation fixture",
        "named or labeled Strassen fixture",
        "preselected `M1` or labels",
        "already-theta-shaped data",
        "selected automorphism samples",
    )
    for marker in markers:
        require(marker in text,
                f"research registry omitted unlabeled-reconstruction boundary {marker!r}")


def check_research_registry() -> None:
    path = ROOT / "research-registry.md"
    require(path.is_file(), "research registry is missing")
    raw = path.read_bytes()
    require(len(raw) < 100_000, "research registry exceeds its reviewable byte cap")
    text = raw.decode("utf-8")
    lower = text.lower()
    require("status: **open-endpoint registry**" in lower,
            "research registry does not declare its OPEN role")
    require("## prohibited completion shortcuts" in lower,
            "research registry omitted prohibited shortcuts")
    claims = json.loads((ROOT / "claims_registry.json").read_text(encoding="utf-8"))
    open_claims = {
        item["id"] for item in claims["claims"] if item["status"] == "open"
    }
    require_equal(open_claims, {
        "P0-SIGNED-GRAM-DESCENT", "P0-CENSUS-SCOPE", "P0-KNOT-BRIDGE",
        "P0-RATIONAL-NORMAL-FORM", "P0-DEFORMATION-SCOPE",
    }, "live open-claim inventory")
    for claim_id in open_claims:
        require(claim_id in text, f"research registry omitted live claim {claim_id}")

    phase5_nodes = (
        "P5-RANK7-CASE-EXHAUSTION", "P5-GENERALIZED-THETA-ONLY",
        "P5-PROJECTIVE-REALIZATION-RIGIDITY",
        "P5-SCALAR-UNIQUENESS-ALL-REALIZATIONS",
        "P5-RLE6-EXHAUSTIVE-INFEASIBILITY",
        "P5-UNIVERSAL-SUBSTITUTION-ELIMINATION",
        "P5-INTRINSIC-RANK7-LOWER-BOUND", "P5-SUPPORT-CAP2-EXACT-VALUE",
        "P5-GLOBAL-STRASSEN-CLASSIFICATION",
    )
    for research_id in phase5_nodes:
        require(research_id in text,
                f"research registry omitted optional theorem node {research_id}")
    for boundary in (
        "## Phase-4 boundary", "## Phase-6 boundary",
        "P4-MATH-FINAL", "P6-MATH-FINAL", "block-26",
    ):
        require(boundary in text, f"research registry omitted boundary {boundary!r}")

    section15_markers = (
        "canonical sparse-chart theorem / global rational quotient normal form",
        "global Strassen matroid/realization/scalar classification",
        "intrinsic impossibility certificate for six or fewer terms",
        "bounded-support theorem and general rational/algebraic lifting",
        "PROP/Reidemeister completeness and embedded link construction",
        "minimal higher-syzygy resolution beyond the fixed presentation",
        "useful new degenerations / general orbit-closure decision",
        "complete valid-algorithm/moduli and syndrome-aware tower censuses",
        "full dual shells, numerical Lasserre bounds, new lower-bound certificates",
        "completeness of stratified invariants and Conjecture TK",
    )
    for marker in section15_markers:
        require(marker in text, f"research registry omitted Plan-4 seed {marker!r}")
    for boundary in (
        "RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION",
        "RR-P7-COMPLETE-DUAL-SHELLS", "RR-P7-EXACT-LASSERRE-BOUND",
        "RR-P7-NEW-SUBSTITUTION-LOWER-BOUND", "RR-P7-SYNDROME-TOWER-CENSUS",
        "RR-P7-TOWER-ASYMPTOTICS", "RR-P7-SIGNED-INTEGRAL-KERNELS",
        "RR-P7-Z4-HULL", "RR-FOUNDATION-INVARIANT-COMPLETENESS",
        "RR-FOUNDATION-TK",
    ):
        require(boundary in text, f"research registry omitted endpoint {boundary}")
    for shortcut in (
        "numerical SDP", "Jacobian-nullity", "finite-field normal form",
        "support cap assumed as a theorem", "syndrome-free subset counts",
        "de Groote uniqueness", "fixed finite higher-relation kernel",
    ):
        require(shortcut in text,
                f"research registry omitted prohibited shortcut {shortcut!r}")
    _check_unlabeled_reconstruction_endpoint(text)
    require_rejected(
        lambda: _check_unlabeled_reconstruction_endpoint(text.replace(
            "`RR-P2-UNLABELED-K33-RECONSTRUCTION`", "`REMOVED-ENDPOINT`",
        )),
        label="research registry without the unlabeled K3,3 endpoint",
    )


def check_operational_contract() -> None:
    reusable = (
        "chart_context.py", "intrinsic_report.py", "u3_lift.py",
        "legacy_interfaces.py", "support_gram.py",
    )
    forbidden_imports = {
        "httpx", "pickle", "requests", "shelve", "socket", "subprocess", "urllib",
    }
    forbidden_name_calls = {"compile", "eval", "exec", "open", "__import__"}
    forbidden_attribute_calls = {
        "open", "remove", "rmdir", "system", "unlink", "write_bytes", "write_text",
    }
    for filename in reusable:
        path = ROOT / filename
        require(path.is_file(), f"Phase-7 source is missing: {filename}")
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=filename)
        require(not any(isinstance(node, ast.Assert) for node in ast.walk(tree)),
                f"{filename} uses assert for a claim gate")
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                require(not any(alias.name.split(".")[0] in forbidden_imports
                                for alias in node.names),
                        f"{filename} imports a forbidden unsafe module")
            elif isinstance(node, ast.ImportFrom) and node.module is not None:
                require(node.module.split(".")[0] not in forbidden_imports,
                        f"{filename} imports a forbidden unsafe module")
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    name = node.func.id
                    forbidden = forbidden_name_calls
                elif isinstance(node.func, ast.Attribute):
                    name = node.func.attr
                    forbidden = forbidden_attribute_calls
                else:
                    name = ""
                    forbidden = set()
                require(name not in forbidden,
                        f"{filename} contains forbidden call {name!r}")

    import_statement = (
        "import chart_context, intrinsic_report, u3_lift, legacy_interfaces, support_gram"
    )
    for optimized in (False, True):
        with TemporaryDirectory(prefix="phase7-import-") as temp_name:
            environment = dict(os.environ)
            environment["PYTHONPATH"] = str(ROOT)
            environment["PYTHONDONTWRITEBYTECODE"] = "1"
            command = [sys.executable, "-B"]
            if optimized:
                command.append("-O")
            command.extend(("-c", import_statement))
            before = tuple(Path(temp_name).iterdir())
            completed = subprocess.run(
                command,
                cwd=temp_name,
                env=environment,
                check=False,
                capture_output=True,
                text=True,
                timeout=20,
            )
            after = tuple(Path(temp_name).iterdir())
        mode = "optimized" if optimized else "normal"
        require_equal(completed.returncode, 0, f"Phase-7 {mode} import return code")
        require_equal(completed.stdout, "", f"Phase-7 {mode} import stdout")
        require_equal(completed.stderr, "", f"Phase-7 {mode} import stderr")
        require_equal(after, before, f"Phase-7 {mode} import filesystem effects")


def run() -> None:
    check_chart_context_manifest()
    print("phase7 strict chart contexts and complete support manifest [ok]")
    check_intrinsic_chart_source_binding()
    print("phase7 direct intrinsic chart source binding and mutation gates [ok]")
    check_support_gram_visualization()
    print("phase7 intrinsic-first support-Gram visualization/nonclaims [ok]")
    check_u3_lift_interface()
    print("phase7 bounded generic U3 exporter and exact returned certificate [ok]")
    check_bounded_legacy_interfaces()
    print("phase7 bounded dual/certificate/filtration/coset/tower interfaces [ok]")
    check_research_registry()
    print("phase7 research registry boundaries and completion evidence [ok]")
    check_operational_contract()
    print("phase7 mutation, resource, import-silence, no-write, and safety gates [ok]")
    print("PHASE 7 CHECKS PASS")


if __name__ == "__main__":
    try:
        run()
    except (VerificationError, ChartContextError, SupportGramError,
            U3LiftError, LegacyInterfaceError) as exc:
        print(f"PHASE 7 CHECKS FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
