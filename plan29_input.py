"""Frozen Plan-28 input and Plan-27 noninterference helpers for Plan 29.

The Plan-28 JSON is the only large scientific input read here.  It is bound
by its complete file SHA-256 before its compact rows are exposed.  Literal
term, node, presentation, and named-frontier hydration is deliberately
fail-closed: redundant counters, IDs, types, and derived flags are checked
against newly constructed immutable records.

Plan 27 remains paused.  This module contains no population loader and never
returns a SQLite connection.  The one optional database inspector delegates
to Plan 28's audited immutable, query-only, metadata-table reader.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from hashlib import sha256
import os
from pathlib import Path
from typing import Mapping, Sequence

from plan17_records import Plan17RecordError, TermWitness
from plan28_bridge_records import (
    BridgeNode, BridgePresentation, ClosestFrontierRecord,
    Plan28BridgeRecordError, witness_counter,
)
from plan28_fixture_data import (
    PLAN27_COMMIT, PLAN27_DATABASES, PLAN27_POPULATIONS,
    PLAN27_SCIENTIFIC_IDS,
)
from plan28_handoff_records import FrozenDatabase
from plan28_wire import Plan28WireError, load_plan28_wire
from plan29_fixture_data import PLAN28_COMMIT


PLAN28_ARTIFACT_PATH = (
    Path(__file__).resolve().parent / "artifacts" / "plan28" / "plan28.json"
)
PLAN28_ARTIFACT_SHA256 = (
    "b52fa4ce51389d073e5c4aaab21cb01eda0e321554ce183e925d4711f1e0923c"
)
PLAN28_ARTIFACT_BYTES = 70_312_842
PLAN28_ARTIFACT_SCHEMA = "plan28_causal_port_bridge_campaign_v1"
PLAN28_ARTIFACT_KIND = "plan28_causal_port_bridge_campaign_report"

PLAN28_EXPECTED_COUNTS = (
    ("demands", 15),
    ("selectors", 75),
    ("retained_presentations", 3_322),
    ("distinct_terminals", 3_342),
    ("exact_state_fibers", 236),
    ("non_singleton_fibers", 225),
    ("redundant_preimages", 3_106),
    ("same_fiber_pairs", 45_739),
    ("checked_ambiguities", 20_000),
    ("applicable_chart_states", 0),
    ("grammar_hole_selectors", 40),
    ("grammar_hole_demands", 8),
    ("grammar_hole_ports", 12),
    ("resource_limited_selectors", 35),
)

PLAN28_PRINCIPAL_IDS = (
    ("handoff", "70e71c9bf09e04b96a3f4bbba29e111f122e1feaaf908db263200aaff1860173"),
    ("port_catalog", "60bac6099960c445d3a41b8daa631a362a3393f43c3fd49f2cf40cca4b4dd2d2"),
    ("relative_catalog", "11bbd3536a4b0b0f304d31f0ac3676439a0c131f6ead0d169badb6c6ed359881"),
    ("bridge_atlas", "4ea332f24b1794f6eb85254bdf8c4947af433a612b9e8537893d503f42a8a825"),
    ("chart_atlas", "eb960b0d256f690a52b50b9a4756af51b465b1e4d20484076c1f856867af66b9"),
    ("measurement", "519d1df204396790a6efe04a5646f6685b838e2f4eb1a020c82bc1cfdf8eda71"),
    ("decision", "c421ff395740c9226c5094dbf8574768b77638a86d5ea70eda0e27d5f3df23f6"),
    ("independent_check", "64684aa659d74658a689dd4f938155d3002fed02ae691743c1b4892f517e4360"),
)

EXTERIOR_FRONTIER_ID = (
    "976b9d732d5251b69fe076d2d7b3e67ef65361c96fcffbe272d13cb95a87d395"
)
EXTERIOR_DEMAND_ID = (
    "53e30f98f557c61872b376dbbe6905a0113934420a0190459ef0aef45fd01f85"
)
EXTERIOR_SELECTOR_ID = (
    "d5d5a354420fcffd62082f5540ab8443464570ab49a59719ca9556e722335de4"
)
EXTERIOR_PRESENTATION_ID = (
    "711b3f0bbf7ecda07b0f1a0e7723caea54112385e851d1f9a24b1e46eb6208eb"
)
EXTERIOR_UNRESOLVED_WITNESS_ID = (
    "1afaf1ed0df703abb1f3f7c5e0dd5a64396ed117cadedb1ba5044ae87fd9c1c9"
)

CLEAN_SHELL_DEMAND_ID = (
    "8fb29701dd331a0ecb887676384a042ff528a2184b4fb39495ae38b61c315af7"
)
CLEAN_SHELL_FRONTIER_ID = (
    "034c7e1cbbd86b4cd76b1b6c8965eed6aa635c31014c62fed89805742988dc57"
)
CLEAN_SHELL_SELECTOR_ID = (
    "9976e61c2e7b771b6234064b76efd80973a1555d026d7324232257f400d175af"
)
CLEAN_SHELL_PRESENTATION_ID = (
    "066f849c9cd73029d803c7583dcfee2599aa5f49dff1889fa96921ecb0bfae68"
)
CLEAN_SHELL_UNRESOLVED_WITNESS_ID = (
    "7f8b17c141cae0251a39ad77b53b09e6f1a4afe10e2773743b68fb4e5c694ddb"
)

FRONTIER_GUARD_ORDER = (
    "source_multiset_complete", "execution_order_ready",
    "target_from_designated_g", "protected_preserved", "anchor_preserved",
    "resource_unique", "collision_free", "peak_ceiling", "r2_ready",
)
EXTERIOR_GUARDS = tuple(zip(
    FRONTIER_GUARD_ORDER,
    (True, False, True, True, True, True, False, True, False),
))
CLEAN_SHELL_GUARDS = tuple(zip(
    FRONTIER_GUARD_ORDER,
    (False, False, True, True, True, True, True, True, True),
))

_PLAN27_ENTRYPOINTS = frozenset({
    "u3_plan27.py", "plan27_apoly_check.py",
})
_PLAN27_MODULES = frozenset({"u3_plan27", "plan27_apoly_check"})
_PLAN27_TEST_PREFIX = "test_plan27"
_PYTHON_OPTIONS_WITH_VALUE = frozenset({"-W", "-X", "--check-hash-based-pycs"})

_TERM_KEYS = frozenset({
    "column", "entries", "factors", "spatial_class", "profile", "flexible",
    "term_sha256",
})
_NODE_KEYS = frozenset({
    "schema", "node_id", "unit_id", "operation_id", "execution_ordinal",
    "role", "required_counter", "produced_counter", "required_terms",
    "produced_terms", "resource_ids", "provenance_ids",
    "represented_service_ids", "observational_byproducts",
    "physical_cooutput_counter", "joint_realization_id", "interface_width",
    "family_id", "decoder_id", "source_parameters", "target_parameters",
    "member_slot_ids",
})
_PRESENTATION_KEYS = frozenset({
    "schema", "demand_id", "relation_id", "selector_ids", "node_ids",
    "execution_order", "external_required_counter",
    "external_produced_counter", "missing_source_counter",
    "collision_columns", "resource_ids", "resource_reuse", "peak_weight",
    "target_external_multiplicity", "target_from_g", "protected_preserved",
    "anchor_preserved", "r2_ready", "execution_ready", "source_ready",
    "decoded_side_data_ids", "unresolved_bag", "interface_width",
    "bridge_id", "target_node_id", "authority", "applicable",
    "execution_nodes", "external_required_terms", "external_produced_terms",
})
_FRONTIER_KEYS = frozenset({
    "schema", "selector_id", "demand_id", "presentation_id",
    "baseline_missing_counter", "best_missing_counter", "baseline_relation",
    "guard_vector", "first_failed_gate", "unresolved_witness_id",
    "unresolved_direction", "unresolved_candidate_count",
    "deterministic_tie_count", "grammar_boundary", "search_exit_kind",
    "exit_metric", "exit_limit", "exit_observed", "states_generated",
    "states_merged", "states_rejected", "states_scheduled", "states_queued",
    "rejection_counts", "frontier_id", "resource_exhausted", "presentation",
    "unresolved_witness",
})


class Plan29InputError(ValueError):
    """The frozen artifact, exact hydration, or pause boundary changed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan29InputError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _mapping(value: object, label: str) -> Mapping[str, object]:
    _require(
        isinstance(value, Mapping)
        and all(type(key) is str for key in value),
        f"{label} is not a string-keyed mapping",
    )
    return value  # type: ignore[return-value]


