"""Exact fixed-anchor symmetry transport for the Plan-10 root campaign.

The 7,633 anchored roots are deliberately stored without quotienting.  For
complete-root support counts, however, the twelve-element setwise stabilizer
of the fixed seven-term anchor gives honest bijections between roots.  This
module records those bijections and checks them against the literal port,
flexible, and seed-boundary-zero dictionaries.  It never identifies partial
core-ordinal intervals: the canonical core order is not symmetry invariant.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache

from u3_anchor import anchored_roots, fixed_anchor
from u3_branch import stable_digest
from u3_j1m6 import problem_from_root
from u3_j1m7_buffers import root_buffer_catalog
from u3_symmetry import (
    U3Symmetry,
    apply_word,
    column_permutation,
    word_stabilizer,
)


EXPECTED_ORBIT_COUNT = 653
EXPECTED_ORBIT_SIZE_HISTOGRAM = {1: 1, 4: 3, 6: 28, 12: 621}


class Plan10TransportError(ValueError):
    """A claimed fixed-anchor root transport is not literal or equivariant."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise Plan10TransportError(message)


def _symmetry_key(symmetry: U3Symmetry) -> tuple[int, ...]:
    return tuple(value for row in symmetry.value_permutations for value in row) + (
        symmetry.color_permutation
    )


def _map_mask(mask: int, permutation: tuple[int, ...]) -> int:
    output = 0
    value = mask
    while value:
        bit = value & -value
        output |= 1 << permutation[bit.bit_length() - 1]
        value ^= bit
    return output


@dataclass(frozen=True, slots=True)
class RootTransport:
    """One deterministic anchor-stabilizer arrow from an orbit leader."""

    representative_ordinal: int
    target_ordinal: int
    symmetry: U3Symmetry

    def __post_init__(self) -> None:
        roots = anchored_roots()
        _require(
            type(self.representative_ordinal) is int
            and type(self.target_ordinal) is int
            and 0 <= self.representative_ordinal < len(roots)
            and 0 <= self.target_ordinal < len(roots),
            "root transport ordinal is out of range",
        )
        _require(type(self.symmetry) is U3Symmetry,
                 "root transport has no typed symmetry")
        _require(
            apply_word(self.symmetry, fixed_anchor().indices)
            == tuple(sorted(fixed_anchor().indices)),
            "root transport does not stabilize the fixed anchor support",
        )
        source = roots[self.representative_ordinal]
        target = roots[self.target_ordinal]
        _require(
            apply_word(self.symmetry, source.seed_indices)
            == tuple(sorted(target.seed_indices)),
            "root transport does not carry the three literal seeds",
        )

    @property
    def transport_id(self) -> str:
        return stable_digest(self.to_data())

    def to_data(self) -> dict[str, object]:
        return {
            "schema": "plan10_anchor_root_transport_v1",
            "representative_ordinal": self.representative_ordinal,
            "target_ordinal": self.target_ordinal,
            "value_permutations": [list(row)
                                   for row in self.symmetry.value_permutations],
            "color_permutation": list(self.symmetry.color_permutation),
        }


@lru_cache(maxsize=1)
def anchor_root_transports() -> tuple[RootTransport, ...]:
    """Return one canonical leader-to-root arrow for every raw root."""

    roots = anchored_roots()
    by_seed = {tuple(sorted(root.seed_indices)): root.ordinal for root in roots}
    _require(len(by_seed) == len(roots), "root seed words are not injective")
    group = tuple(sorted(word_stabilizer(fixed_anchor().indices),
                         key=_symmetry_key))
    _require(len(group) == 12, "fixed-anchor support stabilizer changed")

    output: list[RootTransport | None] = [None] * len(roots)
    unseen = set(range(len(roots)))
    while unseen:
        initial = min(unseen)
        images: dict[int, U3Symmetry] = {}
        for symmetry in group:
            image = by_seed[apply_word(symmetry, roots[initial].seed_indices)]
            images.setdefault(image, symmetry)
        representative = min(images)

        # Recompute arrows from the canonical representative.  The first
        # symmetry in canonical group order is retained when the root has a
        # nontrivial stabilizer.
        arrows: dict[int, U3Symmetry] = {}
        for symmetry in group:
            image = by_seed[
                apply_word(symmetry, roots[representative].seed_indices)
            ]
            arrows.setdefault(image, symmetry)
        _require(set(arrows) == set(images),
                 "anchor-root orbit depends on its starting point")
        for target, symmetry in arrows.items():
            candidate = RootTransport(representative, target, symmetry)
            _require(output[target] in (None, candidate),
                     "anchor-root orbits overlap inconsistently")
            output[target] = candidate
        unseen -= set(arrows)

    result = tuple(item for item in output if item is not None)
    _require(len(result) == len(roots)
             and tuple(item.target_ordinal for item in result)
             == tuple(range(len(roots))),
             "anchor-root transports do not cover all raw roots")
    sizes = Counter(item.representative_ordinal for item in result)
    histogram = dict(sorted(Counter(sizes.values()).items()))
    _require(len(sizes) == EXPECTED_ORBIT_COUNT
             and histogram == EXPECTED_ORBIT_SIZE_HISTOGRAM,
             "fixed-anchor root orbit census changed")
    return result


