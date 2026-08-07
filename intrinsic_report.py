"""Mandatory intrinsic-first reports for matrix-multiplication algorithms.

The report schema is an ordered list of sections.  Coordinate-chart statistics
are optional and, when requested, must be the final section.  This structural
rule prevents support diagnostics from being presented before (or as if they
were) the data that descends through the declared equivalence action.
"""

from __future__ import annotations

from dataclasses import dataclass
import argparse
import json
from math import isfinite

from chart_context import (
    ChartContext,
    ChartContextError,
    SchemeDocumentIdentity,
    canonical_analysis_context,
    canonical_scheme_document,
    chart_context_from_data,
    scheme_document_identity,
)
from intrinsic import (
    IntrinsicError,
    RESEARCH_BOUNDARIES,
    equal_matroid_different_realization_fixture,
    factor_matroid_triple,
    labeled_strassen_k33,
    oriented_circuit_triple,
    quiver_data,
)
from scheme_io import SchemeDocument, canonical_matrix_format, load_scheme
from tensor_scheme import AnalysisContext


INTRINSIC_SECTION_PREFIX = (
    "analysis_context",
    "factor_matroids",
    "quiver",
    "oriented_circuits",
)
INTRINSIC_SECTION_SUFFIX = (
    "labeled_fixture_facts",
    "realization_boundary_fixture",
    "research_boundaries",
)
CHART_SECTION = "chart_statistics"
MAX_REPORT_JSON_NODES = 250_000
MAX_REPORT_TEXT_LENGTH = 16_384


class IntrinsicReportError(ValueError):
    """An intrinsic report has invalid ordering or mislabeled chart data."""


def _intrinsic_chart_provenance(identity: SchemeDocumentIdentity) -> str:
    return (
        "verified_internal_document_sha256="
        f"{identity.verified_internal_document_sha256}; "
        "verified_internal_ordered_decomposition_sha256="
        f"{identity.verified_internal_ordered_decomposition_sha256}; "
        "declared_external_source_sha256="
        f"{identity.declared_external_source_sha256}; external source bytes not reverified"
    )


def intrinsic_chart_context(document: object) -> ChartContext:
    """Derive the strict context for the optional direct chart-statistics section."""

    try:
        canonical = canonical_scheme_document(document)
        identity = scheme_document_identity(canonical)
        support_cap = max((
            sum(not canonical.ring.is_zero(coefficient) for coefficient in factor)
            for term in canonical.decomposition.terms
            for factor in term.factors
        ), default=1)
        analysis = canonical_analysis_context(AnalysisContext(
            base_ring=canonical.ring.label,
            characteristic=canonical.ring.characteristic,
            rank_kind="ordered representative slots for intrinsic-first chart statistics",
            matrix_format=canonical_matrix_format(canonical.matrix_format),
            coefficient_locus=canonical.context.coefficient_locus,
            support_locus=(
                "nonzero coefficients in the declared source coordinate bases"
            ),
            term_locus=canonical.context.term_locus,
            equivalence_group="fixed representative chart only; no quotient action",
            relation_kind="optional final representative support statistics",
        ))
        return ChartContext(
            analysis,
            (
                "intrinsic-chart-"
                f"{identity.verified_internal_ordered_decomposition_sha256[:16]}"
            ),
            _intrinsic_chart_provenance(identity),
            max(support_cap, 1),
            "representative_support",
            f"all {identity.ordered_slot_count} ordered slots of the supplied source",
            True,
            False,
        )
    except ChartContextError as exc:
        raise IntrinsicReportError("intrinsic chart context source is malformed") from exc


def _canonical_json_value(
    value: object,
    label: str,
    counter: list[int],
) -> object:
    """Copy one exact JSON value under a hard aggregate-node ceiling."""

    counter[0] += 1
    if counter[0] > MAX_REPORT_JSON_NODES:
        raise IntrinsicReportError("report section exceeds the aggregate JSON-node ceiling")
    if value is None or type(value) in {bool, int}:
        return value
    if type(value) is float:
        if not isfinite(value):
            raise IntrinsicReportError(f"{label} contains a non-finite float")
        return value
    if type(value) is str:
        if len(value) > MAX_REPORT_TEXT_LENGTH:
            raise IntrinsicReportError(f"{label} contains overlong text")
        return value
    if type(value) is list:
        if len(value) > MAX_REPORT_JSON_NODES - counter[0]:
            raise IntrinsicReportError("report section exceeds the aggregate JSON-node ceiling")
        return [
            _canonical_json_value(item, f"{label}[{index}]", counter)
            for index, item in enumerate(value)
        ]
    if type(value) is dict:
        if len(value) > MAX_REPORT_JSON_NODES - counter[0]:
            raise IntrinsicReportError("report section exceeds the aggregate JSON-node ceiling")
        rebuilt: dict[str, object] = {}
        for key, item in value.items():
            if type(key) is not str or not key or len(key) > MAX_REPORT_TEXT_LENGTH:
                raise IntrinsicReportError(f"{label} contains a malformed exact string key")
            rebuilt[key] = _canonical_json_value(item, f"{label}.{key}", counter)
        return rebuilt
    raise IntrinsicReportError(f"{label} contains noncanonical JSON storage")


