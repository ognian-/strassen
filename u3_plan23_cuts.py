#!/usr/bin/env python3
"""Compile Plan 23's seven exact ``A+`` entrance cuts and relative nerve.

The seven arms are derived directly from raw Plan-22 incidence rows.  The
Plan-22 campaign's selected cut and reported 7/2/8 quotient are never used as
construction input.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from typing import Iterable, Mapping, Sequence

from plan17_records import TermWitness, term_sum
from plan22_records import SourceOwnerBinding, full_witness_class_id
from plan23_records import (
    AEntranceCut, AStarRelation, CutAncestry, CutGeometry,
    CutQuotientClass, Plan23CutAtlas, StarOrientation,
)
from u3_branch import stable_digest


class Plan23CutError(ValueError):
    """The raw interface no longer yields the declared seven-arm object."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan23CutError(message)


def _canonical_witnesses(
    values: Iterable[TermWitness],
) -> tuple[TermWitness, ...]:
    return tuple(sorted(values, key=lambda row: (
        row.term_key, full_witness_class_id(row), row.term_sha256,
    )))


def _side_signature(values: Sequence[TermWitness]) -> tuple[str, ...]:
    return tuple(sorted(full_witness_class_id(row) for row in values))


def _operation_id(value: object) -> str:
    identifier = getattr(value, "operation_id", None)
    _require(type(identifier) is str and identifier,
             "registry operation has no stable ID")
    return identifier


def _operation_sides(
    value: object,
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    required = _canonical_witnesses(tuple(getattr(value, "required_terms")))
    produced = _canonical_witnesses(tuple(getattr(value, "produced_terms")))
    return required, produced


def continuation_identity(
    cut_id: str, r1_consumer_operation_id: str,
    one_hole_x_item_id: str,
) -> str:
    """Bind one member of the ``7 x 4 x 4`` continuation product."""

    return stable_digest({
        "schema": "plan23_continuation_identity_v1",
        "cut_id": cut_id,
        "R1_consumer_operation_id": r1_consumer_operation_id,
        "one_hole_X_item_id": one_hole_x_item_id,
    })


def _source_view(source_state: object) -> object:
    """Return the exact coordinate view behind either accepted state API.

    Plan 21 exposes its named source directly, whereas the Plan-22 contract
    layer deliberately wraps the same state in ``ExactContextState``.  Cuts
    are properties of the coordinate state, not of the route-local resource
    counters on that wrapper, so all geometric reads go through this adapter.
    """

    view = getattr(source_state, "view", source_state)
    return getattr(view, "coordinate_state", view)


def _source_future_id(source_state: object) -> str:
    view = _source_view(source_state)
    identifier = getattr(
        source_state, "future_id",
        getattr(view, "future_id", getattr(view, "source_future_id", None)),
    )
    _require(type(identifier) is str and identifier,
             "named source has no stable future ID")
    return identifier


def _source_v_cells(source_state: object) -> tuple[int, ...]:
    view = _source_view(source_state)
    defect = getattr(view, "defect", None)
    profile = getattr(view, "profile", None)
    values = getattr(defect, "v_cells", None)
    if values is None:
        values = getattr(profile, "v_cells", None)
    _require(values is not None, "named source has no exact defect profile")
    return tuple(values)


def _source_root_seeds(source_state: object) -> tuple[int, ...]:
    view = _source_view(source_state)
    seeds = getattr(view, "root_seed_columns", None)
    if seeds is None:
        coordinate_state = getattr(view, "coordinate_state", None)
        seeds = getattr(coordinate_state, "root_seed_columns", ())
    return tuple(seeds)


def _source_bindings(source_state: object) -> tuple[SourceOwnerBinding, ...]:
    rows = tuple(getattr(_source_view(source_state), "terms", ()))
    bindings = tuple(sorted((
        SourceOwnerBinding(row.witness, tuple(row.owners), str(row.origin))
        for row in rows
    ), key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
    )))
    _require(
        len(bindings) == 25
        and len({full_witness_class_id(row.witness) for row in bindings}) == 25,
        "named source is not 25 distinct full-witness occurrences",
    )
    return bindings


def _supporting_corners(witness: TermWitness) -> tuple[
    tuple[tuple[int, int], tuple[int, int], tuple[int, int]], ...
]:
    from u3_compiler import support_from_mask
    from u3_moves import corners

    supports = tuple(set(support_from_mask(mask))
                     for mask in witness.support_masks)
    output = []
    for corner in corners():
        i_values, j_values, k_values = corner
        allowed = (
            set(product(i_values, j_values)),
            set(product(j_values, k_values)),
            set(product(i_values, k_values)),
        )
        if all(support <= domain
               for support, domain in zip(supports, allowed, strict=True)):
            output.append(corner)
    result = tuple(sorted(output))
    _require(result, "cap-two witness belongs to no embedded U2 corner")
    return result


