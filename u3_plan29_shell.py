#!/usr/bin/env python3
"""Compile Plan 29's smallest exact grammar-hole production shell.

The live path reads the frozen Plan-28 JSON artifact and reconstructs only the
finite 240-row Plan-26 signing shell.  It never opens a Plan-27 database.  A
caller that already owns the live Plan-26 shell may inject it; tests may inject
both the artifact mapping and shell without invoking any upstream campaign.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from plan25_fixture_data import EXCEPTIONAL_ARM_ID
from plan26_fixture_data import MINIMUM_OVERLAP_WORD, TARGET_WITNESS_ID
from plan27_fixture_data import PLAN26_HANDOFF_ID
from plan29_shell_records import (
    B478JointRealization, HoleDemand, Plan29ShellCatalog,
    RemainingSourceProducer, SeamDerivation, ShellAudit, ShellComposite,
    ShellPrimitive, side_collision_columns, undirected_relation_id,
)
from plan28_bridge_records import canonical_terms, valid_id
from u3_branch import stable_digest
from u3_plan26_shell import compile_literal_shell


DEFAULT_PLAN28_ARTIFACT = Path("artifacts/plan28/plan28.json")
EXPECTED_PLAN28_ARTIFACT_SHA256 = (
    "b52fa4ce51389d073e5c4aaab21cb01eda0e321554ce183e925d4711f1e0923c"
)
B478_DEMAND_ID = (
    "b4789152d1d0ca3f1c5d41788e9d9cd039dd4bf1e6f7c5bba5ef1f24c77c8994"
)
EXPECTED_B478_SOURCE_PRODUCER_OPERATION_IDS = (
    "1158f80595dd483143d7b9d469966aed3cea88da340a5d9769b13aa38e92cb1a",
    "804e94ecae823ef0759a7c2b4adf37818c2d0254872e33dd072102c8c3ae7d1a",
)
PLAN26_TARGET_CORNER = ((0, 1), (0, 1), (0, 2))
MAX_PLAN28_ARTIFACT_BYTES = 256 * 1024 * 1024


class Plan29ShellError(ValueError):
    """The frozen grammar-hole input or finite signing cut is inconsistent."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan29ShellError(message)


def _field(row: object, name: str, default: object = None) -> object:
    return row.get(name, default) if isinstance(row, Mapping) else getattr(
        row, name, default,
    )


def _rows(row: object, name: str) -> tuple[object, ...]:
    value = _field(row, name, ())
    _require(
        isinstance(value, Sequence)
        and not isinstance(value, (str, bytes, bytearray)),
        f"Plan-29 input field {name} is not a row sequence",
    )
    return tuple(value)


def _identifier(row: object, *names: str) -> str:
    for name in names:
        value = _field(row, name)
        if valid_id(value):
            return str(value)
    raise Plan29ShellError(f"{type(row).__name__} has no stable identity")


def _witness(value: object) -> TermWitness:
    if type(value) is TermWitness:
        return value
    _require(isinstance(value, Mapping), "literal term body is absent")
    expected = {
        "column", "entries", "factors", "spatial_class", "profile",
        "flexible", "term_sha256",
    }
    _require(expected <= set(value), "literal term body is incomplete")
    try:
        return TermWitness(
            int(value["column"]),
            tuple(tuple(row) for row in value["entries"]),  # type: ignore[arg-type]
            tuple(tuple(row) for row in value["factors"]),  # type: ignore[arg-type]
            str(value["spatial_class"]), str(value["profile"]),
            value["flexible"], str(value["term_sha256"]),
        )
    except (TypeError, ValueError, KeyError) as error:
        raise Plan29ShellError("literal term body did not rehydrate") from error


def _literal_terms(values: object) -> tuple[TermWitness, ...]:
    _require(
        isinstance(values, Sequence)
        and not isinstance(values, (str, bytes, bytearray)),
        "literal operation side is not a sequence",
    )
    return canonical_terms(_witness(value) for value in values)