def _rows(value: object, label: str) -> tuple[object, ...]:
    _require(
        isinstance(value, Sequence)
        and not isinstance(value, (str, bytes, bytearray)),
        f"{label} is not a finite row sequence",
    )
    return tuple(value)


def _plain(value: object) -> object:
    if isinstance(value, Mapping):
        return {str(key): _plain(child) for key, child in value.items()}
    if isinstance(value, Sequence) and not isinstance(
        value, (str, bytes, bytearray)
    ):
        return [_plain(child) for child in value]
    return value


def _without_physical_terms(value: object) -> object:
    """Remove only the normalized wire's redundant cooutput term bodies."""

    if isinstance(value, Mapping):
        return {
            str(key): _without_physical_terms(child)
            for key, child in value.items()
            if key != "physical_cooutput_terms"
        }
    if isinstance(value, Sequence) and not isinstance(
        value, (str, bytes, bytearray)
    ):
        return [_without_physical_terms(child) for child in value]
    return value


def _counter(value: object, label: str) -> tuple[tuple[str, int], ...]:
    rows = _rows(value, label)
    result: list[tuple[str, int]] = []
    for ordinal, pair in enumerate(rows):
        cells = _rows(pair, f"{label}[{ordinal}]")
        _require(
            len(cells) == 2 and _valid_id(cells[0])
            and type(cells[1]) is int and cells[1] > 0,
            f"{label}[{ordinal}] is not an exact positive ID counter row",
        )
        result.append((str(cells[0]), int(cells[1])))
    frozen = tuple(result)
    _require(
        frozen == tuple(sorted(frozen))
        and len({identifier for identifier, _count in frozen}) == len(frozen),
        f"{label} is duplicated or noncanonical",
    )
    return frozen


def _strings(value: object, label: str) -> tuple[str, ...]:
    rows = _rows(value, label)
    _require(all(type(row) is str for row in rows),
             f"{label} contains a non-string")
    return tuple(str(row) for row in rows)


def _integer(value: object, label: str, *, minimum: int = 0) -> int:
    _require(type(value) is int and value >= minimum,
             f"{label} is not an integer at least {minimum}")
    return int(value)


def _boolean(value: object, label: str) -> bool:
    _require(type(value) is bool, f"{label} is not Boolean")
    return bool(value)


def _optional_string(value: object, label: str) -> str | None:
    _require(value is None or type(value) is str,
             f"{label} is not a string or null")
    return None if value is None else str(value)


def hydrate_term_witness(row: object) -> TermWitness:
    """Rebuild and independently validate one literal Plan-28 term."""

    data = _mapping(_plain(row), "term witness")
    _require(set(data) == _TERM_KEYS,
             "term witness has missing or unexpected fields")
    entries = tuple(tuple(pair) for pair in _rows(data["entries"], "entries"))
    factors = tuple(tuple(factor) for factor in _rows(
        data["factors"], "factors",
    ))
    _require(type(data["spatial_class"]) is str
             and type(data["profile"]) is str,
             "term witness typing is not textual")
    try:
        witness = TermWitness(
            _integer(data["column"], "term column"),
            entries,  # type: ignore[arg-type]
            factors,  # type: ignore[arg-type]
            str(data["spatial_class"]), str(data["profile"]),
            _boolean(data["flexible"], "term flexible flag"),
            str(data["term_sha256"]),
        )
    except (Plan17RecordError, TypeError, ValueError) as exc:
        raise Plan29InputError("literal term hydration failed") from exc
    _require(witness.to_data() == data,
             "literal term serialization is noncanonical")
    return witness