def _geometry(witness: TermWitness, old_v_cells: Sequence[int]) -> CutGeometry:
    from u3_anchor import base_corner_cells
    from u3_compiler import compile_columns

    record = compile_columns()[witness.column]
    cells = tuple(cell for cell, _ in witness.entries)
    corner = set(base_corner_cells())
    supporting = _supporting_corners(witness)
    overlap = tuple(
        "".join(str(len(set(pair) & {0, 1})) for pair in candidate)
        for candidate in supporting
    )
    return CutGeometry.create(
        witness=witness,
        factor_support_masks=witness.support_masks,
        expanded_cells=cells,
        profile=record.profile,
        spatial_class=witness.spatial_class,
        goal_bucket=record.goal_bucket,
        goal_pins=record.goal_pins,
        curvature=record.local_rectangle_codimension,
        inside_corner_cells=tuple(cell for cell in cells if cell in corner),
        outside_corner_cells=tuple(cell for cell in cells if cell not in corner),
        old_v_hits=tuple(sorted(set(cells) & set(old_v_cells))),
        repair_port_collision=witness.column == 61_843,
        supporting_corners=supporting,
        overlap_words=overlap,
    )


def _ancestry(
    target: TermWitness, operations: Sequence[object],
    source_classes: frozenset[str], downstream_classes: frozenset[str],
    cut_provenance: Sequence[str],
) -> CutAncestry:
    target_class = full_witness_class_id(target)
    producers = []
    consumers = []
    source_ready = []
    gaps_by_id: dict[str, tuple[str, ...]] = {}
    downstream = []
    provenance = set(cut_provenance)
    for operation in operations:
        operation_id = _operation_id(operation)
        required, produced = _operation_sides(operation)
        required_classes = frozenset(_side_signature(required))
        produced_classes = frozenset(_side_signature(produced))
        if target_class in required_classes:
            consumers.append(operation_id)
        if target_class not in produced_classes:
            continue
        producers.append(operation_id)
        gap = tuple(sorted(required_classes - source_classes))
        gaps_by_id[operation_id] = gap
        if not gap:
            source_ready.append(operation_id)
        if required_classes & downstream_classes:
            downstream.append(operation_id)
        provenance.update(tuple(getattr(operation, "provenance_ids", ())))
    minimum = min((len(row) for row in gaps_by_id.values()), default=None)
    minimum_gaps = tuple(sorted(set(
        row for row in gaps_by_id.values()
        if minimum is not None and len(row) == minimum
    )))
    return CutAncestry.create(
        target_witness=target,
        producer_operation_ids=tuple(sorted(set(producers))),
        consumer_operation_ids=tuple(sorted(set(consumers))),
        source_ready_producer_ids=tuple(sorted(set(source_ready))),
        minimum_missing_count=minimum,
        minimum_gap_sets=minimum_gaps,
        downstream_dependent_producer_ids=tuple(sorted(set(downstream))),
        provenance_ancestry_ids=tuple(sorted(provenance)),
    )