def _artifact_identity(document: Mapping[str, object]) -> str:
    bridges = _field(document, "bridges")
    chart = _field(document, "chart")
    return stable_digest({
        "schema": "plan29_injected_plan28_identity_v1",
        "campaign_schema": _field(document, "schema"),
        "bridge_atlas_id": _field(bridges, "atlas_id"),
        "chart_atlas_id": _field(chart, "atlas_id"),
        "decision_id": _field(_field(document, "decision", {}), "decision_id"),
    })


def load_plan28_artifact(
    artifact: str | Path = DEFAULT_PLAN28_ARTIFACT,
    *, expected_sha256: str | None = None,
) -> tuple[Mapping[str, object], str]:
    """Load one bounded artifact and bind its raw bytes before JSON decoding."""

    path = Path(artifact)
    encoded = path.read_bytes()
    _require(
        0 < len(encoded) <= MAX_PLAN28_ARTIFACT_BYTES,
        "Plan-28 artifact is empty or exceeds the declared Plan-29 input cap",
    )
    identity = sha256(encoded).hexdigest()
    if expected_sha256 is not None:
        _require(identity == expected_sha256,
                 "Plan-28 artifact identity differs from the frozen input")
    try:
        document = json.loads(encoded)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise Plan29ShellError("Plan-28 artifact is not canonical JSON") from error
    _require(isinstance(document, Mapping), "Plan-28 artifact root is not an object")
    return document, identity


def _register(
    registry: dict[str, TermWitness], values: Iterable[object],
) -> None:
    for value in values:
        witness = _witness(value)
        previous = registry.setdefault(witness.term_sha256, witness)
        _require(previous == witness,
                 "one term digest names two different literal witnesses")


def _demand_payloads(
    document: Mapping[str, object],
) -> dict[str, Mapping[str, object]]:
    handoff = _field(document, "handoff")
    result = {}
    for row in _rows(handoff, "demands"):
        demand_id = _identifier(row, "demand_id")
        payload = _field(row, "payload", row)
        _require(isinstance(payload, Mapping), "demand payload is absent")
        _require(_identifier(payload, "demand_id") == demand_id,
                 "demand wrapper and payload identities disagree")
        result[demand_id] = payload
    _require(len(result) == 15, "Plan-28 artifact lost one of its 15 demands")
    return result


def grammar_hole_demands(
    document: Mapping[str, object],
) -> tuple[tuple[HoleDemand, ...], tuple[TermWitness, ...]]:
    """Recover all literal holes, not merely each frontier's chosen port."""

    bridges = _field(document, "bridges")
    outcomes = tuple(
        row for row in _rows(bridges, "outcomes")
        if _field(row, "disposition") == "grammar_hole"
    )
    frontiers = {
        _identifier(row, "frontier_id"): row
        for row in _rows(bridges, "closest_frontiers")
    }
    registry: dict[str, TermWitness] = {}
    selectors: dict[str, set[str]] = defaultdict(set)
    missing_by_demand: dict[str, tuple[tuple[str, int], ...]] = {}
    for outcome in outcomes:
        demand_id = _identifier(outcome, "demand_id")
        selector_id = _identifier(outcome, "selector_id")
        frontier_id = _identifier(outcome, "closest_frontier_id")
        _require(frontier_id in frontiers,
                 "grammar-hole outcome lost its closest frontier")
        frontier = frontiers[frontier_id]
        raw_counter = _field(outcome, "best_missing_counter")
        _require(isinstance(raw_counter, Sequence),
                 "grammar-hole outcome lost its missing counter")
        counter = tuple(sorted((str(identifier), int(count))
                               for identifier, count in raw_counter))
        _require(
            counter and all(valid_id(identifier) and count > 0
                            for identifier, count in counter),
            "grammar-hole counter is empty or malformed",
        )
        previous = missing_by_demand.setdefault(demand_id, counter)
        _require(previous == counter,
                 "selectors of one demand disagree on its grammar holes")
        selectors[demand_id].add(selector_id)
        presentation = _field(frontier, "presentation")
        _require(isinstance(presentation, Mapping),
                 "grammar-hole frontier lost its literal presentation")
        _register(registry, _rows(presentation, "external_required_terms"))
        unresolved = _field(frontier, "unresolved_witness")
        if unresolved is not None:
            _register(registry, (unresolved,))

    payloads = _demand_payloads(document)
    for payload in payloads.values():
        for name in (
            "required_terms", "produced_terms", "missing_companions",
            "cooutputs",
        ):
            _register(registry, _rows(payload, name))
        for name in ("target_witness", "r2_witness"):
            value = _field(payload, name)
            if value is not None:
                _register(registry, (value,))

    demands = []
    for demand_id in sorted(missing_by_demand):
        terms = []
        for identifier, count in missing_by_demand[demand_id]:
            _require(identifier in registry,
                     "grammar-hole digest has no literal witness body")
            terms.extend(registry[identifier] for _ordinal in range(count))
        demands.append(HoleDemand.create(
            demand_id=demand_id, selector_ids=selectors[demand_id],
            missing_terms=terms,
        ))
    literal_holes = canonical_terms({
        row for demand in demands for row in demand.missing_terms
    })
    _require(
        len(outcomes) == 40 and len(demands) == 8 and len(literal_holes) == 12,
        "Plan-28 grammar-hole population changed",
    )
    return tuple(demands), literal_holes