def _cooutputs_from_counter(
    produced: tuple[TermWitness, ...], counter: tuple[tuple[str, int], ...],
) -> tuple[TermWitness, ...]:
    remaining = Counter(dict(counter))
    result: list[TermWitness] = []
    for term in produced:
        if remaining[term.term_sha256]:
            result.append(term)
            remaining[term.term_sha256] -= 1
    _require(not +remaining,
             "physical cooutput counter is not a produced submultiset")
    return tuple(result)


def hydrate_bridge_node(row: object) -> BridgeNode:
    """Rebuild a complete BridgeNode; counters and aliases are not trusted."""

    data = _mapping(_plain(row), "bridge node")
    allowed = _NODE_KEYS | {"physical_cooutput_terms"}
    _require(
        _NODE_KEYS <= set(data) <= allowed,
        "bridge node has missing or unexpected fields",
    )
    _require(data["schema"] == "plan28_bridge_node_v2",
             "bridge node has the wrong schema")
    required = tuple(hydrate_term_witness(value) for value in _rows(
        data["required_terms"], "required terms",
    ))
    produced = tuple(hydrate_term_witness(value) for value in _rows(
        data["produced_terms"], "produced terms",
    ))
    required_counter = _counter(data["required_counter"], "required counter")
    produced_counter = _counter(data["produced_counter"], "produced counter")
    cooutput_counter = _counter(
        data["physical_cooutput_counter"], "physical cooutput counter",
    ) if data["physical_cooutput_counter"] else ()
    _require(required_counter == witness_counter(required),
             "bridge required counter disagrees with literal terms")
    _require(produced_counter == witness_counter(produced),
             "bridge produced counter disagrees with literal terms")
    if "physical_cooutput_terms" in data:
        cooutputs = tuple(hydrate_term_witness(value) for value in _rows(
            data["physical_cooutput_terms"], "physical cooutput terms",
        ))
        _require(witness_counter(cooutputs) == cooutput_counter,
                 "literal physical cooutputs disagree with their counter")
    else:
        cooutputs = _cooutputs_from_counter(produced, cooutput_counter)
    source_parameters = tuple(tuple(pair) for pair in _rows(
        data["source_parameters"], "source parameters",
    ))
    target_parameters = tuple(tuple(pair) for pair in _rows(
        data["target_parameters"], "target parameters",
    ))
    try:
        node = BridgeNode.create(
            operation_id=str(data["operation_id"]),
            role=str(data["role"]),
            required_terms=required, produced_terms=produced,
            resource_ids=_strings(data["resource_ids"], "resource IDs"),
            provenance_ids=_strings(
                data["provenance_ids"], "provenance IDs",
            ),
            represented_service_ids=_strings(
                data["represented_service_ids"], "represented service IDs",
            ),
            observational_byproducts=_strings(
                data["observational_byproducts"],
                "observational byproducts",
            ),
            physical_cooutput_terms=cooutputs,
            joint_realization_id=_optional_string(
                data["joint_realization_id"], "joint realization ID",
            ),
            interface_width=_integer(
                data["interface_width"], "interface width",
            ),
            execution_ordinal=_integer(
                data["execution_ordinal"], "execution ordinal",
            ),
            family_id=_optional_string(data["family_id"], "family ID"),
            decoder_id=_optional_string(data["decoder_id"], "decoder ID"),
            source_parameters=source_parameters,  # type: ignore[arg-type]
            target_parameters=target_parameters,  # type: ignore[arg-type]
        )
    except (Plan28BridgeRecordError, TypeError, ValueError) as exc:
        raise Plan29InputError("bridge node hydration failed") from exc
    expected = _without_physical_terms(data)
    _require(node.to_data(include_terms=True) == expected,
             "bridge node ID, aliases, or derived counters changed")
    return node