def _source_orientation(
    label: str, required: tuple[TermWitness, ...],
    produced: tuple[TermWitness, ...],
    source_by_class: Mapping[str, SourceOwnerBinding],
) -> StarOrientation:
    # A source occurrence has capacity one.  If a normalized relative side
    # contains the same full-witness class twice, owning that class once does
    # not make the orientation source-ready: retain every surplus occurrence
    # as an explicit missing requirement.
    used_source_classes: set[str] = set()
    present_rows = []
    missing_rows = []
    for witness in required:
        witness_class = full_witness_class_id(witness)
        if (witness_class in source_by_class
                and witness_class not in used_source_classes):
            present_rows.append(source_by_class[witness_class])
            used_source_classes.add(witness_class)
        else:
            missing_rows.append(witness)
    present = tuple(sorted(present_rows, key=lambda row: (
        row.witness.term_key, full_witness_class_id(row.witness),
    )))
    missing = _canonical_witnesses(missing_rows)
    remaining_witnesses = [
        row.witness for witness_class, row in source_by_class.items()
        if witness_class not in used_source_classes
    ]
    # Replay the same local normalization used by real context application:
    # exact opposite tensors on one column cancel, while two surviving
    # non-opposites on that column are a collision.  A blanket column-overlap
    # test falsely rejects useful multi-output E cancellation.
    by_column: dict[int, list[TermWitness]] = defaultdict(list)
    for witness in tuple(remaining_witnesses) + produced:
        by_column[witness.column].append(witness)
    collisions = []
    canceled_columns: set[int] = set()
    for column, pending_rows in sorted(by_column.items()):
        pending = list(pending_rows)
        while True:
            pair = next((
                (left_index, right_index)
                for left_index, left in enumerate(pending)
                for right_index, right in enumerate(pending[left_index + 1:],
                                                     left_index + 1)
                if right.entries
                == tuple((cell, -coefficient)
                         for cell, coefficient in left.entries)
            ), None)
            if pair is None:
                break
            left_index, right_index = pair
            pending.pop(right_index)
            pending.pop(left_index)
            canceled_columns.add(column)
        if len(pending) > 1:
            collisions.append(column)
    from u3_anchor import fixed_anchor

    anchor_columns = set(fixed_anchor().indices)
    # Real context normalization forbids both consuming a sealed-anchor
    # occurrence and canceling one against an output.  Reuse the existing
    # non-applicability channel so a formal relation is never advertised as
    # source-ready across that protected boundary.
    collisions.extend(
        row.witness.column for row in present
        if row.witness.column in anchor_columns
    )
    collisions.extend(canceled_columns & anchor_columns)
    collisions = tuple(sorted(set(collisions)))
    if not required and not produced:
        disposition = "identity"
        owners = ()
    elif missing:
        disposition = "missing_exact_sources"
        owners = ()
    elif collisions:
        disposition = "produced_support_collision"
        owners = ()
    else:
        disposition = "source_ready"
        owners = tuple(sorted({owner for row in present for owner in row.owners}))
    return StarOrientation.create(
        label=label, required_terms=required, produced_terms=produced,
        source_present=present, missing_terms=missing,
        collision_columns=collisions, propagated_owner_union=owners,
        disposition=disposition,
    )


def _normalize_pair(
    left: Sequence[TermWitness], right: Sequence[TermWitness],
) -> tuple[tuple[TermWitness, ...], tuple[TermWitness, ...]]:
    """Cancel the common full-witness *multiset* on two exact sides.

    Multi-output A entrances can put the same pass-through witness on both
    composite sides more than once.  Set subtraction silently loses that
    multiplicity, so bucket and cancel occurrence-for-occurrence first.
    Residual multiplicity is retained literally; star records and source
    orientations account for the capacity of each named source occurrence.
    """

    def buckets(
        values: Sequence[TermWitness],
    ) -> dict[str, list[TermWitness]]:
        output: dict[str, list[TermWitness]] = defaultdict(list)
        for witness in values:
            output[full_witness_class_id(witness)].append(witness)
        for witnesses in output.values():
            witnesses.sort(key=lambda row: (
                row.term_key, full_witness_class_id(row), row.term_sha256,
            ))
        return output

    left_by_class = buckets(left)
    right_by_class = buckets(right)
    left_residual: list[TermWitness] = []
    right_residual: list[TermWitness] = []
    for witness_class in sorted(set(left_by_class) | set(right_by_class)):
        left_rows = left_by_class.get(witness_class, [])
        right_rows = right_by_class.get(witness_class, [])
        canceled = min(len(left_rows), len(right_rows))
        left_residual.extend(left_rows[canceled:])
        right_residual.extend(right_rows[canceled:])
    return (
        _canonical_witnesses(left_residual),
        _canonical_witnesses(right_residual),
    )


SignedClassCounter = tuple[tuple[str, int], ...]


def _signed_class_counter(
    positive: Sequence[TermWitness], negative: Sequence[TermWitness],
) -> SignedClassCounter:
    """Return a canonical full-witness-class counter, without side reduction."""

    values: Counter[str] = Counter(
        full_witness_class_id(row) for row in positive
    )
    values.subtract(full_witness_class_id(row) for row in negative)
    return tuple(sorted((key, value) for key, value in values.items() if value))


def _add_class_counters(
    *values: SignedClassCounter,
) -> SignedClassCounter:
    result: Counter[str] = Counter()
    for rows in values:
        result.update(dict(rows))
    return tuple(sorted((key, value) for key, value in result.items() if value))


def _negate_class_counter(value: SignedClassCounter) -> SignedClassCounter:
    return tuple((key, -coefficient) for key, coefficient in value)


def _counter_digest(value: SignedClassCounter) -> str:
    return stable_digest({
        "schema": "plan23_signed_full_witness_counter_v1",
        "signed_counter": [[key, coefficient]
                           for key, coefficient in value],
    })