def _target_witness(document: Mapping[str, object]) -> TermWitness:
    targets = {
        _witness(_field(payload, "target_witness"))
        for payload in _demand_payloads(document).values()
    }
    _require(
        len(targets) == 1
        and next(iter(targets)).term_sha256 == TARGET_WITNESS_ID,
        "Plan-28 demands no longer share literal d602",
    )
    return next(iter(targets))


def compact_plan26_shell(target: TermWitness) -> object:
    """Reconstruct the mathematical 240-row shell without older campaigns.

    Source-owner partitions do not enter Plan 29's cut.  The frozen Plan-26
    handoff and exceptional-cut IDs are retained so schedule/signing provenance
    agrees with a caller-supplied live shell.
    """

    handoff = SimpleNamespace(
        minimum_overlap_word=MINIMUM_OVERLAP_WORD,
        supporting_corners=(PLAN26_TARGET_CORNER,),
        target_witness=target,
        cut_id=EXCEPTIONAL_ARM_ID,
        handoff_id=PLAN26_HANDOFF_ID,
        source_owner_bindings=(),
    )
    return compile_literal_shell(handoff)


def _undirected_row_key(row: object) -> str:
    return undirected_relation_id(
        _literal_terms(_field(row, "required_terms")),
        _literal_terms(_field(row, "produced_terms")),
        schema="plan29_shell_primitive_undirected_v1",
    )


