#!/usr/bin/env python3
"""Exact rooted symmetry and naturality atlas for Plan 17.

There are four deliberately different actions in this module.

* ``H_root`` is *derived* by filtering the implemented order-1,296 target
  action against the complete signed, factor-bearing block-26 fixture.
* endpoint transport acts on literal terms, boundaries, goals and resources;
  it says that an equal tensor presentation exists.
* local semantic transport acts on every factor-bearing operation and replays
  the resulting path from the literal root; it proves exact composability but
  does not assert a production ID exists in the full ``G15+`` registry.
* rooted transport additionally needs membership in an explicit registry and
  a lawful action on producer provenance.  The bounded default fixture proves
  this only for the five identity paths; it never rebuilds broad Plan-15/16
  producers as a hidden side effect.

The distinction is load-bearing: Plan 16 already contains 24 pairs of
operations with equal oriented endpoints but different operation semantics.
No lookup below is keyed by endpoints alone.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from typing import Iterable, Mapping, Sequence

from plan14_records import SparseEntries, add_sparse
from u3_branch import stable_digest
from u3_plan14_atoms import ExactPresentationTerm
from u3_symmetry import U3Symmetry, symmetry_group


class Plan17OrbitError(ValueError):
    """A rooted action, orbit, or naturality contract is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan17OrbitError(message)


TermKey = tuple[int, SparseEntries]


def symmetry_id(element: U3Symmetry) -> str:
    """Stable identifier binding one concrete semidirect-product element."""

    _require(type(element) is U3Symmetry, "symmetry ID needs a U3 symmetry")
    return stable_digest({
        "schema": "plan17_root_symmetry_element_v1",
        "value_permutations": [list(row)
                               for row in element.value_permutations],
        "color_permutation": list(element.color_permutation),
    })


def transform_sparse(
    entries: SparseEntries, element: U3Symmetry,
) -> SparseEntries:
    permutation = element.cell_permutation()
    return tuple(sorted((permutation[cell], coefficient)
                        for cell, coefficient in entries))


def transform_term_key(term: TermKey, element: U3Symmetry) -> TermKey:
    column, entries = term
    return element.column_image(column), transform_sparse(entries, element)


@lru_cache(maxsize=None)
def transform_exact_term(
    term: ExactPresentationTerm, element: U3Symmetry,
) -> ExactPresentationTerm:
    """Act on all three literal factors and cross-check the 729-cell image."""

    _require(type(term) is ExactPresentationTerm,
             "factor action needs an exact presentation term")
    factors = [[0] * 9 for _ in range(3)]
    for source_factor, vector in enumerate(term.factors):
        for source_entry, coefficient in enumerate(vector):
            if coefficient == 0:
                continue
            target_factor, (row, column) = element.map_factor_entry(
                source_factor, divmod(source_entry, 3),
            )
            target_entry = 3 * row + column
            _require(factors[target_factor][target_entry] == 0,
                     "symmetry merged two nonzero factor entries")
            factors[target_factor][target_entry] = coefficient
    image = ExactPresentationTerm.from_factors(
        term.presentation_sign,
        element.column_image(term.column_index),
        tuple(tuple(row) for row in factors),
    )
    _require(image.signed_entries
             == transform_sparse(term.signed_entries, element),
             "factor and tensor-cell symmetry actions disagree")
    return image


def transform_exact_terms(
    terms: Iterable[ExactPresentationTerm], element: U3Symmetry,
) -> tuple[ExactPresentationTerm, ...]:
    return tuple(sorted(
        (transform_exact_term(term, element) for term in terms),
        key=lambda row: row.canonical_key,
    ))


def _exact_term_signature(term: ExactPresentationTerm) -> tuple[object, ...]:
    return (
        term.presentation_sign,
        term.column_index,
        term.factors,
        term.signed_entries,
    )


def _exact_terms_signature(
    terms: Iterable[ExactPresentationTerm],
) -> tuple[tuple[object, ...], ...]:
    return tuple(sorted(_exact_term_signature(term) for term in terms))


@lru_cache(maxsize=1)
def signed_root_terms() -> tuple[ExactPresentationTerm, ...]:
    """Return the complete factor-bearing literal coordinate block root."""

    from u3_plan14_blocks import coordinate_block26_control

    control = coordinate_block26_control()
    terms = tuple(sorted((
        ExactPresentationTerm.from_factors(1, column, term.factors)
        for column, term in zip(control.indices, control.decomposition.terms)
    ), key=lambda row: row.canonical_key))
    _require(len(terms) == len({row.column_index for row in terms}) == 26,
             "signed coordinate root is not 26 distinct terms")
    return terms


@lru_cache(maxsize=1)
def derive_root_stabilizer() -> tuple[U3Symmetry, ...]:
    """Derive the complete signed ``R26`` stabilizer inside the target group."""

    root_signature = _exact_terms_signature(signed_root_terms())
    stabilizer = tuple(
        element for element in symmetry_group()
        if _exact_terms_signature(
            transform_exact_terms(signed_root_terms(), element)
        ) == root_signature
    )
    _require(stabilizer and U3Symmetry.identity() in stabilizer,
             "derived root stabilizer omits the identity")
    return tuple(sorted(stabilizer, key=symmetry_id))


def _verify_subgroup(group: Sequence[U3Symmetry]) -> None:
    rows = tuple(group)
    group_set = set(rows)
    identity = U3Symmetry.identity()
    _require(len(rows) == len(group_set) and identity in group_set,
             "root stabilizer is duplicated or omits identity")
    _require(all(element.inverse() in group_set
                 and element.then(element.inverse()) == identity
                 and element.inverse().then(element) == identity
                 for element in rows),
             "root stabilizer inverse law failed")
    _require(all(left.then(right) in group_set
                 for left in rows for right in rows),
             "root stabilizer is not closed under composition")
    _require(all(left.then(middle).then(right)
                 == left.then(middle.then(right))
                 for left in rows for middle in rows for right in rows),
             "root stabilizer associativity failed")
    # Verify the concrete action homomorphism in the convention used by
    # ``U3Symmetry.then``.  Cells suffice here; factor transport is checked on
    # all 26 root terms below.
    for left, right in product(rows, repeat=2):
        composed = left.then(right).cell_permutation()
        left_action = left.cell_permutation()
        right_action = right.cell_permutation()
        _require(composed == tuple(
            right_action[left_action[index]] for index in range(729)
        ), "root action does not compose on tensor cells")