def _counter_tensor_image(
    value: SignedClassCounter,
    representatives: Mapping[str, TermWitness],
) -> tuple[tuple[int, int], ...]:
    coefficients: Counter[int] = Counter()
    for witness_class, multiplicity in value:
        _require(witness_class in representatives,
                 "potential counter lost a literal class representative")
        for cell, coefficient in representatives[witness_class].entries:
            coefficients[cell] += multiplicity * coefficient
    return tuple(sorted((cell, coefficient)
                        for cell, coefficient in coefficients.items()
                        if coefficient))


def _potential_cocycle_summary(
    cuts: Sequence[AEntranceCut],
) -> dict[str, object]:
    """Build the seven potentials and all 35 formal triangle identities.

    For an entrance ``required_i = A + visible_cooutputs_i``, the potential
    ``d_i = required_i - visible_cooutputs_i`` has tensor image exactly A.
    Differences are oriented by sorted cut IDs and are kept as signed class
    counters, before the operational multiset cancellation used by the
    separate 21-edge nerve.
    """

    ordered = tuple(sorted(cuts, key=lambda row: row.cut_id))
    _require(len(ordered) == len({row.cut_id for row in ordered}) == 7,
             "potential cocycle needs the complete seven-cut set")
    common_a_class = full_witness_class_id(ordered[0].a_plus_witness)
    common_image = ordered[0].a_plus_witness.entries
    potential_rows = []
    potentials: dict[str, SignedClassCounter] = {}
    for cut in ordered:
        _require(
            full_witness_class_id(cut.a_plus_witness) == common_a_class
            and cut.a_plus_witness.entries == common_image,
            "seven potentials do not share one literal A tensor class",
        )
        representatives: dict[str, TermWitness] = {}
        for witness in (
            tuple(cut.required_terms) + tuple(cut.visible_cooutput_terms)
        ):
            witness_class = full_witness_class_id(witness)
            old = representatives.setdefault(witness_class, witness)
            _require(old.entries == witness.entries,
                     "one full-witness class has inconsistent tensor images")
        counter = _signed_class_counter(
            cut.required_terms, cut.visible_cooutput_terms,
        )
        image = _counter_tensor_image(counter, representatives)
        _require(image == common_image,
                 "cut potential does not replay to the common A tensor")
        payload = {
            "schema": "plan23_A_cut_potential_counter_v1",
            "cut_id": cut.cut_id,
            "signed_counter": [[key, coefficient]
                               for key, coefficient in counter],
            "tensor_image_sha256": stable_digest({
                "schema": "plan23_A_cut_potential_tensor_image_v1",
                "entries": [list(row) for row in image],
            }),
        }
        potential_rows.append({**payload, "counter_row_sha256": stable_digest(payload)})
        potentials[cut.cut_id] = counter

    edge_rows = []
    edge_by_pair: dict[tuple[str, str], dict[str, object]] = {}
    for left, right in combinations(tuple(potentials), 2):
        counter = _add_class_counters(
            potentials[left], _negate_class_counter(potentials[right]),
        )
        payload = {
            "schema": "plan23_A_potential_difference_v1",
            "cut_ids": [left, right],
            "signed_counter": [[key, coefficient]
                               for key, coefficient in counter],
        }
        row = {**payload, "counter_row_sha256": stable_digest(payload)}
        edge_rows.append(row)
        edge_by_pair[(left, right)] = row

    triangle_rows = []
    for left, middle, right in combinations(tuple(potentials), 3):
        ij = edge_by_pair[(left, middle)]
        jk = edge_by_pair[(middle, right)]
        ik = edge_by_pair[(left, right)]
        ij_counter = tuple((str(key), int(coefficient))
                           for key, coefficient in ij["signed_counter"])
        jk_counter = tuple((str(key), int(coefficient))
                           for key, coefficient in jk["signed_counter"])
        ik_counter = tuple((str(key), int(coefficient))
                           for key, coefficient in ik["signed_counter"])
        composed = _add_class_counters(ij_counter, jk_counter)
        _require(composed == ik_counter,
                 "potential difference failed a triangle cocycle identity")
        payload = {
            "schema": "plan23_A_potential_triangle_v1",
            "cut_ids": [left, middle, right],
            "edge_counter_row_sha256s": [
                ij["counter_row_sha256"], jk["counter_row_sha256"],
                ik["counter_row_sha256"],
            ],
            "composed_counter_sha256": _counter_digest(composed),
            "direct_counter_sha256": _counter_digest(ik_counter),
            "counter_identity": True,
        }
        triangle_rows.append({**payload, "triangle_id": stable_digest(payload)})

    _require(len(edge_rows) == 21 and len(triangle_rows) == 35,
             "seven-potential cocycle lost an edge or triangle")
    return {
        "potential_common_A_witness_class_id": common_a_class,
        "potential_counter_count": len(potential_rows),
        "potential_difference_count": len(edge_rows),
        "triangle_cocycle_count": len(triangle_rows),
        "potential_counter_rows": potential_rows,
        "potential_counter_rows_sha256": stable_digest(potential_rows),
        "potential_difference_rows_sha256": stable_digest(edge_rows),
        "triangle_cocycle_rows": triangle_rows,
        "triangle_cocycle_rows_sha256": stable_digest(triangle_rows),
    }