def _canonical_section(value: object) -> "ReportSection":
    if type(value) is not ReportSection:
        raise IntrinsicReportError("report sections require the exact ReportSection type")
    try:
        return ReportSection(value.name, value.data)
    except IntrinsicReportError:
        raise
    except (AttributeError, TypeError, ValueError, OverflowError, RecursionError) as exc:
        raise IntrinsicReportError("report section storage is malformed") from exc


@dataclass(frozen=True)
class ReportSection:
    name: str
    data: dict[str, object]

    def __post_init__(self) -> None:
        if (type(self.name) is not str or not self.name.strip()
                or len(self.name) > MAX_REPORT_TEXT_LENGTH):
            raise IntrinsicReportError("report section name must be bounded exact text")
        if type(self.data) is not dict:
            raise IntrinsicReportError("report section data must be an exact dictionary")
        try:
            data = _canonical_json_value(self.data, self.name, [0])
        except IntrinsicReportError:
            raise
        except (AttributeError, TypeError, ValueError, OverflowError, RecursionError) as exc:
            raise IntrinsicReportError("report section data is malformed") from exc
        if type(data) is not dict:
            raise IntrinsicReportError("report section root must remain an exact dictionary")
        object.__setattr__(self, "data", data)

    def to_data(self) -> dict[str, object]:
        canonical = _canonical_section(self)
        return {"name": canonical.name, "data": canonical.data}


def _derive_report_sections(
    document: SchemeDocument,
    *,
    include_chart_statistics: bool,
) -> tuple[ReportSection, ...]:
    """Derive every retained section from one already-canonical source."""

    decomposition = document.decomposition
    matroids = factor_matroid_triple(decomposition)
    try:
        oriented: dict[str, object] = oriented_circuit_triple(
            decomposition
        ).to_data()
    except IntrinsicError as exc:
        oriented = {
            "kind": "joint_oriented_circuit_triple",
            "available": False,
            "reason": str(exc),
            "independent_factor_normalization": False,
        }
    try:
        labeled_fixture: dict[str, object] = {
            "available": True,
            "fixture": labeled_strassen_k33(matroids).to_data(),
        }
    except IntrinsicError as exc:
        labeled_fixture = {
            "available": False,
            "reason": str(exc),
            "scope": "labeled_fixture_test_only",
            "unlabeled_reconstruction": "OPEN",
        }
    sections = [
        ReportSection("analysis_context", {
            "context": document.context.to_json(),
            "source": document.source.to_json(),
            "lift": document.lift.to_json(),
            "matrix_format": document.matrix_format.to_json(),
        }),
        ReportSection("factor_matroids", matroids.to_data()),
        ReportSection(
            "quiver",
            quiver_data(decomposition, document.matrix_format).to_data(),
        ),
        ReportSection("oriented_circuits", oriented),
        ReportSection("labeled_fixture_facts", labeled_fixture),
        ReportSection(
            "realization_boundary_fixture",
            equal_matroid_different_realization_fixture().to_data(),
        ),
        ReportSection("research_boundaries", {
            "questions": [dict(item) for item in RESEARCH_BOUNDARIES],
            "intrinsic_tuple_claimed_complete": False,
        }),
    ]
    if include_chart_statistics:
        # Lazy import preserves the intrinsic core's chart-independence unless
        # the optional final representative section is explicitly requested.
        from chart_statistics import chart_statistics

        chart_data = chart_statistics(decomposition).to_data()
        chart_data["chart_context"] = intrinsic_chart_context(document).to_data()
        chart_data["source_binding"] = scheme_document_identity(document).to_data()
        sections.append(ReportSection(CHART_SECTION, chart_data))
    return tuple(sections)


def _section_key(value: object) -> tuple[str, str]:
    section = _canonical_section(value)
    try:
        payload = json.dumps(
            section.data,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        )
    except (AttributeError, TypeError, ValueError, OverflowError, RecursionError) as exc:
        raise IntrinsicReportError("report section canonical encoding failed") from exc
    return section.name, payload


