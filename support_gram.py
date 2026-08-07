"""Renderer-neutral support-Gram visualization with an intrinsic-first report.

This module replaces the historical knot/linking names for executable use.
It constructs no embedded link, verifies no Reidemeister correspondence, and
claims no quotient invariant.  The public report begins with the established
intrinsic sections and appends this representative-level visualization last.
"""

from __future__ import annotations

from dataclasses import dataclass
import json

from chart_context import (
    ChartContext,
    ChartContextError,
    SchemeDocumentIdentity,
    canonical_analysis_context,
    canonical_chart_context,
    canonical_scheme_document,
    canonical_scheme_document_identity,
    scheme_document_identity,
)
from chart_statistics import ChartStatistics, chart_statistics
from intrinsic import MAX_EXACT_GROUND_SIZE
from intrinsic_report import (
    CHART_SECTION,
    IntrinsicReport,
    build_intrinsic_report,
)
from scheme_io import (
    SchemeDocument,
    canonical_matrix_format,
)
from tensor_scheme import AnalysisContext


MAX_VISUALIZATION_NODES = MAX_EXACT_GROUND_SIZE
MAX_VISUALIZATION_EDGES = MAX_VISUALIZATION_NODES * (MAX_VISUALIZATION_NODES - 1) // 2
MAX_VISUALIZATION_TEXT_LENGTH = 512
VISUALIZATION_SCHEMA_VERSION = 1
LEGACY_VISUALIZATION_ALIASES = (
    "knot_invariants.py",
    "linking_signed.py",
    "laderman_link.py",
)
NON_QUOTIENT_QUANTITIES = (
    "rho",
    "support_gram_determinant",
    "wheel_W7",
    "conservation_profile",
)


class SupportGramError(ValueError):
    """A support-Gram visualization or its source is malformed."""


def _bounded_text(value: object, label: str) -> str:
    if (type(value) is not str or not value.strip()
            or len(value) > MAX_VISUALIZATION_TEXT_LENGTH):
        raise SupportGramError(f"{label} must be a nonempty bounded exact string")
    return value


def _require_exact_document_storage(value: object) -> SchemeDocument:
    """Round-trip a document after rejecting every extensible storage shell."""

    try:
        rebuilt = canonical_scheme_document(value)
    except ChartContextError as exc:
        raise SupportGramError("visualization requires an exact SchemeDocument") from exc
    if len(rebuilt.decomposition.terms) > MAX_VISUALIZATION_NODES:
        raise SupportGramError(
            f"visualization source exceeds the {MAX_VISUALIZATION_NODES}-slot intrinsic cap"
        )
    return rebuilt


def support_gram_chart_context(document: object) -> ChartContext:
    """Derive the sole accepted strict context for a visualization source."""

    canonical = _require_exact_document_storage(document)
    try:
        identity = scheme_document_identity(canonical)
    except ChartContextError as exc:
        raise SupportGramError("visualization source identity failed") from exc
    support_cap = 1
    if canonical.decomposition.terms:
        support_cap = max(
            sum(not canonical.ring.is_zero(value) for value in factor)
            for term in canonical.decomposition.terms
            for factor in term.factors
        )
        support_cap = max(support_cap, 1)
    analysis = canonical_analysis_context(AnalysisContext(
        base_ring=canonical.ring.label,
        characteristic=canonical.ring.characteristic,
        rank_kind="ordered representative slots for support-Gram visualization",
        matrix_format=canonical_matrix_format(canonical.matrix_format),
        coefficient_locus=canonical.context.coefficient_locus,
        support_locus="nonzero coefficients in the declared source coordinate bases",
        term_locus=canonical.context.term_locus,
        equivalence_group="fixed representative chart only; no quotient action",
        relation_kind="renderer-neutral representative support visualization",
    ))
    return ChartContext(
        analysis,
        (
            "support-gram-"
            f"{identity.verified_internal_ordered_decomposition_sha256[:16]}"
        ),
        (
            "verified_internal_document_sha256="
            f"{identity.verified_internal_document_sha256}; "
            "verified_internal_ordered_decomposition_sha256="
            f"{identity.verified_internal_ordered_decomposition_sha256}; "
            "declared_external_source_sha256="
            f"{identity.declared_external_source_sha256}; external source bytes not reverified"
        ),
        support_cap,
        "representative_support",
        f"all {identity.ordered_slot_count} ordered slots of the supplied source",
        True,
        False,
    )