def _operation_side_index(
    operations: Sequence[object],
) -> Mapping[tuple[tuple[str, ...], tuple[str, ...]], tuple[str, ...]]:
    output: dict[tuple[tuple[str, ...], tuple[str, ...]], list[str]] = defaultdict(list)
    for operation in operations:
        required, produced = _operation_sides(operation)
        output[(_side_signature(required), _side_signature(produced))].append(
            _operation_id(operation)
        )
    return {key: tuple(sorted(set(values))) for key, values in output.items()}


def _star_relations(
    cuts: Sequence[AEntranceCut], operations: Sequence[object],
    source_bindings: Sequence[SourceOwnerBinding],
) -> tuple[AStarRelation, ...]:
    source_by_class = {
        full_witness_class_id(row.witness): row for row in source_bindings
    }
    side_index = _operation_side_index(operations)
    target_classes = {
        row.missing_witness_class_id for row in cuts
    }
    rows = []
    for left_cut, right_cut in combinations(cuts, 2):
        # Canonical cut order also fixes the reported relation orientation.
        left_cut, right_cut = sorted((left_cut, right_cut),
                                     key=lambda row: row.cut_id)
        # Write each entrance as R_i = A_i + E_i, where E_i is its full
        # visible cooutput side.  Cross-composition gives
        #
        #     R_i + A_j + E_j = R_j + A_i + E_i.
        #
        # The A endpoints share one full-witness class.  Multiset
        # normalization cancels them and every further common term, yielding
        # the exact relative law R_i + E_j = R_j + E_i.  Comparing only the
        # required sides would silently discard six entrances' cooutputs.
        left, right = _normalize_pair(
            left_cut.required_terms + right_cut.produced_terms,
            right_cut.required_terms + left_cut.produced_terms,
        )
        _require(
            # No registry label proves the relation: replay the normalized
            # composition coefficientwise in all 729 coordinates.
            term_sum(left) == term_sum(right),
            "pairwise A-star composition failed 729-cell replay",
        )
        forward_ids = side_index.get(
            (_side_signature(left), _side_signature(right)), (),
        )
        reverse_ids = side_index.get(
            (_side_signature(right), _side_signature(left)), (),
        )
        inherited = tuple(sorted(set(forward_ids + reverse_ids)))
        classification = (
            "identity" if not left and not right
            else "inherited_registry_equality" if inherited
            else "new_exact_relative_relation"
        )
        orientations = (
            _source_orientation("left_to_right", left, right, source_by_class),
            _source_orientation("right_to_left", right, left, source_by_class),
        )
        missing_classes = tuple(sorted(set((
            left_cut.missing_witness_class_id,
            right_cut.missing_witness_class_id,
        ))))
        circular = all(
            bool(row.missing_terms)
            and all(full_witness_class_id(term) in target_classes
                    for term in row.missing_terms)
            for row in orientations
        )
        inverse_ids = set(left_cut.inverse_operation_ids) | set(
            right_cut.inverse_operation_ids
        )
        rows.append(AStarRelation.create(
            cut_ids=tuple(sorted((left_cut.cut_id, right_cut.cut_id))),
            operation_ids=(left_cut.operation_id, right_cut.operation_id),
            left_terms=left, right_terms=right, orientations=orientations,
            algebraic_classification=classification,
            inherited_operation_ids=inherited,
            inverse_padding=bool(inverse_ids & set(inherited)),
            circular_dependency=circular,
            related_missing_witness_class_ids=missing_classes,
            provenance_ids=tuple(sorted(set(
                left_cut.provenance_ids + right_cut.provenance_ids
            ))),
        ))
    result = tuple(sorted(rows, key=lambda row: row.cut_ids))
    _require(len(result) == 21, "seven-arm nerve does not have 21 edges")
    return result