def hydrate_bridge_presentation(row: object) -> BridgePresentation:
    """Rebuild one complete exact presentation and all execution nodes."""

    data = _mapping(_plain(row), "bridge presentation")
    _require(set(data) == _PRESENTATION_KEYS,
             "bridge presentation has missing or unexpected fields")
    _require(data["schema"] == "plan28_bridge_presentation_v2",
             "bridge presentation has the wrong schema")
    nodes = tuple(hydrate_bridge_node(value) for value in _rows(
        data["execution_nodes"], "execution nodes",
    ))
    external_required = tuple(hydrate_term_witness(value) for value in _rows(
        data["external_required_terms"], "external required terms",
    ))
    external_produced = tuple(hydrate_term_witness(value) for value in _rows(
        data["external_produced_terms"], "external produced terms",
    ))
    required_counter = _counter(
        data["external_required_counter"], "external required counter",
    ) if data["external_required_counter"] else ()
    produced_counter = _counter(
        data["external_produced_counter"], "external produced counter",
    ) if data["external_produced_counter"] else ()
    _require(required_counter == witness_counter(external_required),
             "presentation required counter disagrees with literal terms")
    _require(produced_counter == witness_counter(external_produced),
             "presentation produced counter disagrees with literal terms")
    try:
        presentation = BridgePresentation.create(
            demand_id=str(data["demand_id"]),
            relation_id=str(data["relation_id"]),
            selector_ids=_strings(data["selector_ids"], "selector IDs"),
            execution_nodes=nodes,
            execution_order=_strings(data["execution_order"], "execution order"),
            external_required_terms=external_required,
            external_produced_terms=external_produced,
            missing_source_counter=(
                _counter(data["missing_source_counter"], "missing source counter")
                if data["missing_source_counter"] else ()
            ),
            collision_columns=tuple(_integer(
                value, "collision column",
            ) for value in _rows(data["collision_columns"], "collision columns")),
            resource_ids=_strings(data["resource_ids"], "presentation resources"),
            resource_reuse=_boolean(data["resource_reuse"], "resource reuse"),
            peak_weight=_integer(data["peak_weight"], "peak weight"),
            target_external_multiplicity=_integer(
                data["target_external_multiplicity"],
                "target external multiplicity",
            ),
            target_from_g=_boolean(data["target_from_g"], "target provenance"),
            protected_preserved=_boolean(
                data["protected_preserved"], "protected-state flag",
            ),
            anchor_preserved=_boolean(
                data["anchor_preserved"], "anchor-state flag",
            ),
            r2_ready=_boolean(data["r2_ready"], "R2 flag"),
            execution_ready=_boolean(
                data["execution_ready"], "execution-ready flag",
            ),
            source_ready=_boolean(data["source_ready"], "source-ready flag"),
            decoded_side_data_ids=_strings(
                data["decoded_side_data_ids"], "decoded side-data IDs",
            ),
            unresolved_bag=_strings(data["unresolved_bag"], "unresolved bag"),
            interface_width=_integer(
                data["interface_width"], "presentation interface width",
            ),
        )
    except (Plan28BridgeRecordError, TypeError, ValueError) as exc:
        raise Plan29InputError("bridge presentation hydration failed") from exc
    _require(
        presentation.to_data(include_terms=True)
        == _without_physical_terms(data),
        "bridge presentation ID, flags, or exact exterior changed",
    )
    return presentation


def hydrate_closest_frontier(row: object) -> ClosestFrontierRecord:
    """Hydrate a named frontier so its digest cannot mask inner mutations."""

    data = _mapping(_plain(row), "closest frontier")
    _require(set(data) == _FRONTIER_KEYS,
             "closest frontier has missing or unexpected fields")
    _require(data["schema"] == "plan28_closest_frontier_v1",
             "closest frontier has the wrong schema")
    presentation = hydrate_bridge_presentation(data["presentation"])
    witness_row = data["unresolved_witness"]
    unresolved = (
        None if witness_row is None else hydrate_term_witness(witness_row)
    )
    guard_vector = tuple(
        (str(pair[0]), _boolean(pair[1], "frontier guard"))
        for pair in (_rows(value, "guard row") for value in _rows(
            data["guard_vector"], "guard vector",
        ))
        if _require_guard_pair(pair)
    )
    try:
        frontier = ClosestFrontierRecord.create(
            selector_id=str(data["selector_id"]),
            demand_id=str(data["demand_id"]),
            presentation=presentation,
            baseline_missing_counter=_counter(
                data["baseline_missing_counter"], "baseline missing counter",
            ),
            best_missing_counter=(
                _counter(data["best_missing_counter"], "best missing counter")
                if data["best_missing_counter"] else ()
            ),
            baseline_relation=str(data["baseline_relation"]),
            guard_vector=guard_vector,
            first_failed_gate=str(data["first_failed_gate"]),
            unresolved_witness=unresolved,
            unresolved_direction=_optional_string(
                data["unresolved_direction"], "unresolved direction",
            ),
            unresolved_candidate_count=_integer(
                data["unresolved_candidate_count"], "candidate count",
            ),
            deterministic_tie_count=_integer(
                data["deterministic_tie_count"], "tie count", minimum=1,
            ),
            grammar_boundary=_boolean(
                data["grammar_boundary"], "grammar-boundary flag",
            ),
            search_exit_kind=str(data["search_exit_kind"]),
            exit_metric=_optional_string(data["exit_metric"], "exit metric"),
            exit_limit=(None if data["exit_limit"] is None else _integer(
                data["exit_limit"], "exit limit",
            )),
            exit_observed=(None if data["exit_observed"] is None else _integer(
                data["exit_observed"], "exit observation",
            )),
            states_generated=_integer(
                data["states_generated"], "generated states",
            ),
            states_merged=_integer(data["states_merged"], "merged states"),
            states_rejected=_integer(
                data["states_rejected"], "rejected states",
            ),
            states_scheduled=_integer(
                data["states_scheduled"], "scheduled states",
            ),
            states_queued=_integer(data["states_queued"], "queued states"),
            rejection_counts=(
                _named_counts(data["rejection_counts"], "rejection counts")
            ),
        )
    except (Plan28BridgeRecordError, TypeError, ValueError) as exc:
        raise Plan29InputError("closest frontier hydration failed") from exc
    _require(frontier.to_data() == _without_physical_terms(data),
             "closest frontier identity or derived exit flags changed")
    return frontier


def _require_guard_pair(pair: tuple[object, ...]) -> bool:
    _require(len(pair) == 2 and type(pair[0]) is str,
             "frontier guard row is malformed")
    return True


def _named_counts(value: object, label: str) -> tuple[tuple[str, int], ...]:
    result: list[tuple[str, int]] = []
    for ordinal, value_row in enumerate(_rows(value, label)):
        row = _rows(value_row, f"{label}[{ordinal}]")
        _require(len(row) == 2 and type(row[0]) is str,
                 f"{label}[{ordinal}] is malformed")
        result.append((str(row[0]), _integer(row[1], f"{label} count")))
    frozen = tuple(result)
    _require(frozen == tuple(sorted(frozen))
             and len({name for name, _count in frozen}) == len(frozen),
             f"{label} is noncanonical")
    return frozen