def _compile_primitives(
    shell: object, holes: Sequence[TermWitness], target: TermWitness,
) -> tuple[tuple[ShellPrimitive, ...], tuple[TermWitness, ...], int, int]:
    rows = _rows(shell, "relations")
    _require(
        bool(_field(shell, "complete", False)) and len(rows) == 240
        and _field(shell, "target_witness") == target,
        "Plan-26 shell is incomplete or belongs to another target",
    )
    complement = tuple(row for row in rows if (
        _field(row, "endpoint_disposition") == "support_only"
        and target not in (
            _literal_terms(_field(row, "required_terms"))
            + _literal_terms(_field(row, "produced_terms"))
        )
    ))
    hole_ids = {row.term_sha256 for row in holes}
    demand_facing = tuple(row for row in complement if hole_ids & {
        witness.term_sha256
        for witness in _literal_terms(_field(row, "produced_terms"))
    })
    selected_keys = {_undirected_row_key(row) for row in demand_facing}
    selected = tuple(row for row in complement
                     if _undirected_row_key(row) in selected_keys)
    private = canonical_terms({
        witness for row in selected
        for witness in (
            _literal_terms(_field(row, "required_terms"))
            + _literal_terms(_field(row, "produced_terms"))
        )
        if witness.column == target.column and witness != target
    })
    private_ids = {row.term_sha256 for row in private}
    primitives = []
    for row in selected:
        required = _literal_terms(_field(row, "required_terms"))
        produced = _literal_terms(_field(row, "produced_terms"))
        provenance = tuple(_field(row, "provenance_ids", ()))
        primitives.append(ShellPrimitive.create(
            shell_id=_identifier(shell, "shell_id"),
            schedule_row_id=_identifier(row, "schedule_row_id"),
            schedule_ordinal=int(_field(row, "schedule_ordinal")),
            corner=_field(row, "corner"),
            local_atom_index=int(_field(row, "local_atom_index")),
            signing_class_id=_identifier(row, "signing_class_id"),
            signing_ordinal=int(_field(row, "signing_ordinal")),
            representative_solution=int(_field(row, "representative_solution")),
            operational_orientation=int(_field(row, "operational_orientation")),
            required_terms=required, produced_terms=produced,
            provenance_ids=provenance,
            produced_hole_ids=tuple(hole_ids & {
                witness.term_sha256 for witness in produced
            }),
            private_required_ids=tuple(private_ids & {
                witness.term_sha256 for witness in required
            }),
            private_produced_ids=tuple(private_ids & {
                witness.term_sha256 for witness in produced
            }),
        ))
    result = tuple(sorted(primitives, key=lambda row: row.primitive_id))
    producer_counts = Counter(
        identifier for row in result for identifier in row.produced_hole_ids
    )
    _require(
        len(complement) == 210 and len(demand_facing) == 12
        and len(selected_keys) == 8 and len(result) == 16
        and len(private) == 2
        and set(producer_counts) == hole_ids
        and set(producer_counts.values()) == {1},
        "smallest shell does not uniquely cover all 12 grammar-hole ports",
    )
    return result, private, len(complement), len(demand_facing)


def _counter_terms(counter: Counter[TermWitness]) -> tuple[TermWitness, ...]:
    return canonical_terms(
        witness for witness, count in counter.items()
        for _ordinal in range(count)
    )


def _cancel_common(
    required: Sequence[TermWitness], produced: Sequence[TermWitness],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...],
           tuple[TermWitness, ...]]:
    left, right = Counter(required), Counter(produced)
    common = left & right
    left.subtract(common)
    right.subtract(common)
    return _counter_terms(+left), _counter_terms(+right), _counter_terms(common)


def _compile_composites(
    primitives: Sequence[ShellPrimitive], seams: Sequence[TermWitness],
    holes: Sequence[TermWitness],
) -> tuple[tuple[ShellComposite, ...], int, int]:
    seam_set = set(seams)
    raw_derivations = 0
    trivial_derivations = 0
    grouped: dict[
        tuple[tuple[str, ...], tuple[str, ...]],
        tuple[tuple[TermWitness, ...], tuple[TermWitness, ...],
              list[SeamDerivation]],
    ] = {}
    for first in primitives:
        for second in primitives:
            common = Counter(first.produced_terms) & Counter(
                second.required_terms,
            )
            seam_common = Counter({
                witness: count for witness, count in common.items()
                if witness in seam_set
            })
            if sum(seam_common.values()) != 1 or common != seam_common:
                continue
            raw_derivations += 1
            seam = next(iter(seam_common))
            first_remainder = Counter(first.produced_terms)
            second_remainder = Counter(second.required_terms)
            first_remainder.subtract(seam_common)
            second_remainder.subtract(seam_common)
            required, produced, _external_common = _cancel_common(
                first.required_terms + _counter_terms(+second_remainder),
                _counter_terms(+first_remainder) + second.produced_terms,
            )
            if not required or not produced:
                _require(not required and not produced,
                         "private seam made a one-sided zero relation")
                trivial_derivations += 1
                continue
            derivation = SeamDerivation.create(
                first=first, second=second, seam_term=seam,
            )
            key = (
                tuple(row.term_sha256 for row in required),
                tuple(row.term_sha256 for row in produced),
            )
            if key not in grouped:
                grouped[key] = (required, produced, [])
            else:
                _require(grouped[key][:2] == (required, produced),
                         "composite digest key aliases literal exteriors")
            grouped[key][2].append(derivation)

    hole_ids = {row.term_sha256 for row in holes}
    composites = tuple(sorted((ShellComposite.create(
        required_terms=required, produced_terms=produced,
        derivations=derivations,
        produced_hole_ids=tuple(hole_ids & {
            row.term_sha256 for row in produced
        }),
    ) for required, produced, derivations in grouped.values()),
        key=lambda row: row.composite_id))
    undirected = Counter(row.undirected_id for row in composites)
    _require(
        raw_derivations == 28 and trivial_derivations == 2
        and len(composites) == 26 and len(undirected) == 13
        and set(undirected.values()) == {2}
        and sum(bool(row.produced_hole_ids) for row in composites) == 24
        and sum(row.isolated_collision_clean for row in composites) == 22,
        "private-seam composite census changed",
    )
    return composites, raw_derivations, trivial_derivations