@dataclass(frozen=True)
class SupportGramNode:
    label: str
    factor_support_sizes: tuple[int, ...]
    expanded_support_size: int

    def __post_init__(self) -> None:
        label = _bounded_text(self.label, "support-Gram node label")
        if (type(self.factor_support_sizes) is not tuple
                or len(self.factor_support_sizes) != 3
                or any(type(item) is not int or item < 0
                       for item in self.factor_support_sizes)
                or type(self.expanded_support_size) is not int
                or self.expanded_support_size < 0):
            raise SupportGramError("support-Gram node storage is malformed")
        product = 1
        for size in self.factor_support_sizes:
            product *= size
        if product != self.expanded_support_size:
            raise SupportGramError("support-Gram node expansion size is inconsistent")
        object.__setattr__(self, "label", label)

    def to_data(self) -> dict[str, object]:
        node = _canonical_node(self)
        return {
            "label": node.label,
            "factor_support_sizes": list(node.factor_support_sizes),
            "expanded_support_size": node.expanded_support_size,
        }


def _canonical_node(value: object) -> SupportGramNode:
    if type(value) is not SupportGramNode:
        raise SupportGramError("visualization node requires its exact type")
    try:
        return SupportGramNode(
            value.label, value.factor_support_sizes, value.expanded_support_size
        )
    except SupportGramError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise SupportGramError("visualization node storage is malformed") from exc


@dataclass(frozen=True)
class SupportGramEdge:
    left: str
    right: str
    overlap: int

    def __post_init__(self) -> None:
        left = _bounded_text(self.left, "support-Gram edge left label")
        right = _bounded_text(self.right, "support-Gram edge right label")
        if left >= right:
            raise SupportGramError("support-Gram edge labels must be canonically ordered")
        if type(self.overlap) is not int or self.overlap <= 0:
            raise SupportGramError("support-Gram edge overlap must be a positive integer")
        object.__setattr__(self, "left", left)
        object.__setattr__(self, "right", right)

    def to_data(self) -> dict[str, object]:
        edge = _canonical_edge(self)
        return {"left": edge.left, "right": edge.right, "overlap": edge.overlap}


def _canonical_edge(value: object) -> SupportGramEdge:
    if type(value) is not SupportGramEdge:
        raise SupportGramError("visualization edge requires its exact type")
    try:
        return SupportGramEdge(value.left, value.right, value.overlap)
    except SupportGramError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise SupportGramError("visualization edge storage is malformed") from exc


def _expected_geometry(
    statistics: ChartStatistics,
) -> tuple[tuple[SupportGramNode, ...], tuple[SupportGramEdge, ...]]:
    nodes = tuple(SupportGramNode(
        item.ground_label,
        item.factor_support_sizes,
        item.expanded_support_size,
    ) for item in statistics.support_types)
    label_to_index = {label: index for index, label in enumerate(statistics.ground_labels)}
    edges = tuple(sorted((
        SupportGramEdge(
            min(left, right),
            max(left, right),
            statistics.support_gram[label_to_index[left]][label_to_index[right]],
        )
        for left, right in statistics.positive_overlap_edges
    ), key=lambda edge: (edge.left, edge.right)))
    if len(edges) > MAX_VISUALIZATION_EDGES:
        raise SupportGramError("support-Gram edge count exceeds the hard ceiling")
    return nodes, edges


def _report_key(value: object) -> str:
    if type(value) is not IntrinsicReport:
        raise SupportGramError("visualization requires the exact IntrinsicReport type")
    try:
        return value.dumps(indent=None)
    except (TypeError, ValueError, AttributeError) as exc:
        raise SupportGramError("intrinsic report serialization failed") from exc


def _statistics_key(value: object) -> str:
    if type(value) is not ChartStatistics:
        raise SupportGramError("visualization requires the exact ChartStatistics type")
    try:
        return json.dumps(
            value.to_data(), sort_keys=True, separators=(",", ":"), allow_nan=False
        )
    except (TypeError, ValueError, AttributeError) as exc:
        raise SupportGramError("chart-statistics serialization failed") from exc