@dataclass(frozen=True, slots=True)
class Plan28InputBinding:
    """Compact validated entrance to the frozen Plan-28 campaign result."""

    artifact_sha256: str
    artifact_byte_count: int
    artifact_path: str = field(compare=False)
    document: Mapping[str, object] = field(compare=False, repr=False)
    exterior_frontier: ClosestFrontierRecord = field(compare=False)
    clean_shell_frontier: ClosestFrontierRecord = field(compare=False)
    clean_shell_selector_frontiers: tuple[ClosestFrontierRecord, ...] = field(
        compare=False, repr=False,
    )
    grammar_hole_witnesses: tuple[TermWitness, ...] = field(
        compare=False, repr=False,
    )
    counts: tuple[tuple[str, int], ...]
    principal_ids: tuple[tuple[str, str], ...]

    @property
    def named_frontiers(
        self,
    ) -> tuple[ClosestFrontierRecord, ClosestFrontierRecord]:
        return self.exterior_frontier, self.clean_shell_frontier

    @property
    def plan27_database_paths(self) -> tuple[tuple[str, str], ...]:
        handoff = _mapping(self.document["handoff"], "Plan-28 handoff")
        databases = tuple(_mapping(row, "frozen database") for row in _rows(
            handoff["databases"], "frozen databases",
        ))
        return tuple(sorted(
            (str(row["logical_name"]), str(row["path"])) for row in databases
        ))

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan29_plan28_input_binding_v1",
            "repository_base_commit": PLAN28_COMMIT,
            "artifact_sha256": self.artifact_sha256,
            "artifact_byte_count": self.artifact_byte_count,
            "artifact_path": self.artifact_path,
            "artifact_path_enters_scientific_identity": False,
            "counts": dict(self.counts),
            "principal_ids": dict(self.principal_ids),
            "exterior_frontier_id": self.exterior_frontier.frontier_id,
            "clean_shell_frontier_id": self.clean_shell_frontier.frontier_id,
            "clean_shell_selector_frontier_ids": [
                row.frontier_id for row in self.clean_shell_selector_frontiers
            ],
            "grammar_hole_witness_ids": [
                row.term_sha256 for row in self.grammar_hole_witnesses
            ],
            "plan27_database_access": "immutable_metadata_only",
            "plan27_population_tables_read": False,
        }


def _expected_equal(value: object, expected: object, label: str) -> None:
    _require(value == expected, f"frozen Plan-28 {label} changed")