def verify_root_transport(transport: RootTransport, *, deep: bool = True) -> bool:
    """Replay one root arrow, optionally through all completion dictionaries."""

    _require(type(transport) is RootTransport,
             "root transport verifier received an untyped record")
    source_root = anchored_roots()[transport.representative_ordinal]
    target_root = anchored_roots()[transport.target_ordinal]
    symmetry = transport.symmetry
    cells = symmetry.cell_permutation()
    columns = column_permutation(symmetry)

    _require(
        _map_mask(source_root.boundary_mask, cells) == target_root.boundary_mask,
        "transported root boundary differs from the target",
    )
    _require(
        tuple(sorted(cells[goal] for goal in source_root.unmatched_goals))
        == target_root.unmatched_goals,
        "transported unmatched goals differ from the target",
    )
    if not deep:
        return True

    source = problem_from_root(source_root)
    target = problem_from_root(target_root)
    source_ports = {
        (
            cells[option.port_cell], cells[option.goal], columns[option.column],
            _map_mask(option.junk_mask, cells),
            _map_mask(option.off_port_mask, cells),
            symmetry.profile_image(option.profile),
        )
        for domain in source.port_domains for option in domain.options
    }
    target_ports = {
        (
            option.port_cell, option.goal, option.column, option.junk_mask,
            option.off_port_mask, option.profile,
        )
        for domain in target.port_domains for option in domain.options
    }
    _require(source_ports == target_ports,
             "nonlinear one-port dictionary is not equivariant")

    source_flexible = {
        (cells[domain.goal], columns[option.column],
         _map_mask(option.junk_mask, cells))
        for domain in source.flexible_domains for option in domain.options
    }
    target_flexible = {
        (domain.goal, option.column, option.junk_mask)
        for domain in target.flexible_domains for option in domain.options
    }
    _require(source_flexible == target_flexible,
             "flexible dictionary is not equivariant")

    source_catalog = root_buffer_catalog(source_root.ordinal)
    target_catalog = root_buffer_catalog(target_root.ordinal)
    source_buffers = {
        (
            cells[item.goal], columns[item.column],
            symmetry.profile_image(item.profile),
            _map_mask(item.expansion_mask, cells),
            _map_mask(item.junk_mask, cells),
            tuple(sorted(columns[column] for column in item.preimage_columns)),
        )
        for item in source_catalog.buffers
    }
    target_buffers = {
        (
            item.goal, item.column, item.profile, item.expansion_mask,
            item.junk_mask, item.preimage_columns,
        )
        for item in target_catalog.buffers
    }
    _require(source_buffers == target_buffers,
             "seed-boundary-zero buffer dictionary is not equivariant")
    return True


@lru_cache(maxsize=1)
def root_transport_report() -> dict[str, object]:
    """Freeze the complete shallow orbit cover and deterministic arrows."""

    transports = anchor_root_transports()
    sizes = Counter(item.representative_ordinal for item in transports)
    rows = [item.to_data() for item in transports]
    return {
        "kind": "plan10_anchor_root_transport_report",
        "root_count": len(transports),
        "orbit_count": len(sizes),
        "orbit_size_histogram": dict(sorted(Counter(sizes.values()).items())),
        "transport_sha256": stable_digest({
            "schema": "plan10_anchor_root_transport_atlas_v1",
            "rows": rows,
        }),
        "partial_core_intervals_transportable": False,
        "complete_root_results_transportable": True,
    }


__all__ = [
    "EXPECTED_ORBIT_COUNT", "EXPECTED_ORBIT_SIZE_HISTOGRAM",
    "Plan10TransportError", "RootTransport", "anchor_root_transports",
    "root_transport_report", "verify_root_transport",
]