def _simulate_joint_order(
    source: Sequence[TermWitness],
    operations: Sequence[tuple[Sequence[TermWitness], Sequence[TermWitness]]],
) -> tuple[bool, tuple[int, ...]]:
    all_collisions = set()
    for order in permutations(operations):
        state = Counter(source)
        valid = True
        for required, produced in order:
            needed = Counter(required)
            if needed - state:
                valid = False
                break
            state.subtract(needed)
            state += Counter(produced)
            collisions = side_collision_columns(_counter_terms(+state))
            if collisions:
                all_collisions.update(collisions)
                valid = False
                break
        if valid:
            return True, tuple(sorted(all_collisions))
    return False, tuple(sorted(all_collisions))


def _b478_joint(
    document: Mapping[str, object], composites: Sequence[ShellComposite],
    primitives: Sequence[ShellPrimitive], target: TermWitness,
    demands: Sequence[HoleDemand],
) -> B478JointRealization:
    payload = _demand_payloads(document)[B478_DEMAND_ID]
    target_relation_id = _identifier(payload, "relation_id")
    g_required = _literal_terms(_field(payload, "required_terms"))
    g_produced = _literal_terms(_field(payload, "produced_terms"))
    _require(term_sum(g_required) == term_sum(g_produced),
             "b478 designated G is not an exact relation")
    missing_ids = {
        row.term_sha256
        for demand in demands if demand.demand_id == B478_DEMAND_ID
        for row in demand.missing_terms
    }
    matches = tuple(row for row in composites if missing_ids <= {
        witness.term_sha256 for witness in row.produced_terms
    })
    _require(len(matches) == 1,
             "b478 no longer has one private-seam full-cover composite")
    composite = matches[0]
    _require(len(composite.derivations) == 1,
             "b478 composite has ambiguous primitive provenance")
    derivation = composite.derivations[0]
    primitive_by_id = {row.primitive_id: row for row in primitives}
    first = primitive_by_id[derivation.first_primitive_id]
    second = primitive_by_id[derivation.second_primitive_id]
    required, produced, target_common = _cancel_common(
        composite.required_terms + g_required,
        composite.produced_terms + g_produced,
    )
    internal = canonical_terms((derivation.seam_term,) + target_common)
    cooutputs = tuple(row for row in produced if row != target)
    sequential, collisions = _simulate_joint_order(
        required,
        (
            (first.required_terms, first.produced_terms),
            (second.required_terms, second.produced_terms),
            (g_required, g_produced),
        ),
    )
    _require(
        not sequential and collisions == (61_361,)
        and len(required) == 1 and len(produced) == 2
        and target in produced and len(cooutputs) == 1,
        "b478 target-inclusive closure changed its atomic/sequential boundary",
    )
    return B478JointRealization.create(
        demand_id=B478_DEMAND_ID,
        target_relation_id=target_relation_id,
        shell_composite_id=composite.composite_id,
        shell_primitive_ids=(first.primitive_id, second.primitive_id),
        target_relation_required_terms=g_required,
        target_relation_produced_terms=g_produced,
        required_terms=required, produced_terms=produced,
        physical_cooutput_terms=cooutputs,
        internal_cancelled_terms=internal,
        target_witness_id=target.term_sha256,
        remaining_source_witness_id=required[0].term_sha256,
        sequential_collision_columns=collisions,
        sequentially_executable=sequential,
    )