def _bind_plan28_document(
    document: Mapping[str, object], *, path: str, byte_count: int,
) -> Plan28InputBinding:
    root = _mapping(document, "Plan-28 artifact")
    _expected_equal(root.get("schema"), PLAN28_ARTIFACT_SCHEMA, "schema")
    _expected_equal(root.get("kind"), PLAN28_ARTIFACT_KIND, "kind")
    _expected_equal(root.get("plan27_checker_was_resumed"), False,
                    "Plan-27 resume flag")
    _expected_equal(root.get("exactly_one_plan29_recommendation"), True,
                    "decision cardinality flag")

    handoff = _mapping(root.get("handoff"), "Plan-28 handoff")
    bridges = _mapping(root.get("bridges"), "Plan-28 bridge atlas")
    chart = _mapping(root.get("chart"), "Plan-28 chart")
    decision = _mapping(root.get("decision"), "Plan-28 decision")
    independent = _mapping(
        root.get("independent_check"), "Plan-28 independent check",
    )
    environment = _mapping(root.get("environment"), "Plan-28 environment")
    comparison = _mapping(
        environment.get("comparison"), "Plan-28 environment comparison",
    )

    _expected_equal(handoff.get("partial_commit"), PLAN27_COMMIT,
                    "paused Plan-27 commit")
    _expected_equal(handoff.get("checker_boundary"),
                    "producer_complete_checker_incomplete_zero_completed_rows",
                    "Plan-27 checker boundary")
    _expected_equal(handoff.get("plan27_final_report_exists"), False,
                    "Plan-27 final-report flag")
    _expected_equal(handoff.get("large_database_bytes_hashed"), False,
                    "Plan-27 database hashing flag")
    _expected_equal(tuple(handoff.get("populations", ())), PLAN27_POPULATIONS,
                    "Plan-27 compact populations")
    _expected_equal(independent.get("metadata_only"), True,
                    "metadata-only checker flag")
    _expected_equal(independent.get("passed"), True,
                    "independent-check result")
    _expected_equal(independent.get("complete"), True,
                    "independent-check completeness")
    _expected_equal(independent.get("plan27_checker_complete"), False,
                    "Plan-27 checker status")
    _expected_equal(comparison.get("identical"), True,
                    "environment invariance")
    _expected_equal(comparison.get("plan28_access_mode"), "read_only",
                    "environment access mode")
    _expected_equal(
        comparison.get("campaign_interpreter_matches_apoly"), True,
        "Environment-A interpreter binding",
    )

    _expected_equal(decision.get("code"), "G", "decision code")
    _expected_equal(decision.get("complete"), True, "decision completeness")
    _expected_equal(decision.get("exactly_one_recommendation"), True,
                    "decision recommendation cardinality")

    principal = (
        ("handoff", str(handoff.get("handoff_id", ""))),
        ("port_catalog", str(_mapping(
            root.get("port_catalog"), "port catalog",
        ).get("catalog_id", ""))),
        ("relative_catalog", str(_mapping(
            root.get("relative_molecules"), "relative catalog",
        ).get("catalog_id", ""))),
        ("bridge_atlas", str(bridges.get("atlas_id", ""))),
        ("chart_atlas", str(chart.get("atlas_id", ""))),
        ("measurement", str(_mapping(
            root.get("measurements"), "measurements",
        ).get("measurement_id", ""))),
        ("decision", str(decision.get("decision_id", ""))),
        ("independent_check", str(independent.get("report_id", ""))),
    )
    _expected_equal(principal, PLAN28_PRINCIPAL_IDS, "principal identities")

    demand_rows = _rows(handoff.get("demands"), "frozen demands")
    selector_rows = _rows(handoff.get("selectors"), "frozen selectors")
    bridge_rows = _rows(bridges.get("bridges"), "retained presentations")
    frontier_rows = _rows(bridges.get("closest_frontiers"), "closest frontiers")
    outcome_rows = tuple(_mapping(row, "bridge outcome") for row in _rows(
        bridges.get("outcomes"), "bridge outcomes",
    ))
    item_rows = tuple(_mapping(row, "abstract chart item") for row in _rows(
        chart.get("abstract_items"), "abstract chart items",
    ))
    preimages = tuple(
        _mapping(preimage, "chart preimage")
        for item in item_rows
        for preimage in _rows(item.get("preimages"), "chart preimages")
    )
    fiber_sizes = tuple(
        len(_rows(item.get("preimages"), "chart preimages"))
        for item in item_rows
    )
    terminal_ids: list[str] = []
    for preimage in preimages:
        ids = _strings(preimage.get("presentation_ids"), "preimage presentations")
        dag = _strings(preimage.get("derivation_dag"), "preimage derivation")
        _require(len(ids) == 1 and len(dag) == 2 and dag[0] == "terminal"
                 and dag[1] == ids[0],
                 "Plan-28 terminal preimage is not a literal singleton")
        terminal_ids.append(ids[0])
    _require(len(terminal_ids) == len(set(terminal_ids)),
             "Plan-28 terminal preimages repeat an identity")
    bridge_ids = {str(_mapping(row, "bridge")["bridge_id"])
                  for row in bridge_rows}
    frontier_presentation_ids = {
        str(_mapping(row, "frontier")["presentation_id"])
        for row in frontier_rows
    }
    _require(
        set(terminal_ids) == bridge_ids | frontier_presentation_ids
        and len(bridge_ids & frontier_presentation_ids) == 1,
        "Plan-28 terminal alphabet is not the retained/frontier union",
    )
    disposition_counts = Counter(
        str(row.get("disposition", "")) for row in outcome_rows
    )
    grammar_demands = {
        str(row.get("demand_id", "")) for row in outcome_rows
        if row.get("disposition") == "grammar_hole"
    }
    actual_counts = (
        ("demands", len(demand_rows)),
        ("selectors", len(selector_rows)),
        ("retained_presentations", len(bridge_rows)),
        ("distinct_terminals", len(preimages)),
        ("exact_state_fibers", len(item_rows)),
        ("non_singleton_fibers", sum(size > 1 for size in fiber_sizes)),
        ("redundant_preimages", sum(size - 1 for size in fiber_sizes)),
        ("same_fiber_pairs", sum(size * (size - 1) // 2
                                 for size in fiber_sizes)),
        ("checked_ambiguities", len(_rows(
            chart.get("ambiguities"), "checked ambiguities",
        ))),
        ("applicable_chart_states", len(_rows(
            chart.get("applicable_items"), "applicable chart items",
        ))),
        ("grammar_hole_selectors", disposition_counts["grammar_hole"]),
        ("grammar_hole_demands", len(grammar_demands)),
        ("grammar_hole_ports", 0),
        ("resource_limited_selectors", disposition_counts["budget_exhausted"]),
    )

    by_selector = {
        str(_mapping(row, "frontier row").get("selector_id", "")):
        _mapping(row, "frontier row") for row in frontier_rows
    }
    _require(len(by_selector) == len(frontier_rows) == 75,
             "Plan-28 frontiers do not cover 75 unique selectors")
    demanded_terms: dict[str, Mapping[str, object]] = {}
    grammar_selector_ids = {
        str(row.get("selector_id", "")) for row in outcome_rows
        if row.get("disposition") == "grammar_hole"
    }
    for selector_id in grammar_selector_ids:
        _require(selector_id in by_selector,
                 "grammar-hole outcome has no closest frontier")
        row = by_selector[selector_id]
        presentation = _mapping(
            row.get("presentation"), "grammar-hole presentation",
        )
        missing = dict(_counter(
            presentation.get("missing_source_counter"),
            "grammar-hole missing counter",
        ))
        available: dict[str, Mapping[str, object]] = {}
        for term_row in _rows(
            presentation.get("external_required_terms"),
            "grammar-hole external terms",
        ):
            term = _mapping(term_row, "grammar-hole term")
            identifier = str(term.get("term_sha256", ""))
            if identifier in missing:
                available[identifier] = term
        _require(set(available) == set(missing),
                 "grammar-hole frontier lost a literal missing witness")
        for identifier, term in available.items():
            if identifier in demanded_terms:
                _require(_plain(demanded_terms[identifier]) == _plain(term),
                         "one grammar-hole witness has conflicting bodies")
            demanded_terms[identifier] = term
    actual_counts = tuple(
        (name, len(demanded_terms) if name == "grammar_hole_ports" else count)
        for name, count in actual_counts
    )
    _expected_equal(actual_counts, PLAN28_EXPECTED_COUNTS,
                    "finite campaign counts")
    _expected_equal(handoff.get("demand_count"), 15, "declared demand count")
    _expected_equal(handoff.get("selector_count"), 75,
                    "declared selector count")
    _expected_equal(bridges.get("bridge_count"), 3_322,
                    "declared bridge count")
    _expected_equal(chart.get("abstract_count"), 236,
                    "declared chart count")
    _expected_equal(chart.get("merged_preimages"), 3_106,
                    "declared redundant-preimage count")
    _expected_equal(chart.get("ambiguity_count"), 20_000,
                    "declared ambiguity count")
    _expected_equal(chart.get("applicable_count"), 0,
                    "declared applicable-state count")

    hydrated_ports = tuple(sorted(
        (hydrate_term_witness(row) for row in demanded_terms.values()),
        key=lambda row: row.term_sha256,
    ))
    _expected_equal(
        Counter(row.profile for row in hydrated_ports),
        Counter({"222": 8, "221": 2, "122": 2}),
        "grammar-hole port profiles",
    )
    _expected_equal(
        Counter(row.spatial_class for row in hydrated_ports),
        Counter({"junction": 10, "margin": 2}),
        "grammar-hole spatial classes",
    )

    exterior_matches = tuple(
        row for row in frontier_rows
        if _mapping(row, "frontier").get("frontier_id")
        == EXTERIOR_FRONTIER_ID
    )
    _require(len(exterior_matches) == 1,
             "named exterior frontier is absent or duplicated")
    exterior = hydrate_closest_frontier(exterior_matches[0])
    _expected_equal(
        (
            exterior.demand_id, exterior.selector_id,
            exterior.presentation.bridge_id, exterior.guard_vector,
            exterior.first_failed_gate,
            None if exterior.unresolved_witness is None
            else exterior.unresolved_witness.term_sha256,
            exterior.unresolved_direction, exterior.unresolved_candidate_count,
            exterior.states_queued, exterior.search_exit_kind,
            exterior.presentation.collision_columns,
        ),
        (
            EXTERIOR_DEMAND_ID, EXTERIOR_SELECTOR_ID,
            EXTERIOR_PRESENTATION_ID, EXTERIOR_GUARDS,
            "execution_order_ready", EXTERIOR_UNRESOLVED_WITNESS_ID,
            "consumer", 1, 0, "supplier_node_limit", (24_763, 61_348),
        ),
        "exterior frontier semantics",
    )

    clean_rows = tuple(
        row for row in frontier_rows
        if _mapping(row, "frontier").get("demand_id")
        == CLEAN_SHELL_DEMAND_ID
    )
    _require(len(clean_rows) == 5,
             "clean-shell demand lost its five selector frontiers")
    clean = tuple(sorted(
        (hydrate_closest_frontier(row) for row in clean_rows),
        key=lambda row: row.selector_id,
    ))
    for frontier in clean:
        _expected_equal(
            (
                frontier.guard_vector, frontier.first_failed_gate,
                None if frontier.unresolved_witness is None
                else frontier.unresolved_witness.term_sha256,
                frontier.unresolved_direction,
                frontier.unresolved_candidate_count, frontier.states_queued,
                frontier.search_exit_kind,
            ),
            (
                CLEAN_SHELL_GUARDS, "source_multiset_complete",
                CLEAN_SHELL_UNRESOLVED_WITNESS_ID, "producer", 8, 1_165,
                "wall_time_limit",
            ),
            "clean-shell frontier semantics",
        )
    deepest = tuple(
        row for row in clean
        if len(row.presentation.execution_nodes) == 4
    )
    _require(len(deepest) == 1,
             "clean-shell demand lost its unique three-supplier frontier")
    clean_frontier = deepest[0]
    _expected_equal(
        (
            clean_frontier.frontier_id, clean_frontier.selector_id,
            clean_frontier.presentation.bridge_id,
        ),
        (
            CLEAN_SHELL_FRONTIER_ID, CLEAN_SHELL_SELECTOR_ID,
            CLEAN_SHELL_PRESENTATION_ID,
        ),
        "clean-shell representative identity",
    )

    return Plan28InputBinding(
        artifact_sha256=PLAN28_ARTIFACT_SHA256,
        artifact_byte_count=byte_count, artifact_path=path, document=root,
        exterior_frontier=exterior,
        clean_shell_frontier=clean_frontier,
        clean_shell_selector_frontiers=clean,
        grammar_hole_witnesses=hydrated_ports,
        counts=actual_counts, principal_ids=principal,
    )