@dataclass(frozen=True)
class IntrinsicReport:
    sections: tuple[ReportSection, ...]
    intrinsic_first: bool = True
    source: SchemeDocument | None = None

    def __post_init__(self) -> None:
        if type(self.intrinsic_first) is not bool or self.intrinsic_first is not True:
            raise IntrinsicReportError("algorithm reports must be intrinsic-first")
        if type(self.sections) is not tuple:
            raise IntrinsicReportError("report sections must use an exact tuple")
        if any(type(section) is not ReportSection for section in self.sections):
            raise IntrinsicReportError("report sections require exact ReportSection shells")
        sections = tuple(_canonical_section(section) for section in self.sections)
        names = tuple(section.name for section in sections)
        required = INTRINSIC_SECTION_PREFIX + INTRINSIC_SECTION_SUFFIX
        if names[:len(required)] != required:
            raise IntrinsicReportError(
                f"report must begin with intrinsic sections {required!r}"
            )
        if len(set(names)) != len(names):
            raise IntrinsicReportError("report section names must be unique")
        if CHART_SECTION in names:
            if names[-1] != CHART_SECTION:
                raise IntrinsicReportError("chart statistics must be the final report section")
            chart_data = sections[-1].data
            if chart_data.get("chart_only") is not True:
                raise IntrinsicReportError("chart report section must carry chart_only=true")
            try:
                context = chart_context_from_data(chart_data.get("chart_context"))
                identity = SchemeDocumentIdentity.from_data(
                    chart_data.get("source_binding")
                )
            except ChartContextError as exc:
                raise IntrinsicReportError(
                    "chart report section lacks a strict source binding"
                ) from exc
            if (context.chart_id != "intrinsic-chart-"
                    f"{identity.verified_internal_ordered_decomposition_sha256[:16]}"
                    or context.provenance != _intrinsic_chart_provenance(identity)
                    or context.coverage_scope !=
                    f"all {identity.ordered_slot_count} ordered slots of the supplied source"):
                raise IntrinsicReportError(
                    "chart report context disagrees with its verified source binding"
                )
        if any(name not in required + (CHART_SECTION,) for name in names):
            raise IntrinsicReportError("report contains an undeclared section")
        try:
            source = canonical_scheme_document(self.source)
        except ChartContextError as exc:
            raise IntrinsicReportError(
                "intrinsic report must retain an exact canonical SchemeDocument"
            ) from exc
        try:
            expected = _derive_report_sections(
                source,
                include_chart_statistics=CHART_SECTION in names,
            )
            stored_key = tuple(_section_key(section) for section in sections)
            expected_key = tuple(_section_key(section) for section in expected)
        except IntrinsicReportError:
            raise
        except (IntrinsicError, AttributeError, TypeError, ValueError,
                OverflowError, RecursionError) as exc:
            raise IntrinsicReportError(
                "intrinsic report source-derived reconstruction failed"
            ) from exc
        if stored_key != expected_key:
            raise IntrinsicReportError(
                "intrinsic report sections do not all recompute from the retained source"
            )
        object.__setattr__(self, "sections", expected)
        object.__setattr__(self, "source", source)

    @property
    def section_order(self) -> tuple[str, ...]:
        return tuple(section.name for section in self.sections)

    def to_data(self) -> dict[str, object]:
        canonical = _canonical_report(self)
        return {
            "kind": "matrix_multiplication_intrinsic_report",
            "schema_version": 1,
            "intrinsic_first": True,
            "section_order": list(canonical.section_order),
            "sections": [section.to_data() for section in canonical.sections],
        }

    def dumps(self, *, indent: int | None = 2) -> str:
        return json.dumps(self.to_data(), indent=indent, sort_keys=True,
                          separators=(",", ":") if indent is None else None)


def _canonical_report(value: object) -> IntrinsicReport:
    if type(value) is not IntrinsicReport:
        raise IntrinsicReportError("report verifier requires the exact IntrinsicReport type")
    try:
        return IntrinsicReport(
            value.sections,
            value.intrinsic_first,
            value.source,
        )
    except IntrinsicReportError:
        raise
    except (AttributeError, TypeError, ValueError, OverflowError, RecursionError) as exc:
        raise IntrinsicReportError("intrinsic report storage is malformed") from exc


def build_intrinsic_report(
    document: SchemeDocument,
    *,
    include_chart_statistics: bool = False,
) -> IntrinsicReport:
    """Build the only public algorithm-analysis report, intrinsic sections first."""

    if type(include_chart_statistics) is not bool:
        raise IntrinsicReportError("chart-statistics opt-in must be an exact boolean")
    try:
        canonical = canonical_scheme_document(document)
    except ChartContextError as exc:
        raise IntrinsicReportError("report construction requires an exact SchemeDocument") from exc
    try:
        sections = _derive_report_sections(
            canonical,
            include_chart_statistics=include_chart_statistics,
        )
        return IntrinsicReport(sections, True, canonical)
    except IntrinsicReportError:
        raise
    except (IntrinsicError, AttributeError, TypeError, ValueError,
            OverflowError, RecursionError) as exc:
        raise IntrinsicReportError("intrinsic report derivation failed") from exc


def _main() -> int:
    parser = argparse.ArgumentParser(
        description="emit an intrinsic-first report for a strict scheme document"
    )
    parser.add_argument("scheme", help="path to a strict scheme JSON document")
    parser.add_argument(
        "--include-chart-statistics",
        action="store_true",
        help="append chart-only support diagnostics as the final section",
    )
    arguments = parser.parse_args()
    report = build_intrinsic_report(
        load_scheme(arguments.scheme),
        include_chart_statistics=arguments.include_chart_statistics,
    )
    print(report.dumps())
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())


__all__ = [
    "CHART_SECTION", "INTRINSIC_SECTION_PREFIX", "INTRINSIC_SECTION_SUFFIX",
    "IntrinsicReport", "IntrinsicReportError", "ReportSection",
    "build_intrinsic_report", "intrinsic_chart_context",
]
