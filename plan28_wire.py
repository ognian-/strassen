#!/usr/bin/env python3
"""Load and independently recheck a serialized Plan-28 campaign artifact.

The producer checks rich in-memory records before writing JSON.  JSON has a
few deliberately compact representations which are not accepted directly by
``plan28_check``: rational numbers are numerator/denominator pairs, bridge
cooutputs are stored as counters over the already serialized produced terms,
and the catalog's generic bridge-node tuple is represented by the identical
decoded-node tuple plus its IDs.  This module restores only those redundant
representations.  It does not rebuild or replace mathematical payloads.

The compact Plan-28 JSON does not duplicate the large live Plan-26/27 object
graph.  The recheck reconstructs that graph from the repository's frozen
fixture compilers, then lets the existing independent checker read only the
declared Plan-27 metadata.  It never resumes a Plan-27 search or population
checker.
"""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import json
from math import gcd
from pathlib import Path
from typing import Mapping, MutableMapping, Sequence


class Plan28WireError(ValueError):
    """A serialized Plan-28 artifact lost or changed required information."""


_SEMANTIC_POPULATION_ORDER = ("D", "A", "Q", "S", "M", "K", "Z", "L")
_MEASUREMENT_VECTOR_ORDER = (
    "F", "U", "R", "C", "W", "B", "S", "M", "Z", "L", "X",
)
_MEASUREMENT_VECTOR_FIELDS = {
    "F": "families", "U": "unit_decoded", "R": "localized",
    "C": "deficient", "B": "bridges", "S": "source_ready",
    "M": "materialized", "Z": "complete_routes", "L": "ambiguities",
    "X": "exhausted_selectors",
}


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan28WireError(message)