def _physical_cooutputs(
    node: Mapping[str, object], produced: Sequence[TermWitness],
) -> tuple[TermWitness, ...]:
    raw = _field(node, "physical_cooutput_counter", ())
    _require(isinstance(raw, Sequence),
             "artifact node physical cooutput counter is malformed")
    by_id: dict[str, list[TermWitness]] = defaultdict(list)
    for witness in produced:
        by_id[witness.term_sha256].append(witness)
    output = []
    for identifier, count in raw:
        _require(valid_id(identifier) and type(count) is int and count > 0,
                 "artifact node physical cooutput entry is malformed")
        _require(len(by_id[str(identifier)]) >= count,
                 "physical cooutput counter has no literal produced witness")
        output.extend(by_id[str(identifier)][:count])
    return canonical_terms(output)


def _b478_source_producers(
    document: Mapping[str, object], source: TermWitness,
) -> tuple[RemainingSourceProducer, ...]:
    bridges = _field(document, "bridges")
    presentations = list(_rows(bridges, "bridges"))
    presentations.extend(
        _field(row, "presentation")
        for row in _rows(bridges, "closest_frontiers")
    )
    nodes_by_operation: dict[str, Mapping[str, object]] = {}
    semantic_by_operation: dict[str, tuple[object, ...]] = {}
    for presentation in presentations:
        if not isinstance(presentation, Mapping):
            continue
        for raw_node in _rows(presentation, "execution_nodes"):
            _require(isinstance(raw_node, Mapping),
                     "artifact execution node is not an object")
            produced = _literal_terms(_field(raw_node, "produced_terms"))
            if source not in produced:
                continue
            _require(_field(raw_node, "role") == "fixed_service",
                     "b478 remaining source is produced by a non-fixed node")
            operation_id = _identifier(raw_node, "operation_id")
            required = _literal_terms(_field(raw_node, "required_terms"))
            semantic = (
                tuple(row.term_sha256 for row in required),
                tuple(row.term_sha256 for row in produced),
                tuple(_field(raw_node, "resource_ids", ())),
                tuple(_field(raw_node, "represented_service_ids", ())),
            )
            previous = semantic_by_operation.setdefault(operation_id, semantic)
            _require(previous == semantic,
                     "one producer operation has two artifact semantics")
            candidate = nodes_by_operation.get(operation_id)
            if candidate is None or _identifier(
                raw_node, "node_id",
            ) < _identifier(candidate, "node_id"):
                nodes_by_operation[operation_id] = raw_node
    result = []
    for operation_id, node in nodes_by_operation.items():
        required = _literal_terms(_field(node, "required_terms"))
        produced = _literal_terms(_field(node, "produced_terms"))
        result.append(RemainingSourceProducer.create(
            artifact_node_id=_identifier(node, "node_id"),
            operation_id=operation_id,
            required_terms=required, produced_terms=produced,
            physical_cooutput_terms=_physical_cooutputs(node, produced),
            resource_ids=tuple(_field(node, "resource_ids", ())),
            provenance_ids=tuple(_field(node, "provenance_ids", ())),
            represented_service_ids=tuple(_field(
                node, "represented_service_ids", (),
            )),
            remaining_source_witness_id=source.term_sha256,
        ))
    output = tuple(sorted(result, key=lambda row: row.producer_id))
    _require(
        len(output) == 2
        and tuple(sorted(row.operation_id for row in output))
        == EXPECTED_B478_SOURCE_PRODUCER_OPERATION_IDS,
        "artifact no longer carries exactly two b478 source producers",
    )
    return output