def _quotient_classes(
    cuts: Sequence[AEntranceCut],
    context_orbits: Sequence[Sequence[str]],
) -> tuple[CutQuotientClass, ...]:
    groups: dict[str, dict[str, list[str]]] = defaultdict(
        lambda: defaultdict(list)
    )
    for cut in cuts:
        groups["full_witness"][cut.missing_witness_class_id].append(cut.cut_id)
        groups["signed_tensor"][stable_digest({
            "schema": "plan23_signed_tensor_key_v1",
            "entries": [list(row) for row in cut.missing_witness.entries],
        })].append(cut.cut_id)
        groups["support_column"][str(cut.missing_witness.column)].append(cut.cut_id)
        groups["supporting_corner_family"][stable_digest({
            "schema": "plan23_supporting_corner_family_key_v1",
            "corners": [[list(pair) for pair in corner]
                        for corner in cut.supporting_corners],
        })].append(cut.cut_id)
        groups["oriented_side_equality"][stable_digest({
            "schema": "plan23_oriented_side_key_v1",
            "required": list(_side_signature(cut.required_terms)),
            "produced": list(_side_signature(cut.produced_terms)),
        })].append(cut.cut_id)
        groups["provenance_family"][stable_digest({
            "schema": "plan23_provenance_family_key_v1",
            "tier": cut.tier,
            "provenance_ids": list(cut.provenance_ids),
        })].append(cut.cut_id)
    for orbit in context_orbits:
        key = stable_digest({
            "schema": "plan23_decorated_context_orbit_key_v1",
            "members": list(sorted(orbit)),
        })
        groups["decorated_context_orbit"][key].extend(orbit)
    return tuple(sorted((
        CutQuotientClass.create(kind, key, members)
        for kind, classes in groups.items()
        for key, members in classes.items()
    ), key=lambda row: (row.quotient_kind, row.quotient_key)))


def _transport_witness(witness: TermWitness, element: object) -> TermWitness:
    from exact_linalg import Z
    from tensor_scheme import MatrixFormat, RankOneTerm
    from u3_plan14_atoms import ExactPresentationTerm
    from u3_plan17_orbits import transform_exact_term
    from u3_plan18_cover import witness_from_rank_one

    exact = ExactPresentationTerm.from_factors(
        1, witness.column, witness.factors,
    )
    image = transform_exact_term(exact, element)
    signed = (
        tuple(image.presentation_sign * value for value in image.factors[0]),
        image.factors[1], image.factors[2],
    )
    return witness_from_rank_one(
        image.column_index,
        RankOneTerm(MatrixFormat(3, 3, 3).tensor_space(Z), signed),
    )


def _transform_owner(
    owner: str, element: object, old_seeds: Sequence[int],
) -> str | None:
    fields = owner.split(":")
    if len(fields) == 2 and fields[0] in {"anchor", "fringe"}:
        return f"{fields[0]}:{element.column_image(int(fields[1]))}"
    if len(fields) == 3 and fields[0] == "seed":
        slot, column = int(fields[1]), int(fields[2])
        if not (0 <= slot < len(old_seeds) and old_seeds[slot] == column):
            return None
        new_seeds = tuple(sorted(element.column_image(row) for row in old_seeds))
        image = element.column_image(column)
        return f"seed:{new_seeds.index(image)}:{image}"
    return None


def _decorated_cut_orbits(
    cuts: Sequence[AEntranceCut], source_state: object, repair: object,
) -> tuple[tuple[str, ...], tuple[tuple[str, ...], ...]]:
    """Filter ``H_root`` by the complete named source and repair context."""

    from u3_plan17_orbits import derive_root_stabilizer, symmetry_id

    view = _source_view(source_state)
    source_rows = tuple(getattr(view, "terms"))
    source_signature = frozenset(
        (full_witness_class_id(row.witness), tuple(row.owners))
        for row in source_rows
    )
    old_seeds = _source_root_seeds(source_state)
    boundary = tuple(getattr(view, "boundary_entries", ()))
    goals = tuple(getattr(view, "goal_pairs", ()))
    repair_required, repair_produced = _operation_sides(repair)
    stabilizer = []
    cut_actions: dict[str, dict[str, str]] = {}
    for element in derive_root_stabilizer():
        element_id = symmetry_id(element)
        transformed_source = []
        owner_failure = False
        for row in source_rows:
            owners = tuple(sorted(
                value for owner in row.owners
                if (value := _transform_owner(owner, element, old_seeds))
                is not None
            ))
            if len(owners) != len(row.owners):
                owner_failure = True
                break
            transformed_source.append((
                full_witness_class_id(_transport_witness(row.witness, element)),
                owners,
            ))
        action = element.cell_permutation()
        transformed_boundary = tuple(sorted(
            (action[cell], coefficient) for cell, coefficient in boundary
        ))
        transformed_goals = tuple(sorted(
            tuple(sorted(action[cell] for cell in pair)) for pair in goals
        ))
        transformed_repair = (
            _side_signature(tuple(_transport_witness(row, element)
                                  for row in repair_required)),
            _side_signature(tuple(_transport_witness(row, element)
                                  for row in repair_produced)),
        )
        if (owner_failure
                or frozenset(transformed_source) != source_signature
                or transformed_boundary != boundary
                or transformed_goals != goals
                or transformed_repair
                != (_side_signature(repair_required),
                    _side_signature(repair_produced))):
            continue
        images = {}
        for cut in cuts:
            transformed_sides = (
                _side_signature(tuple(_transport_witness(row, element)
                                      for row in cut.required_terms)),
                _side_signature(tuple(_transport_witness(row, element)
                                      for row in cut.produced_terms)),
            )
            literal_sides = (
                _side_signature(cut.required_terms),
                _side_signature(cut.produced_terms),
            )
            # No action on registry provenance, inverse rows, or ancestry is
            # presently defined.  Consequently an endpoint image may certify
            # only a self-action on the same decorated arm.  Mapping to another
            # row merely because its sides happen to match would quotient
            # provenance without transporting it.
            if transformed_sides != literal_sides:
                break
            images[cut.cut_id] = cut.cut_id
        else:
            stabilizer.append(element_id)
            cut_actions[element_id] = images
    _require(stabilizer, "decorated source/repair stabilizer lost identity")
    unseen = {row.cut_id for row in cuts}
    orbits = []
    while unseen:
        leader = min(unseen)
        orbit = tuple(sorted({cut_actions[element_id][leader]
                              for element_id in stabilizer}))
        _require(set(orbit) <= unseen,
                 "decorated cut action left the seven-arm universe")
        unseen -= set(orbit)
        orbits.append(orbit)
    return tuple(sorted(stabilizer)), tuple(sorted(orbits))