def _burnside_orbit_count(
    objects: Sequence[object], group: Sequence[U3Symmetry], action,
) -> tuple[int, tuple[tuple[str, int], ...]]:
    """Return Burnside count and per-element fixed-point counts."""

    universe = set(objects)
    fixed = []
    for element in group:
        count = sum(action(value, element) == value for value in objects)
        fixed.append((symmetry_id(element), count))
        _require(all(action(value, element) in universe for value in objects),
                 "Burnside action left the declared invariant universe")
    total = sum(count for _, count in fixed)
    _require(total % len(group) == 0,
             "Burnside fixed-point sum is not divisible by group order")
    return total // len(group), tuple(sorted(fixed))


@lru_cache(maxsize=1)
def root_stabilizer_report() -> dict[str, object]:
    """Exact group/action/Burnside accounting on the signed block root."""

    group = derive_root_stabilizer()
    _verify_subgroup(group)
    root = signed_root_terms()
    signature = _exact_terms_signature(root)
    _require(all(_exact_terms_signature(transform_exact_terms(root, element))
                 == signature for element in group),
             "derived stabilizer does not fix every literal root factor")
    root_columns = tuple(row.column_index for row in root)
    column_action = lambda column, element: element.column_image(column)
    direct_orbits = []
    unseen = set(root_columns)
    while unseen:
        source = min(unseen)
        orbit = tuple(sorted({column_action(source, element)
                              for element in group}))
        _require(set(orbit) <= set(root_columns),
                 "root column orbit left the signed root")
        unseen -= set(orbit)
        direct_orbits.append(orbit)
    burnside_count, fixed = _burnside_orbit_count(
        root_columns, group, column_action,
    )
    _require(burnside_count == len(direct_orbits),
             "direct and Burnside root-column orbit counts disagree")
    payload = {
        "kind": "plan17_signed_root_stabilizer",
        "ambient_target_group_order": len(symmetry_group()),
        "root_term_count": len(root),
        "root_term_set_sha256": stable_digest(
            [_exact_term_signature(term) for term in root]
        ),
        "root_stabilizer_order": len(group),
        "element_ids": [symmetry_id(element) for element in group],
        "identity_verified": True,
        "inverses_verified": True,
        "closure_verified": True,
        "associativity_verified": True,
        "cell_action_composition_verified": True,
        "literal_factor_action_verified": True,
        "root_column_orbit_count_direct": len(direct_orbits),
        "root_column_orbit_count_burnside": burnside_count,
        "root_column_orbit_size_histogram": dict(sorted(Counter(
            len(orbit) for orbit in direct_orbits
        ).items())),
        "burnside_fixed_root_columns": [
            {"element_id": element_id, "fixed_count": count}
            for element_id, count in fixed
        ],
        "derived_not_assumed": True,
    }
    payload["root_stabilizer_sha256"] = stable_digest(payload)
    return payload


def _goal_image(
    goal_pair: tuple[int, int] | None, element: U3Symmetry,
) -> tuple[int, int] | None:
    if goal_pair is None:
        return None
    action = element.cell_permutation()
    return tuple(sorted((action[goal_pair[0]], action[goal_pair[1]])))


def _operation_exact_sides(
    production: object,
) -> tuple[tuple[ExactPresentationTerm, ...],
           tuple[ExactPresentationTerm, ...]]:
    """Recover factor-bearing *live* operands on both oriented sides."""

    required_rows = tuple(getattr(production, "required_terms", ()))
    produced_rows = tuple(getattr(production, "produced_terms", ()))
    if (required_rows and produced_rows
            and hasattr(required_rows[0], "factors")
            and hasattr(produced_rows[0], "factors")):
        return (
            tuple(sorted((_witness_exact_term(row) for row in required_rows),
                         key=lambda row: row.canonical_key)),
            tuple(sorted((_witness_exact_term(row) for row in produced_rows),
                         key=lambda row: row.canonical_key)),
        )
    gp = getattr(production, "grammar_production", production)
    _require(hasattr(gp, "terms"),
             "operation exposes no factor-bearing semantic witness")
    # A GrammarProduction's presentation sign names the arrow side.  The
    # live operand on either side is the corresponding unsigned rank-one
    # tensor, so canonicalize it with positive presentation sign here.
    required = tuple(sorted((
        term.with_presentation_sign(1) for term in gp.terms
        if term.presentation_sign == -1
    ), key=lambda row: row.canonical_key))
    produced = tuple(sorted((
        term.with_presentation_sign(1) for term in gp.terms
        if term.presentation_sign == 1
    ), key=lambda row: row.canonical_key))
    _require(required and produced,
             "operation has an empty factor-bearing semantic side")
    return required, produced


def _operation_metadata(production: object) -> tuple[object, ...]:
    gp = getattr(production, "grammar_production", production)
    return (
        getattr(production, "kind", gp.kind),
        getattr(production, "priority_class", None),
        gp.kind,
        gp.molecule_leaf_count,
        getattr(production, "has_junction", None),
    )


def _operation_semantic_signature(production: object) -> tuple[object, ...]:
    """Exact operation semantics, deliberately excluding opaque provenance.

    ``provenance_ids`` name producer objects from several inherited schemas.
    No action on those IDs is currently defined.  They are therefore checked
    in a separate provenance layer below and are never silently treated as
    invariant labels.
    """

    gp = getattr(production, "grammar_production", production)
    raw_required = tuple(getattr(production, "required_terms", ()))
    if not (raw_required and hasattr(raw_required[0], "factors")):
        return (
            _operation_metadata(production),
            _exact_terms_signature(gp.terms),
            gp.boundary_entries,
            gp.goal_pair,
        )
    required, produced = _operation_exact_sides(production)
    return (
        _operation_metadata(production),
        _exact_terms_signature(required),
        _exact_terms_signature(produced),
        gp.boundary_entries,
        gp.goal_pair,
    )