@dataclass(frozen=True)
class SupportGramVisualization:
    source: SchemeDocument
    chart_context: ChartContext
    source_identity: SchemeDocumentIdentity
    intrinsic_report: IntrinsicReport
    statistics: ChartStatistics
    nodes: tuple[SupportGramNode, ...]
    edges: tuple[SupportGramEdge, ...]
    intrinsic_first: bool = True
    chart_only: bool = True
    descends_to_algorithm_equivalence: bool = False
    topology_bridge_status: str = "OPEN"
    embedded_link_constructed: bool = False
    reidemeister_bridge_verified: bool = False
    algorithmic_knot_or_link_invariant: bool = False

    def __post_init__(self) -> None:
        source = _require_exact_document_storage(self.source)
        context = canonical_chart_context(self.chart_context)
        expected_context = support_gram_chart_context(source)
        if context.to_data() != expected_context.to_data():
            raise SupportGramError("visualization chart context is not derived from its source")
        try:
            identity = canonical_scheme_document_identity(self.source_identity)
            expected_identity = scheme_document_identity(source)
        except ChartContextError as exc:
            raise SupportGramError("visualization source binding is malformed") from exc
        if identity.to_data() != expected_identity.to_data():
            raise SupportGramError("visualization source binding is not source-derived")
        expected_report = build_intrinsic_report(source, include_chart_statistics=True)
        if _report_key(self.intrinsic_report) != _report_key(expected_report):
            raise SupportGramError("visualization intrinsic report is not source-derived")
        if expected_report.section_order[-1] != CHART_SECTION:
            raise SupportGramError("source report did not place chart statistics last")
        expected_statistics = chart_statistics(source.decomposition)
        if _statistics_key(self.statistics) != _statistics_key(expected_statistics):
            raise SupportGramError("visualization statistics are not source-derived")
        if type(self.nodes) is not tuple or type(self.edges) is not tuple:
            raise SupportGramError("visualization geometry must use canonical tuples")
        nodes = tuple(_canonical_node(item) for item in self.nodes)
        edges = tuple(_canonical_edge(item) for item in self.edges)
        expected_nodes, expected_edges = _expected_geometry(expected_statistics)
        if nodes != expected_nodes or edges != expected_edges:
            raise SupportGramError("visualization geometry disagrees with exact support overlap")
        for value, label, expected in (
            (self.intrinsic_first, "intrinsic-first", True),
            (self.chart_only, "chart-only", True),
            (self.descends_to_algorithm_equivalence, "quotient descent", False),
            (self.embedded_link_constructed, "embedded-link", False),
            (self.reidemeister_bridge_verified, "Reidemeister bridge", False),
            (self.algorithmic_knot_or_link_invariant, "knot/link invariant", False),
        ):
            if type(value) is not bool or value is not expected:
                raise SupportGramError(f"visualization {label} nonclaim flag is malformed")
        if type(self.topology_bridge_status) is not str or self.topology_bridge_status != "OPEN":
            raise SupportGramError("support-Gram topology bridge must remain OPEN")
        object.__setattr__(self, "source", source)
        object.__setattr__(self, "chart_context", context)
        object.__setattr__(self, "source_identity", identity)
        object.__setattr__(self, "intrinsic_report", expected_report)
        object.__setattr__(self, "statistics", expected_statistics)
        object.__setattr__(self, "nodes", nodes)
        object.__setattr__(self, "edges", edges)

    @property
    def analysis_context(self) -> AnalysisContext:
        return self.chart_context.analysis_context

    def to_data(self) -> dict[str, object]:
        visualization = _canonical_visualization(self)
        report = visualization.intrinsic_report
        intrinsic_sections = report.sections[:-1]
        chart_data = {
            "kind": "support_gram_visualization",
            "schema_version": VISUALIZATION_SCHEMA_VERSION,
            "chart_context": visualization.chart_context.to_data(),
            "source_binding": visualization.source_identity.to_data(),
            "chart_only": True,
            "descends_to_algorithm_equivalence": False,
            "renderer_neutral": True,
            "nodes": [node.to_data() for node in visualization.nodes],
            "edges": [edge.to_data() for edge in visualization.edges],
            "support_gram": [list(row) for row in visualization.statistics.support_gram],
            "support_gram_determinant":
                visualization.statistics.support_gram_determinant,
            "wheel_W7": visualization.statistics.wheel_w7.to_data(),
            "rho": (
                None if visualization.statistics.rho is None
                else visualization.statistics.rho.to_data()
            ),
            "topology_bridge_status": "OPEN",
            "embedded_link_constructed": False,
            "reidemeister_bridge_verified": False,
            "algorithmic_knot_or_link_invariant": False,
            "quotient_invariant_status": {
                name: False for name in NON_QUOTIENT_QUANTITIES
            },
            "legacy_aliases": list(LEGACY_VISUALIZATION_ALIASES),
        }
        section_order = tuple(section.name for section in intrinsic_sections) + (
            "support_gram_visualization",
        )
        return {
            "kind": "intrinsic_first_support_gram_report",
            "schema_version": VISUALIZATION_SCHEMA_VERSION,
            "intrinsic_first": True,
            "section_order": list(section_order),
            "sections": [
                section.to_data() for section in intrinsic_sections
            ] + [{"name": "support_gram_visualization", "data": chart_data}],
        }

    def to_json(self, *, indent: int | None = 2) -> str:
        return json.dumps(
            self.to_data(),
            sort_keys=True,
            indent=indent,
            separators=(",", ":") if indent is None else None,
            allow_nan=False,
        ) + ("\n" if indent is not None else "")