def _a_class_output(row: object, a_class: str) -> TermWitness:
    """Return the unique literal A-class output of one registry arm."""

    matches = tuple(
        witness for witness in tuple(getattr(row, "produced_terms"))
        if full_witness_class_id(witness) == a_class
    )
    _require(
        len(matches) == 1,
        "A producer does not expose exactly one distinguished A endpoint",
    )
    return matches[0]


def _raw_a_entrances(
    interface_atlas: object,
) -> tuple[TermWitness, tuple[object, ...]]:
    """Select literal one-hole A arrows across the interface gauge seam."""

    interface_A = interface_atlas.witness_for("A_plus")
    interface_A_class = full_witness_class_id(interface_A)
    # The interface's signed-K4 A representative and the registry's named A
    # endpoint can differ by a harmless two-factor gauge.  Cuts are literal
    # operations, so retain the actual common registry-produced witness while
    # checking it lies in the pinned interface A class.  The following suffix
    # records the state-local gauge resolution explicitly.
    # The 726-class AND fixed point is deliberately only a negative control:
    # it forgets whether a witness has a lawful owner-carrying construction
    # from this named state.  An entrance hole is therefore defined by exact
    # literal source availability, not by absence from that abstract closure.
    raw = tuple(sorted((
        row for row in interface_atlas.a_plus_producers
        if len(row.missing_from_source) == 1
        and sum(
            full_witness_class_id(witness) == interface_A_class
            for witness in tuple(row.produced_terms)
        ) == 1
    ), key=lambda row: row.operation_id))
    if len(raw) != 7:
        distribution: dict[tuple[int, int, int, int, bool], int] = defaultdict(int)
        for row in interface_atlas.a_plus_producers:
            produced = tuple(row.produced_terms)
            a_matches = sum(
                full_witness_class_id(witness) == interface_A_class
                for witness in produced
            )
            distribution[(
                len(row.missing_from_source),
                len(row.missing_outside_exact_fixed),
                a_matches,
                len(produced),
                produced == (interface_A,),
            )] += 1
        raise Plan23CutError(
            "raw A-producer/source filter no longer yields seven cuts: "
            f"count={len(raw)}, distribution={dict(sorted(distribution.items()))}"
        )
    endpoints = tuple(_a_class_output(row, interface_A_class) for row in raw)
    _require(all(full_witness_class_id(row) == interface_A_class
                 for row in endpoints),
             "registry A endpoint left the pinned interface full-witness class")
    # Keep a canonical *actual registry output* as the atlas representative.
    # Individual cuts bind their own literal representative, so a harmless
    # factor-gauge difference is never rewritten out of the operation.
    A = _canonical_witnesses(endpoints)[0]
    return A, raw