def _transformed_operation_semantic_signature(
    production: object, element: U3Symmetry,
) -> tuple[object, ...]:
    gp = getattr(production, "grammar_production", production)
    raw_required = tuple(getattr(production, "required_terms", ()))
    if not (raw_required and hasattr(raw_required[0], "factors")):
        return (
            _operation_metadata(production),
            _exact_terms_signature(transform_exact_terms(gp.terms, element)),
            transform_sparse(gp.boundary_entries, element),
            _goal_image(gp.goal_pair, element),
        )
    required, produced = _operation_exact_sides(production)
    return (
        _operation_metadata(production),
        _exact_terms_signature(transform_exact_terms(required, element)),
        _exact_terms_signature(transform_exact_terms(produced, element)),
        transform_sparse(gp.boundary_entries, element),
        _goal_image(gp.goal_pair, element),
    )


def _operation_provenance(production: object) -> tuple[str, ...]:
    gp = getattr(production, "grammar_production", production)
    values = getattr(production, "provenance_ids", gp.provenance_ids)
    rows = tuple(values)
    _require(rows and rows == tuple(sorted(set(rows))),
             "operation provenance is absent or noncanonical")
    return rows


@dataclass(frozen=True, slots=True)
class OperationImage:
    source_production_id: str
    symmetry_element_id: str
    target_production_ids: tuple[str, ...]
    endpoint_only: bool
    source_provenance_ids: tuple[str, ...]
    target_provenance_rows: tuple[tuple[str, tuple[str, ...]], ...]
    provenance_target_production_ids: tuple[str, ...]
    provenance_transport_status: str

    @property
    def registry_replayable(self) -> bool:
        """Whether exact operation semantics have a target in the registry."""

        return bool(self.target_production_ids)

    @property
    def provenance_transport_verified(self) -> bool:
        """Whether a lawful action on producer provenance is also known."""

        return bool(self.provenance_target_production_ids)

    def to_data(self) -> dict[str, object]:
        return {
            "source_production_id": self.source_production_id,
            "symmetry_element_id": self.symmetry_element_id,
            "target_production_ids": list(self.target_production_ids),
            "operation_semantic_replayable": self.registry_replayable,
            "endpoint_only": self.endpoint_only,
            "source_provenance_ids": list(self.source_provenance_ids),
            "target_provenance_rows": [{
                "production_id": production_id,
                "provenance_ids": list(provenance_ids),
            } for production_id, provenance_ids in self.target_provenance_rows],
            "provenance_target_production_ids": list(
                self.provenance_target_production_ids
            ),
            "provenance_transport_verified": (
                self.provenance_transport_verified
            ),
            "provenance_transport_status": self.provenance_transport_status,
        }


def registry_operation_action(
    registry: object | None = None,
    group: Sequence[U3Symmetry] | None = None,
    production_ids: Iterable[str] | None = None,
) -> tuple[OperationImage, ...]:
    """Measure compact/explicit registry membership of exact operation images.

    The default is Plan 17's bounded 16-operation fixture.  Callers may pass
    an explicit larger registry, but this helper never compiles one as a side
    effect.
    """

    if registry is None:
        from u3_plan17_replay import compile_replay_atlas
        registry = compile_replay_atlas().fixture
    active_group = (derive_root_stabilizer() if group is None
                    else tuple(group))
    productions = tuple(getattr(
        registry, "productions", getattr(registry, "operations", ()),
    ))
    _require(productions,
             "operation action received an empty explicit registry")
    selected_ids = (None if production_ids is None
                    else frozenset(production_ids))
    sources = (productions if selected_ids is None else tuple(
        production for production in productions
        if production.production_id in selected_ids
    ))
    if selected_ids is not None:
        _require({row.production_id for row in sources} == selected_ids,
                 "operation action requested an absent production ID")
    by_signature: dict[tuple[object, ...], list[object]] = defaultdict(list)
    by_sides: set[tuple[tuple[TermKey, ...], tuple[TermKey, ...]]] = set()
    # Targets are searched in the complete explicitly supplied registry. Source
    # restriction is only a performance/indexing choice for the contexts the
    # caller asks us to transport.
    for production in productions:
        by_signature[_operation_semantic_signature(production)].append(
            production
        )
        by_sides.add((
            tuple(row.term_key if hasattr(row, "term_key") else row
                  for row in production.required_terms),
            tuple(row.term_key if hasattr(row, "term_key") else row
                  for row in production.produced_terms),
        ))
    output = []
    for production in sources:
        for element in active_group:
            signature = _transformed_operation_semantic_signature(
                production, element,
            )
            target_rows = tuple(sorted(
                by_signature.get(signature, ()),
                key=lambda row: row.production_id,
            ))
            targets = tuple(row.production_id for row in target_rows)
            required = tuple(sorted(transform_term_key(
                term.term_key if hasattr(term, "term_key") else term,
                element,
            ) for term in production.required_terms))
            produced = tuple(sorted(transform_term_key(
                term.term_key if hasattr(term, "term_key") else term,
                element,
            ) for term in production.produced_terms))
            endpoint_only = not targets and (required, produced) in by_sides
            source_provenance = _operation_provenance(production)
            target_provenance_rows = tuple(
                (row.production_id, _operation_provenance(row))
                for row in target_rows
            )
            # The inherited provenance IDs are opaque IDs from molecule,
            # targeted-signing, and ambiguity schemas.  Only the identity
            # action is currently reconstructible without inventing a label
            # action.  Nonidentity semantic images remain useful registry
            # paths, but are not promoted to acted rooted derivations.
            if element == U3Symmetry.identity():
                provenance_targets = tuple(
                    row.production_id for row in target_rows
                    if (row.production_id == production.production_id
                        and _operation_provenance(row) == source_provenance)
                )
                _require(provenance_targets == (production.production_id,),
                         "identity operation lost exact provenance")
                provenance_status = "identity_exact"
            else:
                provenance_targets = ()
                provenance_status = (
                    "undefined_nonidentity_provenance_action"
                    if targets else "operation_semantic_image_absent"
                )
            output.append(OperationImage(
                production.production_id, symmetry_id(element), targets,
                endpoint_only, source_provenance, target_provenance_rows,
                provenance_targets, provenance_status,
            ))
    return tuple(sorted(output, key=lambda row: (
        row.source_production_id, row.symmetry_element_id,
    )))