def _file_digest(path: Path) -> str:
    digest = sha256()
    try:
        with path.open("rb") as handle:
            while True:
                block = handle.read(4 * 1024 * 1024)
                if not block:
                    break
                digest.update(block)
    except OSError as exc:
        raise Plan29InputError("cannot hash the Plan-28 artifact") from exc
    return digest.hexdigest()


def load_plan28_input(
    path: str | os.PathLike[str] = PLAN28_ARTIFACT_PATH,
) -> Plan28InputBinding:
    """Load the exact frozen Plan-28 artifact and bind Plan-29 entrances."""

    try:
        source = Path(path).resolve(strict=True)
        _require(source.is_file(), "Plan-28 artifact path is not a file")
        before = source.stat()
    except OSError as exc:
        raise Plan29InputError("Plan-28 artifact path cannot be resolved") from exc
    _expected_equal(before.st_size, PLAN28_ARTIFACT_BYTES, "artifact byte count")
    _expected_equal(_file_digest(source), PLAN28_ARTIFACT_SHA256,
                    "artifact SHA-256")
    try:
        document = load_plan28_wire(source)
    except Plan28WireError as exc:
        raise Plan29InputError("Plan-28 wire normalization failed") from exc
    try:
        after = source.stat()
    except OSError as exc:
        raise Plan29InputError(
            "Plan-28 artifact vanished during loading"
        ) from exc
    _require(
        (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
        == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns),
        "Plan-28 artifact changed while it was loaded",
    )
    return _bind_plan28_document(
        document, path=str(source), byte_count=before.st_size,
    )


def _is_python_executable(token: str) -> bool:
    name = os.path.basename(token).lower()
    return name.startswith("python") or name.startswith("pypy")


def _python_payload(argv: tuple[str, ...]) -> tuple[str, str] | None:
    """Return (kind, payload) only for a directly executed Python target."""

    if not argv or not _is_python_executable(argv[0]):
        return None
    index = 1
    while index < len(argv):
        token = argv[index]
        if token == "-c":
            return None
        if token == "-m":
            return ("module", argv[index + 1]) if index + 1 < len(argv) else None
        if token in _PYTHON_OPTIONS_WITH_VALUE:
            index += 2
            continue
        if token.startswith("-"):
            index += 1
            continue
        return "script", os.path.basename(token)
    return None