def _canonical_visualization(value: object) -> SupportGramVisualization:
    if type(value) is not SupportGramVisualization:
        raise SupportGramError("visualization verifier requires the exact result type")
    try:
        return SupportGramVisualization(
            value.source,
            value.chart_context,
            value.source_identity,
            value.intrinsic_report,
            value.statistics,
            value.nodes,
            value.edges,
            value.intrinsic_first,
            value.chart_only,
            value.descends_to_algorithm_equivalence,
            value.topology_bridge_status,
            value.embedded_link_constructed,
            value.reidemeister_bridge_verified,
            value.algorithmic_knot_or_link_invariant,
        )
    except SupportGramError:
        raise
    except (ChartContextError, TypeError, ValueError, AttributeError) as exc:
        raise SupportGramError("visualization storage is malformed") from exc


@dataclass(frozen=True)
class SupportGramVerification:
    valid: bool
    node_count: int
    edge_count: int
    support_gram_determinant: int
    intrinsic_first: bool
    chart_only: bool
    descends_to_algorithm_equivalence: bool
    topology_bridge_status: str

    def __post_init__(self) -> None:
        if (type(self.valid) is not bool or self.valid is not True
                or type(self.node_count) is not int or self.node_count < 0
                or type(self.edge_count) is not int or self.edge_count < 0
                or self.node_count > MAX_VISUALIZATION_NODES
                or self.edge_count > MAX_VISUALIZATION_EDGES
                or type(self.support_gram_determinant) is not int
                or type(self.intrinsic_first) is not bool
                or self.intrinsic_first is not True
                or type(self.chart_only) is not bool or self.chart_only is not True
                or type(self.descends_to_algorithm_equivalence) is not bool
                or self.descends_to_algorithm_equivalence is not False
                or type(self.topology_bridge_status) is not str
                or self.topology_bridge_status != "OPEN"):
            raise SupportGramError("support-Gram verification result is malformed")


def build_support_gram_visualization(
    document: object,
    chart_context: object,
) -> SupportGramVisualization:
    """Build from an explicit strict source and matching strict chart context."""

    source = _require_exact_document_storage(document)
    supplied_context = canonical_chart_context(chart_context)
    expected_context = support_gram_chart_context(source)
    if supplied_context.to_data() != expected_context.to_data():
        raise SupportGramError("supplied visualization chart context disagrees with source")
    report = build_intrinsic_report(source, include_chart_statistics=True)
    try:
        identity = scheme_document_identity(source)
    except ChartContextError as exc:
        raise SupportGramError("visualization source identity failed") from exc
    statistics = chart_statistics(source.decomposition)
    nodes, edges = _expected_geometry(statistics)
    return SupportGramVisualization(
        source,
        supplied_context,
        identity,
        report,
        statistics,
        nodes,
        edges,
    )


def verify_support_gram_visualization(value: object) -> SupportGramVerification:
    visualization = _canonical_visualization(value)
    return SupportGramVerification(
        True,
        len(visualization.nodes),
        len(visualization.edges),
        visualization.statistics.support_gram_determinant,
        True,
        True,
        False,
        "OPEN",
    )


# Descriptive public alias; historical knot/linking names remain metadata only.
support_gram_visualization = build_support_gram_visualization


__all__ = [
    "LEGACY_VISUALIZATION_ALIASES", "MAX_VISUALIZATION_EDGES",
    "MAX_VISUALIZATION_NODES", "NON_QUOTIENT_QUANTITIES", "SupportGramEdge",
    "SupportGramError", "SupportGramNode", "SupportGramVerification",
    "SupportGramVisualization", "VISUALIZATION_SCHEMA_VERSION",
    "build_support_gram_visualization", "support_gram_chart_context",
    "support_gram_visualization",
    "verify_support_gram_visualization",
]