def _record_terms(record: object) -> tuple[TermKey, ...]:
    """Read an exact endpoint from a Plan-17 replay record without guessing IDs."""

    for name in ("result_terms", "exact_terms", "terms", "live_terms"):
        value = getattr(record, name, None)
        if value is not None:
            rows = tuple(value)
            if rows and isinstance(rows[0], ExactPresentationTerm):
                return tuple(sorted((row.column_index, row.signed_entries)
                                    for row in rows))
            if rows and isinstance(
                getattr(rows[0], "term", None), ExactPresentationTerm
            ):
                return tuple(sorted((row.term.column_index,
                                     row.term.signed_entries)
                                    for row in rows))
            if rows and hasattr(rows[0], "column") and hasattr(
                rows[0], "entries"
            ):
                return tuple(sorted((row.column, row.entries) for row in rows))
            if rows and isinstance(rows[0], tuple) and len(rows[0]) == 2:
                return tuple(sorted(rows))
    state = getattr(record, "result_state", None)
    if state is not None:
        return tuple(sorted(state.terms))
    raise Plan17OrbitError("rooted replay record exposes no literal result terms")


def _record_boundary(record: object) -> SparseEntries:
    for name in ("relative_boundary", "boundary_entries", "boundary"):
        value = getattr(record, name, None)
        if value is not None:
            return tuple(value)
    state = getattr(record, "result_state", None)
    if state is not None:
        return tuple(state.boundary_entries)
    raise Plan17OrbitError("rooted replay record exposes no relative boundary")


def _record_goal_pairs(record: object) -> tuple[tuple[int, int], ...]:
    for name in ("goal_pairs", "exact_goal_pairs"):
        value = getattr(record, name, None)
        if value is not None:
            return tuple(sorted(tuple(pair) for pair in value))
    goal = getattr(record, "goal_pair", None)
    if goal is not None:
        return (tuple(goal),)
    state = getattr(record, "result_state", None)
    return (() if state is None else tuple(sorted(state.goal_pairs)))


def _record_resources(record: object) -> tuple[int, ...]:
    for name in ("resource_columns", "result_resource_columns",
                 "historical_resource_columns"):
        value = getattr(record, name, None)
        if value is not None:
            return tuple(sorted(value))
    state = getattr(record, "result_state", None)
    return (() if state is None else tuple(sorted(state.resource_columns)))


def _record_context(record: object) -> tuple[str, ...]:
    for name in ("result_derivation_ids", "result_derivation",
                 "derivation_context", "operation_ids", "production_ids"):
        value = getattr(record, name, None)
        if value is not None:
            rows = tuple(value)
            if rows and isinstance(rows[0], tuple):
                _require(len(rows) == 1,
                         "rooted replay has ambiguous primary context")
                return tuple(rows[0])
            return rows
    contexts = getattr(record, "derivation_contexts", None)
    if contexts is not None:
        rows = tuple(contexts)
        _require(rows, "rooted replay has no derivation context")
        return min(rows, key=lambda row: (len(row), row))
    state = getattr(record, "result_state", None)
    if state is not None:
        return min(state.derivation_contexts, key=lambda row: (len(row), row))
    raise Plan17OrbitError("rooted replay exposes no operation context")


def _record_id(record: object) -> str:
    for name in ("replay_id", "entry_id", "result_state_id", "state_id"):
        value = getattr(record, name, None)
        if isinstance(value, str):
            return value
    return stable_digest({"schema": "plan17_rooted_record_fallback_v1",
                          "record": record.to_data()})


def _witness_exact_term(value: object) -> ExactPresentationTerm:
    if isinstance(value, ExactPresentationTerm):
        return value
    for name in ("term", "exact_term", "presentation_term"):
        term = getattr(value, name, None)
        if isinstance(term, ExactPresentationTerm):
            return term
    if (isinstance(getattr(value, "column", None), int)
            and getattr(value, "factors", None) is not None
            and getattr(value, "entries", None) is not None):
        rebuilt = _literal_exact_term(
            value.column, tuple(value.factors), tuple(value.entries),
        )
        _require(rebuilt.signed_entries == value.entries,
                 "term witness factors disagree with its signed entries")
        return rebuilt
    raise Plan17OrbitError("term witness exposes no exact factor-bearing term")


@lru_cache(maxsize=None)
def _literal_exact_term(
    column: int, factors: tuple[tuple[int, ...], ...],
    entries: SparseEntries,
) -> ExactPresentationTerm:
    rebuilt = ExactPresentationTerm.from_factors(1, column, factors)
    _require(rebuilt.signed_entries == entries,
             "literal factors disagree with signed entries")
    return rebuilt


def _transform_goal_pairs(
    pairs: Sequence[tuple[int, int]], element: U3Symmetry,
) -> tuple[tuple[int, int], ...]:
    action = element.cell_permutation()
    return tuple(sorted(tuple(sorted((action[left], action[right])))
                        for left, right in pairs))


def _endpoint_key(record: object, element: U3Symmetry) -> tuple[object, ...]:
    return (
        tuple(sorted(transform_term_key(term, element)
                     for term in _record_terms(record))),
        transform_sparse(_record_boundary(record), element),
        _transform_goal_pairs(_record_goal_pairs(record), element),
    )


def _application_key(
    record: object, element: U3Symmetry,
    acted_context: Sequence[tuple[str, ...]],
) -> tuple[object, ...]:
    return (
        _endpoint_key(record, element),
        tuple(sorted(element.column_image(column)
                     for column in _record_resources(record))),
        tuple(acted_context),
    )


def _local_semantic_operation_id(
    production: object, element: U3Symmetry,
) -> str:
    """Name an acted semantic operation without claiming registry membership."""

    return stable_digest({
        "schema": "plan17_local_acted_operation_semantics_v1",
        "semantic_signature": _transformed_operation_semantic_signature(
            production, element,
        ),
    })