def _valid_id(value: object) -> bool:
    return (
        type(value) is str and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _fraction(value: object, label: str) -> Fraction:
    _require(
        isinstance(value, Sequence)
        and not isinstance(value, (str, bytes, bytearray))
        and len(value) == 2
        and type(value[0]) is int and type(value[1]) is int
        and value[1] > 0 and gcd(value[0], value[1]) == 1,
        f"{label} is not a canonical rational pair",
    )
    return Fraction(value[0], value[1])


def _normalize_polynomials(value: object, path: str = "artifact") -> None:
    """Replace only coefficients inside canonical sparse-polynomial records."""

    if isinstance(value, MutableMapping):
        if "variable_count" in value and "terms" in value:
            count = value["variable_count"]
            terms = value["terms"]
            _require(type(count) is int and 0 <= count <= 16,
                     f"{path} has an invalid polynomial variable count")
            _require(isinstance(terms, list),
                     f"{path} polynomial terms are not a JSON array")
            for ordinal, term in enumerate(terms):
                _require(isinstance(term, list) and len(term) == 2,
                         f"{path}.terms[{ordinal}] is malformed")
                exponent, coefficient = term
                _require(
                    isinstance(exponent, list) and len(exponent) == count
                    and all(type(power) is int and power >= 0
                            for power in exponent),
                    f"{path}.terms[{ordinal}] has a malformed exponent",
                )
                term[1] = _fraction(
                    coefficient, f"{path}.terms[{ordinal}].coefficient",
                )
        for key, child in tuple(value.items()):
            _normalize_polynomials(child, f"{path}.{key}")
    elif isinstance(value, list):
        for ordinal, child in enumerate(value):
            _normalize_polynomials(child, f"{path}[{ordinal}]")


def _normalize_family_rationals(catalog: MutableMapping[str, object]) -> None:
    families = catalog.get("families")
    _require(isinstance(families, list), "catalog families are absent")
    for family_ordinal, family in enumerate(families):
        _require(isinstance(family, MutableMapping),
                 "catalog family is not an object")
        gauge = family.get("gauge_slice")
        _require(isinstance(gauge, MutableMapping),
                 "catalog family lost its gauge slice")
        normalized = gauge.get("normalized_factor_entries")
        _require(isinstance(normalized, list),
                 "gauge normalization is not an array")
        for entry_ordinal, entry in enumerate(normalized):
            _require(isinstance(entry, list) and len(entry) == 4,
                     "gauge normalization entry is malformed")
            entry[3] = _fraction(
                entry[3],
                f"families[{family_ordinal}].normalized_factor_entries"
                f"[{entry_ordinal}]",
            )

    decoders = catalog.get("decoders")
    _require(isinstance(decoders, list), "catalog decoders are absent")
    for decoder_ordinal, decoder in enumerate(decoders):
        _require(isinstance(decoder, MutableMapping),
                 "catalog decoder is not an object")
        blocks = decoder.get("blocks")
        _require(isinstance(blocks, list), "decoder blocks are absent")
        for block_ordinal, block in enumerate(blocks):
            _require(isinstance(block, MutableMapping),
                     "decoder block is not an object")
            matrix = block.get("matrix")
            visible = block.get("visible_rows")
            _require(isinstance(matrix, list) and isinstance(visible, list),
                     "decoder block lost its matrix or visible rows")
            for row_ordinal, row in enumerate(matrix):
                _require(isinstance(row, list), "pivot row is not an array")
                for column_ordinal, coefficient in enumerate(row):
                    row[column_ordinal] = _fraction(
                        coefficient,
                        f"decoders[{decoder_ordinal}].blocks[{block_ordinal}]"
                        f".matrix[{row_ordinal}][{column_ordinal}]",
                    )
            for row_ordinal, row in enumerate(visible):
                _require(isinstance(row, list),
                         "visible decoder row is not an array")
                for term_ordinal, term in enumerate(row):
                    _require(isinstance(term, list) and len(term) == 2,
                             "visible decoder summand is malformed")
                    term[1] = _fraction(
                        term[1],
                        f"decoders[{decoder_ordinal}].blocks[{block_ordinal}]"
                        f".visible_rows[{row_ordinal}][{term_ordinal}]",
                    )


def _canonical_json(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True)


def _mapping_pairs(value: object, label: str) -> list[list[object]]:
    _require(isinstance(value, Mapping), f"{label} is not a JSON object")
    rows = [[str(key), item] for key, item in sorted(value.items())]
    _require(len({key for key, _item in rows}) == len(rows),
             f"{label} repeats a key")
    return rows


def _population_pairs(value: object) -> list[list[object]]:
    """Restore the declared Plan-27 semantic population-vector order.

    JSON objects preserve values but do not bind the tuple order used by the
    frozen scientific record.  This is intentionally narrower than a generic
    reordering rule: an omitted, renamed, or additional coordinate is a wire
    error rather than something the loader guesses how to interpret.
    """

    _require(isinstance(value, Mapping),
             "handoff.populations is not a JSON object")
    _require(
        set(value) == set(_SEMANTIC_POPULATION_ORDER)
        and all(type(key) is str for key in value),
        "handoff.populations has the wrong semantic coordinates",
    )
    return [[key, value[key]] for key in _SEMANTIC_POPULATION_ORDER]


def _normalize_database(row: object, label: str) -> None:
    _require(isinstance(row, MutableMapping), f"{label} is not an object")
    _require(row.get("schema") == "plan28_frozen_database_v1",
             f"{label} has the wrong wire schema")
    database_schema = row.get("database_schema")
    _require(type(database_schema) is str and bool(database_schema),
             f"{label} lost its declared database schema")
    scientific = row.get("scientific_ids")
    row["scientific_ids"] = _mapping_pairs(
        scientific, f"{label}.scientific_ids",
    )
    observed = row.get("observed_stat")
    _require(isinstance(observed, Mapping)
             and set(observed) == {"device", "inode", "byte_count", "mtime_ns"}
             and all(type(observed[name]) is int for name in observed),
             f"{label}.observed_stat is malformed")
    row["observed_stat"] = [
        observed["device"], observed["inode"], observed["byte_count"],
        observed["mtime_ns"],
    ]
    # The dataclass field named ``schema`` means the SQLite scientific schema;
    # the wire-level record schema remains available as the checked constant
    # above and as the fixed value rebuilt by ``_database_payload``.
    row["schema"] = database_schema


def _normalize_handoff(handoff: object) -> None:
    _require(isinstance(handoff, MutableMapping),
             "Plan-28 artifact handoff is not an object")
    _require(handoff.get("schema") == "plan28_plan27_paused_handoff_v1",
             "Plan-28 artifact handoff has the wrong schema")
    for name in (
        "compact_source_ids", "authority_counts",
        "replay_failure_counts", "analysis_counts",
    ):
        handoff[name] = _mapping_pairs(handoff.get(name), f"handoff.{name}")
    handoff["populations"] = _population_pairs(handoff.get("populations"))

    databases = handoff.get("databases")
    _require(isinstance(databases, list), "handoff databases are absent")
    for ordinal, database in enumerate(databases):
        _normalize_database(database, f"handoff.databases[{ordinal}]")
    _normalize_database(handoff.get("recovery_schedule"),
                        "handoff.recovery_schedule")

    demands = handoff.get("demands")
    _require(isinstance(demands, list), "handoff demands are absent")
    for ordinal, demand in enumerate(demands):
        _require(isinstance(demand, MutableMapping)
                 and isinstance(demand.get("payload"), Mapping),
                 f"handoff.demands[{ordinal}] lost its payload")
        demand["payload_json"] = _canonical_json(demand["payload"])

    selectors = handoff.get("selectors")
    _require(isinstance(selectors, list), "handoff selectors are absent")
    for ordinal, selector in enumerate(selectors):
        _require(isinstance(selector, MutableMapping)
                 and selector.get("schema") == "plan28_frozen_selector_v1"
                 and isinstance(selector.get("original_payload"), Mapping),
                 f"handoff.selectors[{ordinal}] is malformed")
        selector["original_payload_json"] = _canonical_json(
            selector["original_payload"],
        )
        encoded = selector.get("membership_hex")
        _require(type(encoded) is str and len(encoded) % 2 == 0,
                 f"handoff.selectors[{ordinal}] has malformed membership hex")
        try:
            selector["membership_bitmap"] = bytes.fromhex(encoded)
        except ValueError as error:
            raise Plan28WireError(
                f"handoff.selectors[{ordinal}] has malformed membership hex"
            ) from error

    observation = handoff.get("operational_observation")
    _require(isinstance(observation, Mapping)
             and isinstance(observation.get("active_plan27_processes"), list),
             "handoff operational observation is malformed")
    handoff["active_plan27_processes"] = observation[
        "active_plan27_processes"
    ]


def _restore_bridge_cooutputs(value: object, path: str = "artifact") -> None:
    """Restore the literal cooutput list from its bound produced-side counter."""

    if isinstance(value, MutableMapping):
        if value.get("schema") == "plan28_bridge_node_v2":
            produced = value.get("produced_terms")
            encoded = value.get("physical_cooutput_counter")
            _require(isinstance(produced, list) and isinstance(encoded, list),
                     f"{path} bridge node lost produced/cooutput data")
            requested: Counter[str] = Counter()
            previous: str | None = None
            for ordinal, pair in enumerate(encoded):
                _require(
                    isinstance(pair, list) and len(pair) == 2
                    and _valid_id(pair[0]) and type(pair[1]) is int
                    and pair[1] > 0
                    and (previous is None or previous < pair[0]),
                    f"{path}.physical_cooutput_counter[{ordinal}] is malformed",
                )
                requested[pair[0]] = pair[1]
                previous = pair[0]
            restored = []
            for term in produced:
                _require(isinstance(term, Mapping)
                         and _valid_id(term.get("term_sha256")),
                         f"{path} contains a malformed produced term")
                identifier = str(term["term_sha256"])
                if requested[identifier]:
                    restored.append(term)
                    requested[identifier] -= 1
            _require(not +requested,
                     f"{path} cooutput counter is not a produced submultiset")
            value["physical_cooutput_terms"] = restored
        for key, child in tuple(value.items()):
            if key != "physical_cooutput_terms":
                _restore_bridge_cooutputs(child, f"{path}.{key}")
    elif isinstance(value, list):
        for ordinal, child in enumerate(value):
            _restore_bridge_cooutputs(child, f"{path}[{ordinal}]")


def _tuplify(value: object) -> object:
    if isinstance(value, MutableMapping):
        for key, child in tuple(value.items()):
            value[key] = _tuplify(child)
        return value
    if isinstance(value, list):
        return tuple(_tuplify(child) for child in value)
    return value


def _restore_parser_control_lists(
    document: MutableMapping[str, object],
) -> None:
    """Restore the three list-valued fields in the parser-control payload.

    ``check_parser_controls`` reconstructs a payload whose other fields are
    scalars.  These are the only three fields for which its literal payload
    comparison distinguishes JSON arrays (lists) from in-memory tuples.
    Their contents remain untouched and are subsequently rebound by the
    independent decoder/presentation reconstruction and payload digests.
    """

    row = document.get("parser_controls")
    _require(isinstance(row, MutableMapping)
             and row.get("schema")
             == "plan28_parser_control_reconstruction_v1",
             "Plan-28 artifact lost its parser-control payload")
    fields = (
        ("decoded_terminal_node_ids", "decoded_sector_terminal_count"),
        ("decoded_decoder_ids", "decoded_decoder_count"),
        ("composed_presentation_ids", "composed_presentation_count"),
    )
    restored: dict[str, list[str]] = {}
    for name, count_name in fields:
        values = row.get(name)
        count = row.get(count_name)
        _require(
            isinstance(values, tuple)
            and type(count) is int and len(values) == count == 6
            and values == tuple(sorted(set(values)))
            and all(_valid_id(value) for value in values),
            f"parser_controls.{name} is not the canonical six-ID array",
        )
        restored[name] = list(values)
    _require(
        restored["composed_presentation_ids"]
        == restored["decoded_terminal_node_ids"],
        "parser-control composed IDs differ from its decoded terminals",
    )
    for name, values in restored.items():
        row[name] = values


def _restore_measurement_coordinates(
    document: MutableMapping[str, object],
) -> None:
    """Hydrate scalar coordinates represented exactly once by the F..X vector."""

    row = document.get("measurements")
    _require(isinstance(row, MutableMapping)
             and row.get("schema") == "plan28_measurements_v2",
             "Plan-28 artifact lost its measurement payload")
    vector = row.get("vector")
    _require(
        isinstance(vector, tuple) and len(vector) == len(
            _MEASUREMENT_VECTOR_ORDER
        )
        and all(isinstance(pair, tuple) and len(pair) == 2
                for pair in vector),
        "measurement vector is malformed",
    )
    labels = tuple(pair[0] for pair in vector)
    _require(labels == _MEASUREMENT_VECTOR_ORDER,
             "measurement vector has the wrong or duplicate coordinate order")
    _require(all(type(pair[1]) is int and pair[1] >= 0 for pair in vector),
             "measurement vector contains a negative/nonintegral value")
    values = {str(label): value for label, value in vector}

    minimum = row.get("minimum_width")
    width = values["W"]
    _require(
        (minimum is None and width == 0)
        or (type(minimum) is int and minimum > 0 and width == minimum),
        "measurement W does not encode its minimum width",
    )
    for label, name in _MEASUREMENT_VECTOR_FIELDS.items():
        _require(name not in row,
                 f"wire measurement unexpectedly duplicates {name}")
        row[name] = values[label]


def normalize_plan28_wire(document: object) -> MutableMapping[str, object]:
    """Normalize one decoded JSON document without changing its semantics."""

    _require(isinstance(document, MutableMapping),
             "Plan-28 artifact root is not an object")
    _require(document.get("schema") == "plan28_causal_port_bridge_campaign_v1",
             "Plan-28 artifact has the wrong schema")
    catalog = document.get("port_catalog")
    _require(isinstance(catalog, MutableMapping),
             "Plan-28 artifact lost its port catalog")

    _normalize_polynomials(document)
    _normalize_family_rationals(catalog)
    _normalize_handoff(document.get("handoff"))
    _restore_bridge_cooutputs(document)

    decoded = catalog.get("decoded_nodes")
    decoded_ids = catalog.get("decoded_node_ids")
    bridge_ids = catalog.get("bridge_node_ids")
    _require(
        isinstance(decoded, list)
        and isinstance(decoded_ids, list) and isinstance(bridge_ids, list)
        and decoded_ids == bridge_ids
        and decoded_ids == [row.get("node_id") for row in decoded
                            if isinstance(row, Mapping)]
        and catalog.get("decoded_node_count") == len(decoded)
        and catalog.get("bridge_node_count") == len(decoded),
        "compact catalog bridge-node alias is not exactly recoverable",
    )
    _require("bridge_nodes" not in catalog,
             "wire catalog unexpectedly duplicates generic bridge nodes")
    catalog["bridge_nodes"] = decoded
    normalized = _tuplify(document)
    _require(isinstance(normalized, MutableMapping),
             "normalized Plan-28 artifact is not an object")
    _restore_parser_control_lists(normalized)
    _restore_measurement_coordinates(normalized)
    return normalized


def load_plan28_wire(path: str | Path) -> MutableMapping[str, object]:
    source = Path(path)
    try:
        with source.open("r", encoding="utf-8") as handle:
            document = json.load(
                handle,
                parse_constant=lambda value: (_ for _ in ()).throw(
                    Plan28WireError(f"non-finite JSON constant {value}")
                ),
            )
    except (OSError, json.JSONDecodeError) as error:
        raise Plan28WireError(f"cannot read Plan-28 JSON: {error}") from error
    return normalize_plan28_wire(document)


def _plain(value: object) -> object:
    if isinstance(value, Fraction):
        return [value.numerator, value.denominator]
    if isinstance(value, Mapping):
        return {str(key): _plain(child) for key, child in value.items()}
    if isinstance(value, Sequence) and not isinstance(
        value, (str, bytes, bytearray)
    ):
        return [_plain(child) for child in value]
    return value


def _restore_relative_presentations(
    artifact: MutableMapping[str, object], compiled: object,
) -> None:
    """Restore node bodies omitted behind presentation hashes in compact JSON."""

    relative = artifact.get("relative_molecules")
    _require(isinstance(relative, MutableMapping),
             "Plan-28 artifact lost its relative catalog")
    primitives = tuple(getattr(compiled, "primitive_nodes", ()))
    variants = tuple(getattr(compiled, "variant_nodes", ()))
    _require(len(primitives) == 4 and len(variants) == 143,
             "local relative compiler did not reconstruct the 4/143 shelf")
    expected_primitive = tuple(
        str(getattr(row, "presentation_sha256")) for row in primitives
    )
    expected_variant = tuple(
        str(getattr(row, "presentation_sha256")) for row in variants
    )
    _require(
        str(relative.get("catalog_id")) == str(getattr(compiled, "catalog_id"))
        and tuple(relative.get("primitive_presentation_sha256s", ()))
        == expected_primitive
        and tuple(relative.get("variant_presentation_sha256s", ()))
        == expected_variant
        and tuple(relative.get("fiber_ids", ()))
        == tuple(str(row.fiber_id) for row in getattr(compiled, "fibers", ()))
        and tuple(relative.get("derivation_ids", ()))
        == tuple(str(row.derivation_id)
                 for row in getattr(compiled, "derivations", ()))
        and tuple(relative.get("relation_ids", ()))
        == tuple(str(row.relation_id) for row in getattr(compiled, "relations", ()))
        and tuple(relative.get("bridge_node_ids", ()))
        == tuple(str(row.node_id) for row in getattr(compiled, "bridge_nodes", ())),
        "compact relative catalog IDs disagree with the reconstructed shelf",
    )
    _require("primitive_nodes" not in relative and "variant_nodes" not in relative,
             "wire relative catalog unexpectedly duplicates presentation nodes")
    relative["primitive_nodes"] = primitives
    relative["variant_nodes"] = variants


def recheck_plan28_artifact(path: str | Path) -> dict[str, object]:
    """Run the complete bounded checker over one serialized artifact."""

    artifact = load_plan28_wire(path)
    from plan28_check import check_plan28_campaign
    from u3_plan27_handoff import compile_plan27_handoff
    from u3_plan27_interfaces import compile_demand_interfaces
    from u3_plan28_relative import compile_relative_molecule_catalog

    live_handoff = compile_plan27_handoff()
    interfaces = compile_demand_interfaces(live_handoff)
    _restore_relative_presentations(
        artifact, compile_relative_molecule_catalog(),
    )
    checked = check_plan28_campaign(
        paused_handoff=artifact["handoff"],
        live_handoff=live_handoff,
        interface_atlas=interfaces,
        catalog=artifact["port_catalog"],
        relative_catalog=artifact["relative_molecules"],
        relative_incidence=artifact["relative_initial_demand_incidence"],
        controls=artifact["controls"],
        bridge_atlas=artifact["bridges"],
        parser_controls=artifact["parser_controls"],
        replays=artifact["replays"],
        chart=artifact["chart"],
        measurements=artifact["measurements"],
        decision=artifact["decision"],
    )
    embedded = _plain(artifact["independent_check"])
    actual = _plain(checked)
    _require(actual == embedded,
             "replayed independent-check report differs from the embedded report")
    return checked


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    arguments = parser.parse_args()
    report = recheck_plan28_artifact(arguments.artifact)
    print(json.dumps(_plain(report), sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()


__all__ = [
    "Plan28WireError", "load_plan28_wire", "normalize_plan28_wire",
    "recheck_plan28_artifact",
]