def _compile(
    document: Mapping[str, object], artifact_sha256: str, shell: object | None,
) -> Plan29ShellCatalog:
    _require(_field(document, "schema")
             == "plan28_causal_port_bridge_campaign_v1",
             "input is not the definitive Plan-28 campaign schema")
    demands, holes = grammar_hole_demands(document)
    target = _target_witness(document)
    source_shell = compact_plan26_shell(target) if shell is None else shell
    primitives, seams, complement_count, facing_count = _compile_primitives(
        source_shell, holes, target,
    )
    composites, raw_count, trivial_count = _compile_composites(
        primitives, seams, holes,
    )
    joint = _b478_joint(
        document, composites, primitives, target, demands,
    )
    source = next(row for row in joint.required_terms
                  if row.term_sha256 == joint.remaining_source_witness_id)
    producers = _b478_source_producers(document, source)
    audit = ShellAudit.create(
        artifact_sha256=artifact_sha256,
        grammar_hole_outcome_count=40,
        grammar_hole_demand_count=len(demands),
        grammar_hole_witness_count=len(holes),
        plan26_shell_row_count=len(_rows(source_shell, "relations")),
        support_only_complement_count=complement_count,
        demand_facing_row_count=facing_count,
        undirected_primitive_count=len({row.undirected_id
                                        for row in primitives}),
        directed_primitive_count=len(primitives),
        private_seam_count=len(seams),
        raw_seam_derivation_count=raw_count,
        trivial_seam_derivation_count=trivial_count,
        directed_composite_count=len(composites),
        undirected_composite_count=len({row.undirected_id
                                        for row in composites}),
        hole_producing_composite_count=sum(
            bool(row.produced_hole_ids) for row in composites
        ),
        isolated_collision_clean_composite_count=sum(
            row.isolated_collision_clean for row in composites
        ),
        hole_profile_counts=tuple(sorted(Counter(
            row.profile for row in holes
        ).items())),
        hole_spatial_counts=tuple(sorted(Counter(
            row.spatial_class for row in holes
        ).items())),
        b478_source_producer_count=len(producers),
        complete=True,
    )
    return Plan29ShellCatalog.create(
        artifact_sha256=artifact_sha256,
        plan26_shell_id=_identifier(source_shell, "shell_id"),
        target_witness=target, hole_demands=demands, hole_terms=holes,
        private_seam_terms=seams, primitives=primitives,
        composites=composites, b478_joint=joint,
        b478_source_witness=source, b478_source_producers=producers,
        audit=audit,
    )


@lru_cache(maxsize=1)
def _compile_default() -> Plan29ShellCatalog:
    document, identity = load_plan28_artifact(
        DEFAULT_PLAN28_ARTIFACT,
        expected_sha256=EXPECTED_PLAN28_ARTIFACT_SHA256,
    )
    return _compile(document, identity, None)


def compile_plan29_shell(
    artifact: Mapping[str, object] | str | Path | None = None, *,
    shell: object | None = None, artifact_sha256: str | None = None,
) -> Plan29ShellCatalog:
    """Compile the bounded shell from frozen or dependency-injected objects."""

    if artifact is None and shell is None and artifact_sha256 is None:
        return _compile_default()
    if artifact is None:
        document, identity = load_plan28_artifact(
            DEFAULT_PLAN28_ARTIFACT,
            expected_sha256=EXPECTED_PLAN28_ARTIFACT_SHA256,
        )
    elif isinstance(artifact, Mapping):
        document = artifact
        identity = artifact_sha256 or _artifact_identity(document)
    else:
        document, identity = load_plan28_artifact(
            artifact, expected_sha256=artifact_sha256,
        )
    _require(valid_id(identity), "Plan-28 artifact identity is malformed")
    return _compile(document, identity, shell)


compile_shell = compile_plan29_shell


__all__ = [
    "B478_DEMAND_ID", "DEFAULT_PLAN28_ARTIFACT",
    "EXPECTED_B478_SOURCE_PRODUCER_OPERATION_IDS",
    "EXPECTED_PLAN28_ARTIFACT_SHA256", "PLAN26_TARGET_CORNER",
    "Plan29ShellError", "compact_plan26_shell", "compile_plan29_shell",
    "compile_shell", "grammar_hole_demands", "load_plan28_artifact",
]