def _replay_transformed_compact_context(
    record: object, element: U3Symmetry, context: Sequence[str],
    operations: Mapping[str, object], root_witnesses: Sequence[object],
) -> tuple[bool, str, tuple[str, ...]]:
    """Replay an exact acted path locally, with no broad registry producer.

    This proves that the transformed factor-bearing operations compose as
    tensor semantics.  It does *not* prove that the transformed operations
    have IDs in ``G15+`` or transport their opaque producer provenance.
    """

    root_exact = tuple(_witness_exact_term(row) for row in root_witnesses)
    _require(
        _exact_terms_signature(transform_exact_terms(root_exact, element))
        == _exact_terms_signature(root_exact),
        "compact semantic replay used an element outside H_root",
    )
    root_terms = {
        (term.column_index, term.signed_entries) for term in root_exact
    }
    live = set(root_terms)
    boundary: SparseEntries = ()
    goals: tuple[tuple[int, int], ...] = ()
    resources: set[int] = set()
    semantic_ids = []

    def relative_boundary(values: set[TermKey]) -> SparseEntries:
        return add_sparse(
            *(entries for _, entries in values),
            *(tuple((cell, -coefficient) for cell, coefficient in entries)
              for _, entries in root_terms),
        )

    for production_id in context:
        production = operations.get(production_id)
        if production is None:
            return False, "compact_source_operation_absent", tuple(semantic_ids)
        required_exact, produced_exact = _operation_exact_sides(production)
        required_image = transform_exact_terms(required_exact, element)
        produced_image = transform_exact_terms(produced_exact, element)
        required = {
            (term.column_index, term.signed_entries)
            for term in required_image
        }
        produced = {
            (term.column_index, term.signed_entries)
            for term in produced_image
        }
        if len(required) != len(required_exact):
            return False, "acted_duplicate_source", tuple(semantic_ids)
        if len(produced) != len(produced_exact):
            return False, "acted_duplicate_target", tuple(semantic_ids)
        if not required <= live:
            return False, "acted_required_exact_source_absent", tuple(semantic_ids)
        goal = _goal_image(getattr(production, "goal_pair", None), element)
        if goal is not None and (set(goal) & {
            value for pair in goals for value in pair
        }):
            return False, "acted_residual_goal_overlap", tuple(semantic_ids)
        remaining = live - required
        remaining_columns = {column for column, _ in remaining}
        if any(column in remaining_columns for column, _ in produced):
            return False, "acted_target_column_collision", tuple(semantic_ids)
        new_live = remaining | produced
        if len({column for column, _ in new_live}) != len(new_live):
            return False, "acted_target_support_collision", tuple(semantic_ids)
        operation_boundary = add_sparse(
            *(term.signed_entries for term in produced_image),
            *(tuple((cell, -coefficient) for cell, coefficient
                    in term.signed_entries) for term in required_image),
        )
        expected_operation_boundary = transform_sparse(
            getattr(production, "boundary_entries"), element,
        )
        if operation_boundary != expected_operation_boundary:
            return False, "acted_operation_boundary_mismatch", tuple(semantic_ids)
        new_boundary = add_sparse(boundary, operation_boundary)
        if relative_boundary(new_live) != new_boundary:
            return False, "acted_relative_boundary_mismatch", tuple(semantic_ids)
        live = new_live
        boundary = new_boundary
        if goal is not None:
            goals = tuple(sorted(goals + (goal,)))
        resources.update(
            element.column_image(column)
            for column in getattr(production, "resource_columns")
        )
        semantic_ids.append(_local_semantic_operation_id(production, element))

    expected_terms = {
        transform_term_key(term, element) for term in _record_terms(record)
    }
    if live != expected_terms:
        return False, "acted_result_term_mismatch", tuple(semantic_ids)
    if boundary != transform_sparse(_record_boundary(record), element):
        return False, "acted_result_boundary_mismatch", tuple(semantic_ids)
    if goals != _transform_goal_pairs(_record_goal_pairs(record), element):
        return False, "acted_result_goal_mismatch", tuple(semantic_ids)
    if tuple(sorted(resources)) != tuple(sorted(
        element.column_image(column) for column in _record_resources(record)
    )):
        return False, "acted_result_resource_mismatch", tuple(semantic_ids)
    return True, "replayed_local_operation_semantics", tuple(semantic_ids)


def _factorization_terms(record: object) -> tuple[ExactPresentationTerm, ...]:
    for name in ("refinement_terms", "f4_terms", "source_terms"):
        value = getattr(record, name, None)
        if value is not None:
            rows = tuple(value)
            if rows:
                return tuple(_witness_exact_term(row) for row in rows)
    raise Plan17OrbitError("factorization exposes no four exact source terms")


def _factorization_seed(record: object) -> ExactPresentationTerm:
    for name in ("seed_term", "primitive_seed", "target_term"):
        value = getattr(record, name, None)
        if value is not None:
            return _witness_exact_term(value)
    raise Plan17OrbitError("factorization exposes no exact primitive seed")


def _factorization_singletons(
    record: object,
) -> tuple[ExactPresentationTerm, ...]:
    """Return the two rooted goal-port terms replaced by the primitive seed."""

    for name in ("source_singletons", "missing_singletons",
                 "missing_root_singletons", "singleton_terms"):
        value = getattr(record, name, None)
        if value is not None:
            rows = tuple(value)
            if rows:
                _require(len(rows) == 2,
                         "factorization goal-port side is not a pair")
                return tuple(_witness_exact_term(row) for row in rows)
    raise Plan17OrbitError(
        "factorization exposes no exact rooted singleton goal ports"
    )


def _factorization_record_id(record: object) -> str:
    value = getattr(record, "factorization_id", None)
    if isinstance(value, str):
        return value
    return stable_digest({
        "schema": "plan17_factorization_key_id_v1",
        "key": factorization_key(record),
    })


def factorization_key(
    factorization: object, element: U3Symmetry | None = None,
) -> tuple[object, ...]:
    action = U3Symmetry.identity() if element is None else element
    source = transform_exact_terms(_factorization_terms(factorization), action)
    target = transform_exact_term(_factorization_seed(factorization), action)
    singletons = transform_exact_terms(
        _factorization_singletons(factorization), action,
    )
    goal = getattr(factorization, "goal_pair", None)
    return (
        _exact_terms_signature(source), _exact_term_signature(target),
        _exact_terms_signature(singletons), _goal_image(goal, action),
    )