def is_plan27_campaign_argv(argv: Sequence[str]) -> bool:
    """Recognize an actual Plan-27 entrypoint, never a textual mention."""

    values = tuple(str(value) for value in argv)
    if not values:
        return False
    executable = os.path.basename(values[0])
    if executable in _PLAN27_ENTRYPOINTS:
        return True
    payload = _python_payload(values)
    if payload is not None:
        kind, target = payload
        if kind == "module":
            return target in _PLAN27_MODULES or target.startswith(
                _PLAN27_TEST_PREFIX
            )
        return target in _PLAN27_ENTRYPOINTS or target.startswith(
            _PLAN27_TEST_PREFIX
        )
    if executable in {"pytest", "py.test"}:
        return any(
            os.path.basename(value).startswith(_PLAN27_TEST_PREFIX)
            for value in values[1:] if not value.startswith("-")
        )
    return False


def observe_plan27_campaign_processes(
    *, proc_root: str | os.PathLike[str] = "/proc",
    excluded_pids: Sequence[int] | None = None,
    observed_at: str | None = None,
) -> tuple[str, tuple[tuple[int, tuple[str, ...]], ...]]:
    """Inspect argv tokens in procfs without grep or substring self-matches."""

    root = Path(proc_root)
    excluded = {os.getpid(), os.getppid()}
    if excluded_pids is not None:
        _require(all(type(pid) is int and pid >= 0 for pid in excluded_pids),
                 "excluded process IDs are malformed")
        excluded.update(excluded_pids)
    timestamp = observed_at or datetime.now().astimezone().isoformat(
        timespec="seconds"
    )
    _require(type(timestamp) is str and bool(timestamp),
             "process observation timestamp is absent")
    try:
        entries = tuple(root.iterdir())
    except OSError as exc:
        raise Plan29InputError("cannot inspect the process table") from exc
    hits: list[tuple[int, tuple[str, ...]]] = []
    for entry in entries:
        if not entry.name.isdigit():
            continue
        pid = int(entry.name)
        if pid in excluded:
            continue
        try:
            payload = (entry / "cmdline").read_bytes()
        except (OSError, PermissionError):
            continue
        argv = tuple(
            value.decode("utf-8", errors="replace")
            for value in payload.split(b"\0") if value
        )
        if is_plan27_campaign_argv(argv):
            hits.append((pid, argv))
    return timestamp, tuple(sorted(hits))


def inspect_plan27_metadata(
    logical_name: str, path: str | os.PathLike[str],
) -> FrozenDatabase:
    """Inspect one Plan-27 database through the audited metadata-only API."""

    allowed = {name for name, _filename, _size in PLAN27_DATABASES}
    allowed.add("recovery_schedule")
    _require(logical_name in allowed,
             "unknown Plan-27 logical database name")
    # Imported only here so loading the Plan-28 artifact cannot accidentally
    # trigger any Plan-27 code path.  This public reader opens exactly
    # ``mode=ro&immutable=1``, enables query_only, installs an authorizer that
    # denies non-metadata tables, and returns no connection.
    from u3_plan28_handoff import inspect_frozen_database

    return inspect_frozen_database(logical_name, path)


def verify_bound_plan27_metadata(
    binding: Plan28InputBinding,
) -> tuple[FrozenDatabase, ...]:
    """Recheck only the metadata identities named by the frozen handoff."""

    _require(type(binding) is Plan28InputBinding,
             "Plan-27 metadata check requires a Plan-28 input binding")
    handoff = _mapping(binding.document["handoff"], "Plan-28 handoff")
    expected_rows = tuple(_mapping(row, "frozen database") for row in _rows(
        handoff["databases"], "frozen databases",
    )) + (_mapping(handoff["recovery_schedule"], "recovery schedule"),)
    result: list[FrozenDatabase] = []
    for expected in expected_rows:
        logical_name = str(expected["logical_name"])
        row = inspect_plan27_metadata(logical_name, str(expected["path"]))
        _require(row.database_id == expected["database_id"],
                 f"{logical_name} metadata identity changed")
        result.append(row)
    return tuple(sorted(result, key=lambda row: row.logical_name))


__all__ = [
    "CLEAN_SHELL_DEMAND_ID", "CLEAN_SHELL_FRONTIER_ID",
    "CLEAN_SHELL_GUARDS", "CLEAN_SHELL_PRESENTATION_ID",
    "CLEAN_SHELL_SELECTOR_ID", "CLEAN_SHELL_UNRESOLVED_WITNESS_ID",
    "EXTERIOR_DEMAND_ID", "EXTERIOR_FRONTIER_ID", "EXTERIOR_GUARDS",
    "EXTERIOR_PRESENTATION_ID", "EXTERIOR_SELECTOR_ID",
    "EXTERIOR_UNRESOLVED_WITNESS_ID", "PLAN28_ARTIFACT_BYTES",
    "PLAN28_ARTIFACT_KIND", "PLAN28_ARTIFACT_PATH",
    "PLAN28_ARTIFACT_SCHEMA", "PLAN28_ARTIFACT_SHA256",
    "PLAN28_EXPECTED_COUNTS", "PLAN28_PRINCIPAL_IDS",
    "Plan28InputBinding", "Plan29InputError", "hydrate_bridge_node",
    "hydrate_bridge_presentation", "hydrate_closest_frontier",
    "hydrate_term_witness", "inspect_plan27_metadata",
    "is_plan27_campaign_argv", "load_plan28_input",
    "observe_plan27_campaign_processes", "verify_bound_plan27_metadata",
]