def _compile(
    interface_atlas: object, source_state: object,
    operations: Sequence[object], repair: object,
) -> Plan23CutAtlas:
    source_bindings = _source_bindings(source_state)
    source_classes = frozenset(
        full_witness_class_id(row.witness) for row in source_bindings
    )
    A, raw = _raw_a_entrances(interface_atlas)
    role_classes = frozenset(
        full_witness_class_id(row.witness)
        for row in interface_atlas.role_witnesses
    )
    r1_ids = tuple(sorted(row.operation_id
                          for row in interface_atlas.r1_consumers))
    chart_ids = tuple(sorted(row.item_id
                             for row in interface_atlas.one_hole_x_items))
    old_v = _source_v_cells(source_state)
    cuts = []
    for row in raw:
        missing = row.missing_from_source[0]
        row_A = _a_class_output(row, full_witness_class_id(A))
        continuation_pairs = tuple(sorted(product(r1_ids, chart_ids)))
        cuts.append(AEntranceCut.create(
            operation_id=row.operation_id, tier=row.tier,
            a_plus_witness=row_A, required_terms=row.required_terms,
            produced_terms=row.produced_terms, source_present=row.source_present,
            missing_witness=missing, geometry=_geometry(missing, old_v),
            ancestry=_ancestry(
                missing, operations, source_classes, role_classes,
                row.provenance_ids,
            ),
            provenance_ids=row.provenance_ids,
            inverse_operation_ids=row.inverse_operation_ids,
            exact_fixed_reachable=row.exact_fixed_reachable,
            termkey_fixed_but_full_witness_missing=bool(
                row.termkey_fixed_but_full_witness_missing
            ),
            continuation_pairs=continuation_pairs,
            registry_object=row.registry_object,
        ))
    cuts_tuple = tuple(sorted(cuts, key=lambda row: row.operation_id))
    relations = _star_relations(cuts_tuple, operations, source_bindings)
    stabilizer_ids, context_orbits = _decorated_cut_orbits(
        cuts_tuple, source_state, repair,
    )
    quotients = _quotient_classes(cuts_tuple, context_orbits)
    return Plan23CutAtlas.create(
        source_future_id=_source_future_id(source_state),
        interface_atlas_id=interface_atlas.interface_atlas_id,
        zero_operation_count=interface_atlas.zero_operation_count,
        exact_fixed_count=interface_atlas.exact_full_witness_fixed_count,
        a_plus_witness=A,
        source_terms=tuple(row.witness for row in source_bindings),
        source_owner_bindings=source_bindings,
        r1_consumer_operation_ids=r1_ids,
        one_hole_x_item_ids=chart_ids,
        cuts=cuts_tuple, relations=relations, quotients=quotients,
        decorated_stabilizer_element_ids=stabilizer_ids,
        decorated_context_orbits=context_orbits,
        interface_atlas=interface_atlas, source_state=source_state,
    )


@lru_cache(maxsize=1)
def _compile_default() -> Plan23CutAtlas:
    from u3_plan21_grammar import compile_named_bindings, compile_zero_closures
    from u3_plan22_interfaces import compile_interface_atlas

    bindings = compile_named_bindings()
    zero = compile_zero_closures()
    interface = compile_interface_atlas(
        zero_closures=zero, bindings=bindings,
    )
    return _compile(
        interface, bindings.source_state,
        tuple(zero.z2.operations), bindings.repair_direction,
    )


def compile_cut_atlas(
    interface_atlas: object | None = None,
    source_state: object | None = None,
    operations: Sequence[object] | None = None,
    repair: object | None = None,
) -> Plan23CutAtlas:
    """Return the independently derived seven-arm cut atlas.

    Supplying any dependency is primarily useful for focused and hostile
    tests.  Missing dependencies are rebuilt from the public Plan-21/22
    compilers, never from Plan-22's reported co-minimal cut rows.
    """

    if all(value is None for value in (
        interface_atlas, source_state, operations, repair,
    )):
        return _compile_default()
    from u3_plan21_grammar import compile_named_bindings, compile_zero_closures
    from u3_plan22_interfaces import compile_interface_atlas

    bindings = compile_named_bindings()
    zero = compile_zero_closures() if operations is None else None
    supplied_interface = (
        compile_interface_atlas(
            zero_closures=(compile_zero_closures() if zero is None else zero),
            bindings=bindings,
        ) if interface_atlas is None else interface_atlas
    )
    return _compile(
        supplied_interface,
        bindings.source_state if source_state is None else source_state,
        tuple((zero.z2.operations if zero is not None
               else operations)),
        bindings.repair_direction if repair is None else repair,
    )


def cut_atlas_report(*, include_rows: bool = False) -> dict[str, object]:
    return compile_cut_atlas().to_data(include_rows=include_rows)


__all__ = [
    "Plan23CutError", "compile_cut_atlas", "continuation_identity",
    "cut_atlas_report",
]