def _primitive_seed_key(
    factorization: object, element: U3Symmetry | None = None,
) -> tuple[object, ...]:
    """Decorated primitive open seed, including its rooted goal ports."""

    action = U3Symmetry.identity() if element is None else element
    seed = transform_exact_term(_factorization_seed(factorization), action)
    singletons = transform_exact_terms(
        _factorization_singletons(factorization), action,
    )
    goal = _goal_image(getattr(factorization, "goal_pair", None), action)
    boundary = add_sparse(
        seed.signed_entries,
        *(tuple((cell, -coefficient) for cell, coefficient
                in term.signed_entries) for term in singletons),
    )
    return (
        _exact_term_signature(seed), _exact_terms_signature(singletons),
        goal, boundary,
    )


def _direct_orbits(
    universe: Sequence[object], group: Sequence[U3Symmetry], key_action,
) -> tuple[tuple[object, ...], ...]:
    objects = tuple(universe)
    keys = {key_action(value, U3Symmetry.identity()): value
            for value in objects}
    _require(len(keys) == len(objects),
             "orbit universe contains duplicate exact objects")
    unseen = set(keys)
    output = []
    while unseen:
        leader = min(unseen, key=repr)
        source = keys[leader]
        image_keys = {key_action(source, element) for element in group}
        _require(image_keys <= set(keys),
                 "declared orbit universe is not invariant")
        orbit = tuple(keys[key] for key in sorted(image_keys, key=repr))
        unseen -= image_keys
        output.append(orbit)
    return tuple(output)


def _spatial_role(column: int) -> str:
    from u3_anchor import spatial_class
    from u3_compiler import compile_columns

    return spatial_class(compile_columns()[column])


def _typed_portable_elements(
    source: object, target: object,
) -> tuple[U3Symmetry, ...]:
    """Find exact coordinate bijections satisfying the full template contract."""

    target_key = factorization_key(target)
    source_terms = _factorization_terms(source)
    source_seed = _factorization_seed(source)
    source_singletons = _factorization_singletons(source)
    target_terms = _factorization_terms(target)
    target_seed = _factorization_seed(target)
    target_singletons = _factorization_singletons(target)
    target_goal = getattr(target, "goal_pair", None)
    target_column_shape = (
        tuple(sorted(term.column_index for term in target_terms)),
        target_seed.column_index,
        tuple(sorted(term.column_index for term in target_singletons)),
    )
    output = []
    for element in symmetry_group():
        # Column/goal typing is a cheap necessary condition.  It eliminates
        # almost every ambient element before any factor tensor is expanded.
        image_column_shape = (
            tuple(sorted(element.column_image(term.column_index)
                         for term in source_terms)),
            element.column_image(source_seed.column_index),
            tuple(sorted(element.column_image(term.column_index)
                         for term in source_singletons)),
        )
        if (image_column_shape != target_column_shape
                or _goal_image(getattr(source, "goal_pair", None), element)
                != target_goal):
            continue
        if factorization_key(source, element) != target_key:
            continue
        # Exact transformed factors/signs already equal the target key.  The
        # additional role check prevents an arbitrary movement of the pinned
        # corner from being called one portable Plan-17 template.
        role_preserved = all(
            _spatial_role(term.column_index)
            == _spatial_role(element.column_image(term.column_index))
            for term in source_terms + (source_seed,) + source_singletons
        )
        if not role_preserved:
            continue
        source_zero = add_sparse(
            *(term.signed_entries for term in source_terms),
            tuple((cell, -coefficient)
                  for cell, coefficient in source_seed.signed_entries),
        )
        image_terms = transform_exact_terms(source_terms, element)
        image_seed = transform_exact_term(source_seed, element)
        image_zero = add_sparse(
            *(term.signed_entries for term in image_terms),
            tuple((cell, -coefficient)
                  for cell, coefficient in image_seed.signed_entries),
        )
        _require(not source_zero and not image_zero,
                 "portable factorization lost cancellation incidence")
        source_boundary = add_sparse(
            source_seed.signed_entries,
            *(tuple((cell, -coefficient) for cell, coefficient
                    in term.signed_entries)
              for term in source_singletons),
        )
        image_boundary = add_sparse(
            image_seed.signed_entries,
            *(tuple((cell, -coefficient) for cell, coefficient
                    in transform_exact_term(term, element).signed_entries)
              for term in source_singletons),
        )
        _require(
            transform_sparse(source_boundary, element) == image_boundary,
            "portable factorization lost its rooted cancellation cells",
        )
        output.append(element)
    return tuple(output)


@lru_cache(maxsize=1)
def rooted_orbit_report() -> dict[str, object]:
    """Classify entries under bounded semantic and authoritative actions.

    All 30 acted paths are replayed from literal factors using only the
    compact fixture.  The five identity paths retain their frozen operation
    IDs and provenance.  Nonidentity images remain semantic-only because this
    bounded report intentionally does not rebuild the 39,926-row ``G15+``
    producer and no action on its heterogeneous provenance IDs is defined.
    """

    from u3_plan17_replay import compile_replay_atlas

    atlas = compile_replay_atlas()
    fixture = atlas.fixture
    operation_by_id = fixture.operation_by_id
    group = derive_root_stabilizer()
    identity = U3Symmetry.identity()
    entries = tuple(atlas.entries)
    factorizations = tuple(atlas.factorizations)
    _require(len(entries) == len(factorizations) == 5,
             "Plan-17 rooted orbit input is not the five-entry atlas")

    requested_operation_ids = {
        production_id for entry in entries
        for production_id in _record_context(entry)
    }
    operations = registry_operation_action(
        fixture, group, requested_operation_ids,
    )
    op_index = {(row.source_production_id, row.symmetry_element_id): row
                for row in operations}
    rows = []
    endpoint_keys = set()
    semantic_qapp_keys = set()
    rooted_qapp_keys = set()
    semantic_replayable_endpoint_keys = set()
    rooted_reachable_endpoint_keys = set()
    for entry in sorted(entries, key=_record_id):
        context = _record_context(entry)
        _require(len(context) == 4,
                 "rooted entry does not have the exact four-step result path")
        for element in group:
            element_id = symmetry_id(element)
            operation_rows = tuple(op_index[(production_id, element_id)]
                                   for production_id in context)
            endpoint = _endpoint_key(entry, element)
            endpoint_keys.add(endpoint)
            semantic_replayable, semantic_reason, semantic_context = (
                _replay_transformed_compact_context(
                    entry, element, context, operation_by_id,
                    atlas.root_terms,
                )
            )
            identity_provenance_bound = (
                element == identity
                and all(row.provenance_transport_verified
                        for row in operation_rows)
            )
            rooted_reachable = (
                semantic_replayable and identity_provenance_bound
            )
            if semantic_replayable:
                semantic_replayable_endpoint_keys.add(endpoint)
                semantic_qapp_keys.add(_application_key(
                    entry, element, semantic_context,
                ))
            if rooted_reachable:
                rooted_reachable_endpoint_keys.add(endpoint)
                rooted_qapp_keys.add((
                    _application_key(entry, element, context),
                    tuple((production_id, _operation_provenance(
                        operation_by_id[production_id]
                    )) for production_id in context),
                ))
            rows.append({
                "entry_id": _record_id(entry),
                "symmetry_element_id": element_id,
                "endpoint_sha256": stable_digest(endpoint),
                "q_eq_sha256": stable_digest(endpoint[:2]),
                "semantic_q_app_sha256": (
                    None if not semantic_replayable else stable_digest(
                        _application_key(entry, element, semantic_context)
                )),
                "source_operation_ids": list(context),
                "local_semantic_operation_ids": list(semantic_context),
                "compact_semantic_target_operation_ids": [
                    list(row.target_production_ids) for row in operation_rows
                ],
                "local_operation_semantics_replayed": semantic_replayable,
                "local_operation_semantics_disposition": semantic_reason,
                "full_g15_registry_membership": (
                    "fixture_identity_bound" if element == identity
                    else "not_checked_in_bounded_scope"
                ),
                "provenance_transport_naturality": (
                    identity_provenance_bound
                ),
                "provenance_transport_statuses": [
                    row.provenance_transport_status for row in operation_rows
                ],
                "registry_semantic_replayable": (
                    semantic_replayable and element == identity
                ),
                "rooted_symmetry_reachable": rooted_reachable,
                "semantic_only": semantic_replayable and not rooted_reachable,
                "endpoint_only": not semantic_replayable,
            })

    # Orbit accounting is performed on the full saturation, not on the five
    # observed leaders; this is the invariant universe required by Burnside.
    endpoint_universe = tuple(sorted(endpoint_keys, key=repr))
    def endpoint_action(value, element):
        terms, boundary, goals = value
        return (
            tuple(sorted(transform_term_key(term, element) for term in terms)),
            transform_sparse(boundary, element),
            _transform_goal_pairs(goals, element),
        )
    endpoint_orbits = _direct_orbits(endpoint_universe, group,
                                     endpoint_action)
    endpoint_burnside, endpoint_fixed = _burnside_orbit_count(
        endpoint_universe, group, endpoint_action,
    )
    _require(len(endpoint_orbits) == endpoint_burnside,
             "rooted endpoint direct/Burnside counts disagree")

    factor_keys = {factorization_key(row, element)
                   for row in factorizations for element in group}
    factor_universe = tuple(sorted(factor_keys, key=repr))
    def factor_key_action(value, element):
        source, target, singletons, goal = value
        # Rehydrate only the exact data needed by the already verified
        # tensor/factor actions.
        def rehydrate(row):
            term = ExactPresentationTerm.from_factors(
                row[0], row[1], row[2],
            )
            _require(term.signed_entries == row[3],
                     "factorization signature failed exact rehydration")
            return term
        source_terms = tuple(rehydrate(row) for row in source)
        singleton_terms = tuple(rehydrate(row) for row in singletons)
        target_term = rehydrate(target)
        return (
            _exact_terms_signature(transform_exact_terms(source_terms, element)),
            _exact_term_signature(transform_exact_term(target_term, element)),
            _exact_terms_signature(transform_exact_terms(
                singleton_terms, element,
            )),
            _goal_image(goal, element),
        )
    factor_orbits = _direct_orbits(factor_universe, group,
                                   factor_key_action)
    factor_burnside, factor_fixed = _burnside_orbit_count(
        factor_universe, group, factor_key_action,
    )
    _require(len(factor_orbits) == factor_burnside,
             "factorization direct/Burnside counts disagree")

    primitive_by_key = {
        _primitive_seed_key(row): row for row in factorizations
    }
    _require(len(primitive_by_key) == 3,
             "five factorizations did not reduce to three primitive seeds")
    primitive_keys = {
        _primitive_seed_key(row, element)
        for row in primitive_by_key.values() for element in group
    }
    primitive_universe = tuple(sorted(primitive_keys, key=repr))
    def primitive_key_action(value, element):
        seed, singletons, goal, boundary = value
        def rehydrate(row):
            term = ExactPresentationTerm.from_factors(
                row[0], row[1], row[2],
            )
            _require(term.signed_entries == row[3],
                     "primitive-seed signature failed exact rehydration")
            return term
        seed_term = rehydrate(seed)
        singleton_terms = tuple(rehydrate(row) for row in singletons)
        return (
            _exact_term_signature(transform_exact_term(seed_term, element)),
            _exact_terms_signature(transform_exact_terms(
                singleton_terms, element,
            )),
            _goal_image(goal, element),
            transform_sparse(boundary, element),
        )
    primitive_orbits = _direct_orbits(
        primitive_universe, group, primitive_key_action,
    )
    primitive_burnside, primitive_fixed = _burnside_orbit_count(
        primitive_universe, group, primitive_key_action,
    )
    _require(len(primitive_orbits) == primitive_burnside,
             "primitive-seed direct/Burnside counts disagree")

    # Portable equivalence is tested under the complete declared target
    # coordinate group.  It preserves factors/signs/goals by construction and
    # is intentionally weaker than rooted coordinate reachability.
    observed_factor_keys = [factorization_key(row) for row in factorizations]
    portable_parent = list(range(len(factorizations)))
    def find(index: int) -> int:
        while portable_parent[index] != index:
            portable_parent[index] = portable_parent[portable_parent[index]]
            index = portable_parent[index]
        return index
    portable_maps: dict[tuple[int, int], tuple[str, ...]] = {}
    for left, source in enumerate(factorizations):
        for right, target in enumerate(observed_factor_keys):
            elements = _typed_portable_elements(source, factorizations[right])
            if elements:
                portable_maps[(left, right)] = tuple(sorted(
                    symmetry_id(element) for element in elements
                ))
                a, b = find(left), find(right)
                if a != b:
                    portable_parent[a] = b
    _require(all((right, left) in portable_maps
                 for left, right in portable_maps),
             "portable-template relation is not symmetric")
    portable_classes = Counter(find(index)
                               for index in range(len(factorizations)))
    portable_members: dict[int, list[int]] = defaultdict(list)
    for index in range(len(factorizations)):
        portable_members[find(index)].append(index)
    portable_class_rows = []
    for root, members in sorted(portable_members.items(), key=lambda row: (
        tuple(_factorization_record_id(factorizations[index])
              for index in row[1]),
    )):
        member_rows = tuple(sorted((
            {
                "factorization_id": _factorization_record_id(
                    factorizations[index]
                ),
                "goal_pair": list(factorizations[index].goal_pair),
                "seed_column": _factorization_seed(
                    factorizations[index]
                ).column_index,
                "refinement_columns": sorted(
                    term.column_index for term in _factorization_terms(
                        factorizations[index]
                    )
                ),
            } for index in members
        ), key=lambda row: row["factorization_id"]))
        witness_rows = tuple(sorted((
            {
                "source_factorization_id": _factorization_record_id(
                    factorizations[left]
                ),
                "target_factorization_id": _factorization_record_id(
                    factorizations[right]
                ),
                "symmetry_element_ids": list(element_ids),
            }
            for (left, right), element_ids in portable_maps.items()
            if left in members and right in members
        ), key=lambda row: (
            row["source_factorization_id"],
            row["target_factorization_id"],
        )))
        class_payload = {
            "members": member_rows,
            "directed_transport_witnesses": witness_rows,
        }
        portable_class_rows.append({
            "portable_class_id": stable_digest({
                "schema": "plan17_portable_factorization_class_v1",
                **class_payload,
            }),
            "size": len(members),
            **class_payload,
        })

    payload = {
        "kind": "plan17_rooted_orbit_atlas",
        "root_stabilizer": root_stabilizer_report(),
        "observed_entry_count": len(entries),
        "literal_endpoint_image_count": len(endpoint_universe),
        "local_semantic_replayable_endpoint_image_count": len(
            semantic_replayable_endpoint_keys
        ),
        "registry_replayable_endpoint_image_count": len(
            rooted_reachable_endpoint_keys
        ),
        "rooted_symmetry_reachable_endpoint_image_count": len(
            rooted_reachable_endpoint_keys
        ),
        "operation_semantic_only_endpoint_image_count": len(
            semantic_replayable_endpoint_keys - rooted_reachable_endpoint_keys
        ),
        "endpoint_only_image_count": (
            len(endpoint_universe) - len(semantic_replayable_endpoint_keys)
        ),
        "rooted_endpoint_orbit_count_direct": len(endpoint_orbits),
        "rooted_endpoint_orbit_count_burnside": endpoint_burnside,
        "rooted_endpoint_orbit_size_histogram": dict(sorted(Counter(
            len(orbit) for orbit in endpoint_orbits
        ).items())),
        "rooted_endpoint_burnside_fixed": [
            {"element_id": key, "fixed_count": value}
            for key, value in endpoint_fixed
        ],
        "q_eq_class_count": len({row["q_eq_sha256"] for row in rows}),
        "semantic_q_app_class_count": len(semantic_qapp_keys),
        "rooted_provenance_q_app_class_count": len(rooted_qapp_keys),
        "factorization_image_count": len(factor_universe),
        "factorization_orbit_count_direct": len(factor_orbits),
        "factorization_orbit_count_burnside": factor_burnside,
        "factorization_orbit_size_histogram": dict(sorted(Counter(
            len(orbit) for orbit in factor_orbits
        ).items())),
        "factorization_burnside_fixed": [
            {"element_id": key, "fixed_count": value}
            for key, value in factor_fixed
        ],
        "observed_primitive_seed_count": len(primitive_by_key),
        "primitive_seed_image_count": len(primitive_universe),
        "primitive_seed_orbit_count_direct": len(primitive_orbits),
        "primitive_seed_orbit_count_burnside": primitive_burnside,
        "primitive_seed_orbit_size_histogram": dict(sorted(Counter(
            len(orbit) for orbit in primitive_orbits
        ).items())),
        "primitive_seed_burnside_fixed": [
            {"element_id": key, "fixed_count": value}
            for key, value in primitive_fixed
        ],
        "portable_factorization_class_count": len(portable_classes),
        "portable_factorization_class_size_histogram": dict(sorted(Counter(
            portable_classes.values()
        ).items())),
        "portable_factorization_classes": portable_class_rows,
        "equivalence_levels": {
            "mathematical_endpoint_q_eq": "terms_and_relative_boundary",
            "rooted_application_q_app": (
                "q_eq_plus_goals_resources_and_operation_path"
            ),
            "local_semantic_application": (
                "q_app_under_exact_locally_acted_operation_semantics"
            ),
            "rooted_symmetry_image": (
                "q_app_plus_explicitly_transported_producer_provenance"
            ),
            "portable_factorization": (
                "exact_factor_sign_goal_cancellation_and_spatial_roles_under_"
                "declared_target_action"
            ),
        },
        "images": rows,
        "same_endpoint_operation_identity_conflated": False,
        "semantic_operation_match_promoted_to_provenance_transport": False,
        "nonidentity_provenance_action_defined": False,
        "full_g15_nonidentity_membership_checked": False,
        "broad_g15_producer_started": False,
        "geometric_image_promoted_to_rooted_symmetry_without_provenance": (
            False
        ),
        "every_registry_replayable_image_replayed_from_literal_root": True,
        "every_claimed_rooted_symmetry_image_transports_provenance": True,
    }
    payload["rooted_orbit_sha256"] = stable_digest(payload)
    return payload


__all__ = [
    "OperationImage", "Plan17OrbitError", "derive_root_stabilizer",
    "factorization_key", "registry_operation_action",
    "root_stabilizer_report", "rooted_orbit_report", "signed_root_terms",
    "symmetry_id", "transform_exact_term", "transform_exact_terms",
    "transform_sparse", "transform_term_key",
]
