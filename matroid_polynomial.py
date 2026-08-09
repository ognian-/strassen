#!/usr/bin/env python3
"""The represented epsilon matroid and honest typed enumerator slices.

This module keeps three families separate:

* the row code ``S^perp = im(epsilon*)`` paired with ``M(epsilon)``;
* the syzygy code ``S = ker(epsilon)`` paired with ``M*(epsilon)``;
* the affine goal coset, which is forbidden here and is routed to the signed
  MacWilliams/Krawtchouk layer.

Only independently evaluated Greene coefficients are reported.  The syzygy
coefficients W0--W4 are extracted once from represented-matroid subset ranks
and independently recomputed from column-XOR circuits.  The row code has only
its normalization coefficient completed.  Thus the Greene attempt is
``EXP_INCONCLUSIVE``.  Likewise, the preregistered G16 compression run stops
at a complete-orbit character cap.  A separate exact F7 contraction/deletion
certificate falsifies the declared *graphic* Tait convention.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import json
from math import comb
import os
from pathlib import Path
import stat

from exact_linalg import BaseRing, rank as exact_rank
from gadget_isotropy import get_u2_isotropy, permute_bits
from gadget_universe import build_universe, gf2_rank


MATROID_FAMILY = "GF(2)-represented epsilon matroid and typed code enumerators"
MATROID_SCHEMA = "P5-EPSILON-MATROID-REPORT-V1"
COVERAGE_SCHEMA = "P5-COVERAGE-LEDGER-V1"
GROUND_SIZE = 1000
AMBIENT_DIMENSION = 64
MATROID_RANK = 64
SYZYGY_DIMENSION = 936
SHORT_MAX_WEIGHT = 4
ORBIT_CHARACTER_CAP = 4096
ORBIT_CAP_CONTRACT = (
    "Phase-5 orbit cap: admit at most 4,096 characters and only complete G16 "
    "orbits; the first orbit crossing 4,096 is not partially admitted."
)
GREENE_CAP_CONTRACT = (
    "Phase-5 Greene cap contract: row-code complete G16 orbits cover at most "
    "4,096 characters; syzygy represented-matroid support-rank extraction "
    "covers weights at most 4."
)
GREENE_BRANCHES = ("ROW-CODE-S-PERP", "SYZYGY-CODE-S")
TAIT_BRANCHES = (
    "F7", "F7-STAR", "MK5", "MK33", "MK5-STAR", "MK33-STAR",
    "GENUS-ZERO", "MEDIAL-CHECKERBOARD",
)
F7_BASIS = (
    0, 1, 2, 3, 10, 11, 12, 13, 20, 21, 22, 23, 30, 31, 32, 33,
    100, 101, 102, 103, 110, 111, 112, 113, 120, 121, 122, 123,
    130, 131, 132, 133, 200, 201, 202, 203, 210, 211, 212, 213,
    220, 221, 222, 223, 230, 231, 232, 233, 300, 301, 302, 303,
    310, 311, 312, 313, 320, 321, 322, 323, 330, 331, 332, 333,
)
F7_REPRESENTATIVES = (0, 11, 44, 101, 404, 441, 444)
F7_QUOTIENT_COORDINATES = (1, 2, 3, 4, 5, 6, 7)
ROOT = Path(__file__).resolve().parent
PINNED_SYZYGY_PATH = ROOT / "u2_syzygies_w4.json"
PINNED_SYZYGY_SHA256 = (
    "13e39fdf323a4a70b491e63378841f6660f521156450a78e73dd1dc0d14e955d"
)
MAX_SYZYGY_FIXTURE_BYTES = 1_000_000
MAX_SYZYGY_JSON_INTEGER_DIGITS = 4
MAX_SYZYGY_JSON_DEPTH = 8
MAX_SYZYGY_JSON_NODES = 200_000


class MatroidPolynomialError(ValueError):
    """A represented matroid, coverage record, or certificate is malformed."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise MatroidPolynomialError(message)


def canonical_json_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=True, sort_keys=False, indent=2)
            + "\n").encode("ascii")


def _strict_int(value: object, label: str, *, lower: int = 0,
                upper: int | None = None) -> int:
    require(type(value) is int and value >= lower,
            f"{label} must be an exact integer >= {lower}")
    if upper is not None:
        require(value <= upper, f"{label} exceeds its hard ceiling")
    return value


def _admit_subset(subset: object, ground_size: int) -> tuple[int, ...]:
    require(type(subset) is tuple and len(subset) <= ground_size,
            "matroid subset must be a pre-bounded exact tuple")
    values = tuple(_strict_int(value, "matroid element", upper=ground_size - 1)
                   for value in subset)
    require(len(values) == len(set(values)), "matroid subset repeats an element")
    return values


@dataclass(frozen=True)
class GF2ColumnMatroid:
    """A labeled binary represented matroid with an exact rank oracle."""

    labels: tuple[str, ...]
    columns: tuple[int, ...]
    ambient_dimension: int

    def __post_init__(self) -> None:
        _strict_int(self.ambient_dimension, "ambient dimension", lower=1,
                    upper=AMBIENT_DIMENSION)
        require(type(self.labels) is tuple and type(self.columns) is tuple
                and 1 <= len(self.labels) == len(self.columns) <= GROUND_SIZE,
                "represented matroid has an invalid exact ground-set schema")
        require(all(type(label) is str and 1 <= len(label) <= 64
                    for label in self.labels)
                and len(set(self.labels)) == len(self.labels),
                "matroid labels must be unique bounded exact strings")
        require(all(type(column) is int and 0 <= column < (1 << self.ambient_dimension)
                    for column in self.columns),
                "matroid columns must be bounded exact GF(2) vectors")

    @property
    def ground_size(self) -> int:
        return len(self.columns)

    def rank(self, subset: object | None = None) -> int:
        indices = (tuple(range(self.ground_size)) if subset is None
                   else _admit_subset(subset, self.ground_size))
        return gf2_rank(tuple(self.columns[index] for index in indices))

    def exact_linalg_rank(self, subset: object | None = None) -> int:
        indices = (tuple(range(self.ground_size)) if subset is None
                   else _admit_subset(subset, self.ground_size))
        matrix = [
            [(self.columns[index] >> coordinate) & 1 for index in indices]
            for coordinate in range(self.ambient_dimension)
        ]
        return exact_rank(matrix, BaseRing.prime_field(2))


def epsilon_matroid() -> GF2ColumnMatroid:
    _, masks, _, _, *_ = build_universe(2, cap=2)
    labels = tuple(f"epsilon-column-{index:04d}" for index in range(len(masks)))
    matroid = GF2ColumnMatroid(labels, tuple(masks), AMBIENT_DIMENSION)
    require(matroid.ground_size == GROUND_SIZE
            and matroid.rank() == matroid.exact_linalg_rank() == MATROID_RANK,
            "epsilon column rank did not reconcile with exact_linalg")
    return matroid


def _xor_short_circuits(columns: tuple[int, ...]) -> dict[int, tuple[tuple[int, ...], ...]]:
    require(len(columns) == GROUND_SIZE and len(set(columns)) == GROUND_SIZE
            and all(column != 0 for column in columns),
            "short-circuit extraction requires the simple epsilon representation")
    index_of = {column: index for index, column in enumerate(columns)}
    pairs: dict[int, list[tuple[int, int]]] = {}
    for left in range(len(columns)):
        for right in range(left + 1, len(columns)):
            pairs.setdefault(columns[left] ^ columns[right], []).append((left, right))

    weight3: set[tuple[int, ...]] = set()
    for pair_xor, records in pairs.items():
        third = index_of.get(pair_xor)
        if third is None:
            continue
        for left, right in records:
            if third not in (left, right):
                weight3.add(tuple(sorted((left, right, third))))

    weight4: set[tuple[int, ...]] = set()
    for records in pairs.values():
        for first_index in range(len(records)):
            left, right = records[first_index]
            for second_left, second_right in records[first_index + 1:]:
                support = {left, right, second_left, second_right}
                if len(support) == 4:
                    weight4.add(tuple(sorted(support)))
    output = {
        3: tuple(sorted(weight3)),
        4: tuple(sorted(weight4)),
    }
    require(len(output[3]) == 3000 and len(output[4]) == 31500,
            "column-XOR circuit counts changed")
    for weight, supports in output.items():
        for support in supports:
            require(len(support) == weight
                    and gf2_rank(tuple(columns[index] for index in support)) == weight - 1
                    and not any(
                        gf2_rank(tuple(columns[index] for index in reduced)) < weight - 1
                        for reduced in combinations(support, weight - 1)
                    ), "short support is not an exact binary circuit")
    return output


def _bounded_regular_bytes(path: Path, cap: int) -> bytes:
    require(isinstance(path, Path) and type(cap) is int and cap > 0,
            "pinned syzygy path/cap has a non-exact type")
    try:
        before = path.lstat()
    except OSError as exc:
        raise MatroidPolynomialError("pinned syzygy fixture cannot be inspected") from exc
    require(stat.S_ISREG(before.st_mode) and not stat.S_ISLNK(before.st_mode),
            "pinned syzygy fixture must be a regular non-symlink file")
    require(before.st_size <= cap,
            "pinned syzygy fixture exceeds its byte cap")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0)
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise MatroidPolynomialError("safe no-follow syzygy open failed") from exc
    try:
        opened = os.fstat(descriptor)
        require(stat.S_ISREG(opened.st_mode)
                and (opened.st_dev, opened.st_ino) ==
                    (before.st_dev, before.st_ino)
                and opened.st_size == before.st_size
                and opened.st_size <= cap,
                "pinned syzygy fixture changed during safe open")
        pieces: list[bytes] = []
        remaining = cap + 1
        while remaining:
            piece = os.read(descriptor, min(65_536, remaining))
            if not piece:
                break
            pieces.append(piece)
            remaining -= len(piece)
        payload = b"".join(pieces)
    except OSError as exc:
        raise MatroidPolynomialError("bounded syzygy fixture read failed") from exc
    finally:
        os.close(descriptor)
    require(len(payload) == before.st_size and len(payload) <= cap,
            "pinned syzygy fixture changed size during bounded read")
    return payload


def _validate_bounded_json_tree(value: object, *, depth: int = 0,
                                nodes: list[int] | None = None) -> None:
    if nodes is None:
        nodes = [0]
    nodes[0] += 1
    require(depth <= MAX_SYZYGY_JSON_DEPTH,
            "pinned syzygy JSON exceeds its depth cap")
    require(nodes[0] <= MAX_SYZYGY_JSON_NODES,
            "pinned syzygy JSON exceeds its node cap")
    require(type(value) in {dict, list, str, int, bool, type(None)},
            "pinned syzygy JSON contains a forbidden scalar type")
    if type(value) is dict:
        for key, child in value.items():
            require(type(key) is str,
                    "pinned syzygy JSON has a non-string key")
            _validate_bounded_json_tree(child, depth=depth + 1, nodes=nodes)
    elif type(value) is list:
        for child in value:
            _validate_bounded_json_tree(child, depth=depth + 1, nodes=nodes)


def _load_pinned_short_fixture(
    path: Path = PINNED_SYZYGY_PATH,
    *, expected_sha256: str = PINNED_SYZYGY_SHA256,
) -> dict[int, tuple[tuple[int, ...], ...]]:
    require(type(expected_sha256) is str
            and len(expected_sha256) == 64
            and all(character in "0123456789abcdef"
                    for character in expected_sha256),
            "pinned syzygy digest must be lowercase SHA256")
    payload = _bounded_regular_bytes(path, MAX_SYZYGY_FIXTURE_BYTES)
    require(sha256(payload).hexdigest() == expected_sha256,
            "pinned syzygy fixture SHA256 mismatch")

    def pairs(values: list[tuple[str, object]]) -> dict[str, object]:
        output: dict[str, object] = {}
        for key, value in values:
            require(type(key) is str and key not in output,
                    "pinned syzygy JSON has a duplicate/non-string key")
            output[key] = value
        return output

    def integer(token: str) -> int:
        digits = token[1:] if token.startswith("-") else token
        require(len(digits) <= MAX_SYZYGY_JSON_INTEGER_DIGITS,
                "pinned syzygy JSON integer exceeds its digit cap")
        return int(token)

    try:
        document = json.loads(
            payload.decode("ascii"), object_pairs_hook=pairs,
            parse_int=integer,
            parse_float=lambda _: (_ for _ in ()).throw(
                MatroidPolynomialError("floats are forbidden in syzygy JSON")),
            parse_constant=lambda _: (_ for _ in ()).throw(
                MatroidPolynomialError("nonfinite syzygy JSON value")),
        )
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise MatroidPolynomialError("pinned syzygy fixture is not strict JSON") from exc
    _validate_bounded_json_tree(document)
    require(type(document) is dict and tuple(document) == ("3", "4"),
            "pinned syzygy fixture has the wrong exact shell domain")
    output: dict[int, tuple[tuple[int, ...], ...]] = {}
    for weight, expected in ((3, 3000), (4, 31500)):
        records = document[str(weight)]
        require(type(records) is list and len(records) == expected,
                "pinned syzygy shell has the wrong cardinality")
        supports = []
        for record in records:
            require(type(record) is list and len(record) == weight,
                    "pinned syzygy support has the wrong schema")
            support = tuple(_strict_int(value, "syzygy index", upper=999)
                            for value in record)
            require(tuple(sorted(support)) == support
                    and len(set(support)) == weight,
                    "pinned syzygy support is not a sorted set")
            supports.append(support)
        require(tuple(sorted(supports)) == tuple(supports)
                and len(set(supports)) == len(supports),
                "pinned syzygy shell is nondeterministic or duplicated")
        output[weight] = tuple(supports)
    return output


def greene_syzygy_check(matroid: GF2ColumnMatroid) -> dict[str, object]:
    circuits = _xor_short_circuits(matroid.columns)
    pinned = _load_pinned_short_fixture()
    require(circuits == pinned,
            "independent column-XOR circuits disagree with the pinned fixture")
    n = matroid.ground_size
    c3, c4 = len(circuits[3]), len(circuits[4])
    rank_profiles: dict[int, dict[int, int]] = {
        0: {0: 1},
        1: {1: n},
        2: {2: comb(n, 2)},
        3: {2: c3, 3: comb(n, 3) - c3},
        # A simple binary rank-2 flat contains at most three nonzero points;
        # distinct 3-circuits cannot share two elements.  Thus each extension
        # of a 3-circuit and each 4-circuit is a distinct nullity-one 4-set.
        4: {
            3: c3 * (n - 3) + c4,
            4: comb(n, 4) - c3 * (n - 3) - c4,
        },
    }
    support_subcode_sums = {
        weight: sum(count * (1 << (weight - subset_rank))
                    for subset_rank, count in profile.items())
        for weight, profile in rank_profiles.items()
    }
    greene_coefficients = []
    for weight in range(SHORT_MAX_WEIGHT + 1):
        coefficient = sum(
            (-1) ** (weight - subset_size)
            * comb(n - subset_size, weight - subset_size)
            * support_subcode_sums[subset_size]
            for subset_size in range(weight + 1)
        )
        greene_coefficients.append(coefficient)
    direct_coefficients = [1, 0, 0, c3, c4]
    require(greene_coefficients == direct_coefficients == [1, 0, 0, 3000, 31500],
            "coefficientwise dual-Greene support extraction failed")
    return {
        "typed_pair": "(S=ker(epsilon), M*(epsilon))",
        "identity_used": "dim{c in S:supp(c) subset B}=|B|-r_M(B)",
        "rank_profiles_by_subset_size": {
            str(weight): {str(rank_value): count
                          for rank_value, count in profile.items()}
            for weight, profile in rank_profiles.items()
        },
        "support_subcode_sums": [support_subcode_sums[index]
                                 for index in range(SHORT_MAX_WEIGHT + 1)],
        "greene_coefficients_W0_W4": greene_coefficients,
        "independent_column_xor_coefficients_W0_W4": direct_coefficients,
        "pinned_fixture_coefficients_W0_W4": [1, 0, 0,
                                                len(pinned[3]), len(pinned[4])],
        "pinned_fixture": {
            "path": "u2_syzygies_w4.json",
            "sha256": PINNED_SYZYGY_SHA256,
            "byte_cap": MAX_SYZYGY_FIXTURE_BYTES,
            "integer_digit_cap": MAX_SYZYGY_JSON_INTEGER_DIGITS,
            "depth_cap": MAX_SYZYGY_JSON_DEPTH,
            "node_cap": MAX_SYZYGY_JSON_NODES,
        },
        "coefficientwise_check": True,
    }


def row_code_normalization(matroid: GF2ColumnMatroid) -> dict[str, object]:
    # Full column rank makes epsilon* injective, hence only u=0 gives weight 0.
    require(matroid.rank() == AMBIENT_DIMENSION,
            "row-code normalization requires injective epsilon star")
    zero_word = sum(((column & 0).bit_count() & 1)
                    for column in matroid.columns)
    require(zero_word == 0, "zero character did not map to the zero row-code word")
    partial_path = ROOT / "coset_macwilliams.py"
    partial_sha256 = sha256(partial_path.read_bytes()).hexdigest()
    return {
        "typed_pair": "(S^perp=im(epsilon*), M(epsilon))",
        "exact_shells": {"W0": 1},
        "reason": "rank(epsilon)=64 makes epsilon* injective; u=0 is unique",
        "named_partial_input_scan": {
            "identifier": "COSET-MACWILLIAMS-SUPPORT-LE3-INPUT-SCAN",
            "path": "coset_macwilliams.py",
            "sha256": partial_sha256,
            "input_support_bound": 3,
            "input_character_count": 43744,
            "complete_output_weight_shell": False,
            "contributes_Greene_coefficients": False,
        },
        "support_at_most_3_dual_input_scan_used_as_complete_shell": False,
        "coefficientwise_check": True,
    }


def _permutation_cycle_count(permutation: tuple[int, ...]) -> int:
    require(type(permutation) is tuple and len(permutation) == AMBIENT_DIMENSION
            and len(set(permutation)) == AMBIENT_DIMENSION
            and all(type(value) is int and 0 <= value < AMBIENT_DIMENSION
                    for value in permutation),
            "character action is not a 64-point permutation")
    seen: set[int] = set()
    cycles = 0
    for start in range(AMBIENT_DIMENSION):
        if start in seen:
            continue
        cycles += 1
        current = start
        while current not in seen:
            seen.add(current)
            current = permutation[current]
        require(current == start, "character permutation cycle did not close")
    return cycles


def _row_word_weight(columns: tuple[int, ...], character: int) -> int:
    _strict_int(character, "row-code character", upper=(1 << AMBIENT_DIMENSION) - 1)
    return sum((column & character).bit_count() & 1 for column in columns)


def orbit_compression_attempt(matroid: GF2ColumnMatroid) -> dict[str, object]:
    _strict_int(ORBIT_CHARACTER_CAP, "orbit character cap", lower=1,
                upper=1_000_000)
    action = get_u2_isotropy()
    permutations = action.tensor_permutations
    require(len(permutations) == 16, "orbit compression requires verified G16")
    total_characters = 1 << AMBIENT_DIMENSION
    total_orbits_numerator = sum(
        1 << _permutation_cycle_count(permutation)
        for permutation in permutations
    )
    require(total_orbits_numerator % len(permutations) == 0,
            "Burnside character-orbit total is nonintegral")
    total_orbits = total_orbits_numerator // len(permutations)

    expanded: set[int] = set()
    records: list[dict[str, object]] = []
    boundary_orbit: tuple[int, ...] | None = None
    seed = 0
    while seed < total_characters:
        if seed in expanded:
            seed += 1
            continue
        orbit = tuple(sorted({permute_bits(seed, permutation)
                              for permutation in permutations}))
        require(seed == min(orbit) and not (set(orbit) & expanded),
                "character orbit enumeration lost its canonical frontier")
        if len(expanded) + len(orbit) > ORBIT_CHARACTER_CAP:
            boundary_orbit = orbit
            break
        weights = {_row_word_weight(matroid.columns, character)
                   for character in orbit}
        require(len(weights) == 1,
                "row-code output weight is not constant on a G16 orbit")
        expanded.update(orbit)
        records.append({
            "representative": seed,
            "orbit_size": len(orbit),
            "stabilizer_order": len(permutations) // len(orbit),
            "output_weight": weights.pop(),
        })
        seed += 1
    require(boundary_orbit is not None
            and 0 < len(expanded) <= ORBIT_CHARACTER_CAP < total_characters,
            "orbit compression unexpectedly completed or missed its cap")
    expanded_digest = sha256(
        b"".join(character.to_bytes(8, "big") for character in sorted(expanded))
    ).hexdigest()
    unexpanded_characters = total_characters - len(expanded)
    unexpanded_orbits = total_orbits - len(records)
    require(unexpanded_characters > 0 and unexpanded_orbits > 0,
            "orbit coverage frontier is unexpectedly empty")
    histogram: dict[int, int] = {}
    for record in records:
        weight = record["output_weight"]
        size = record["orbit_size"]
        histogram[weight] = histogram.get(weight, 0) + size  # type: ignore[operator]
    return {
        "row_id": "RR-P7-COMPLETE-DUAL-SHELLS/ORBIT-COMPRESSION",
        "terminal": "EXP_INCONCLUSIVE",
        "group": "verified G16 tensor-coordinate action",
        "declared_cap": ORBIT_CAP_CONTRACT,
        "character_cap": ORBIT_CHARACTER_CAP,
        "preflight": {
            "performed_before_orbit_expansion": True,
            "total_character_frontier": total_characters,
            "admitted": False,
        },
        "total_character_count": total_characters,
        "total_orbit_count_by_Burnside": total_orbits,
        "expanded_complete_orbit_count": len(records),
        "expanded_character_count": len(expanded),
        "expanded_characters_sha256": expanded_digest,
        "expanded_orbits": records,
        "observed_output_weight_histogram": [
            {"weight": weight, "character_count": histogram[weight]}
            for weight in sorted(histogram)
        ],
        "first_unadmitted_orbit": {
            "representative": min(boundary_orbit),
            "orbit_size": len(boundary_orbit),
        },
        "unexpanded_frontier": {
            "partition_predicate": (
                "all 64-bit characters not in the SHA256-bound union of "
                "expanded complete G16 orbits"
            ),
            "character_count": unexpanded_characters,
            "orbit_count": unexpanded_orbits,
            "complete_complement_ledger": True,
        },
        "signed_affine_goal_refinement_evaluated": False,
        "affine_goal_refinement_route": "signed MacWilliams/Krawtchouk only",
    }


def f7_minor_certificate(matroid: GF2ColumnMatroid) -> dict[str, object]:
    require(matroid.ground_size == GROUND_SIZE, "F7 certificate uses the fixed ground set")
    retained_basis = {F7_BASIS[index] for index in (0, 5, 17)}
    contraction = tuple(index for index in F7_BASIS if index not in retained_basis)
    representatives = F7_REPRESENTATIVES
    deletion = tuple(index for index in range(GROUND_SIZE)
                     if index not in set(contraction) | set(representatives))
    table = []
    contraction_rank = matroid.rank(contraction)
    for subset_mask in range(1 << len(representatives)):
        selected_positions = tuple(position for position in range(7)
                                   if (subset_mask >> position) & 1)
        selected_elements = tuple(representatives[position]
                                  for position in selected_positions)
        quotient_rank = matroid.rank(contraction + selected_elements) - contraction_rank
        standard_rank = gf2_rank(tuple(F7_QUOTIENT_COORDINATES[position]
                                       for position in selected_positions))
        require(quotient_rank == standard_rank,
                "candidate contraction/restriction is not the standard F7")
        table.append({
            "subset_mask": subset_mask,
            "quotient_rank": quotient_rank,
            "standard_F7_rank": standard_rank,
        })
    return {
        "schema": "P5-BINARY-MINOR-CERTIFICATE-V1",
        "minor": "F7",
        "ambient_matroid": "M(epsilon)",
        "declared_convention": "graphic",
        "basis": list(F7_BASIS),
        "basis_rank": matroid.rank(F7_BASIS),
        "contraction_set": list(contraction),
        "contraction_rank": contraction_rank,
        "deletion_set": list(deletion),
        "representatives": list(representatives),
        "quotient_coordinates_GF2_3": list(F7_QUOTIENT_COORDINATES),
        "subset_rank_table": table,
        "all_128_subset_ranks_verified": True,
    }


def verify_f7_minor_certificate(matroid: object, certificate: object) -> None:
    require(type(matroid) is GF2ColumnMatroid,
            "minor verifier requires an exact represented matroid")
    require(type(certificate) is dict and tuple(certificate) == (
        "schema", "minor", "ambient_matroid", "declared_convention", "basis",
        "basis_rank", "contraction_set", "contraction_rank", "deletion_set",
        "representatives", "quotient_coordinates_GF2_3", "subset_rank_table",
        "all_128_subset_ranks_verified",
    ), "F7 certificate has missing, extra, or reordered fields")
    require(certificate["schema"] == "P5-BINARY-MINOR-CERTIFICATE-V1"
            and certificate["minor"] == "F7"
            and certificate["ambient_matroid"] == "M(epsilon)"
            and certificate["declared_convention"] == "graphic"
            and certificate["all_128_subset_ranks_verified"] is True,
            "F7 certificate header or convention is malformed")
    for key, expected_length in (
        ("basis", 64), ("contraction_set", 61), ("deletion_set", 932),
        ("representatives", 7), ("quotient_coordinates_GF2_3", 7),
        ("subset_rank_table", 128),
    ):
        require(type(certificate[key]) is list
                and len(certificate[key]) == expected_length,
                f"F7 certificate {key} has the wrong exact length")
    basis = tuple(_strict_int(value, "basis element", upper=999)
                  for value in certificate["basis"])
    contraction = tuple(_strict_int(value, "contraction element", upper=999)
                        for value in certificate["contraction_set"])
    deletion = tuple(_strict_int(value, "deletion element", upper=999)
                     for value in certificate["deletion_set"])
    representatives = tuple(_strict_int(value, "minor representative", upper=999)
                            for value in certificate["representatives"])
    coordinates = tuple(_strict_int(value, "quotient coordinate", lower=1, upper=7)
                        for value in certificate["quotient_coordinates_GF2_3"])
    require(basis == F7_BASIS and representatives == F7_REPRESENTATIVES
            and coordinates == F7_QUOTIENT_COORDINATES
            and len(set(basis)) == 64 and len(set(contraction)) == 61
            and len(set(deletion)) == 932 and len(set(representatives)) == 7
            and not (set(contraction) & set(representatives))
            and set(contraction) | set(representatives) | set(deletion)
                == set(range(GROUND_SIZE))
            and not ((set(contraction) | set(representatives)) & set(deletion)),
            "F7 deletion/contraction partition or canonical seed changed")
    certificate_basis_rank = _strict_int(
        certificate["basis_rank"], "certificate basis rank", upper=64)
    certificate_contraction_rank = _strict_int(
        certificate["contraction_rank"], "certificate contraction rank", upper=64)
    require(certificate_basis_rank == matroid.rank(basis) == 64
            and certificate_contraction_rank == matroid.rank(contraction) == 61,
            "F7 basis or contraction rank is incorrect")
    table = certificate["subset_rank_table"]
    for subset_mask, record in enumerate(table):
        require(type(record) is dict and tuple(record) == (
            "subset_mask", "quotient_rank", "standard_F7_rank")
            and type(record["subset_mask"]) is int
            and type(record["quotient_rank"]) is int
            and type(record["standard_F7_rank"]) is int
            and record["subset_mask"] == subset_mask,
            "F7 subset-rank record is malformed or reordered")
        positions = tuple(index for index in range(7)
                          if (subset_mask >> index) & 1)
        selected = tuple(representatives[index] for index in positions)
        quotient_rank = matroid.rank(contraction + selected) - 61
        standard_rank = gf2_rank(tuple(coordinates[index] for index in positions))
        require(record["quotient_rank"] == quotient_rank == standard_rank
                and record["standard_F7_rank"] == standard_rank,
                "F7 subset rank or quotient coordinate was mutated")


def deterministic_minor_search(matroid: GF2ColumnMatroid) -> dict[str, object]:
    # The cap and candidate order are fixed before evaluating the seed.
    candidate_cap = 1
    candidate_seeds = ("CANONICAL-F7-BASIS-KEEP-POSITIONS-0-5-17",)
    require(len(candidate_seeds) <= candidate_cap,
            "minor-search seed frontier exceeds its preregistered cap")
    certificate = f7_minor_certificate(matroid)
    verify_f7_minor_certificate(matroid, certificate)
    return {
        "search_schema": "P5-DETERMINISTIC-MINOR-SEARCH-V1",
        "declared_convention": "graphic M(epsilon)",
        "candidate_cap": candidate_cap,
        "candidate_order": list(candidate_seeds),
        "audited_candidate_count": 1,
        "found_forbidden_minor": "F7",
        "terminal": "THM-NEG",
        "certificate": certificate,
    }


def phase5_matroid_payloads() -> tuple[dict[str, object], dict[str, object]]:
    matroid = epsilon_matroid()
    row_normalization = row_code_normalization(matroid)
    syzygy = greene_syzygy_check(matroid)
    orbit_attempt = orbit_compression_attempt(matroid)
    minor_search = deterministic_minor_search(matroid)
    f7_digest = sha256(canonical_json_bytes(minor_search["certificate"])).hexdigest()
    implementation_sha256 = sha256(Path(__file__).read_bytes()).hexdigest()

    greene_ledger = {
        "schema": COVERAGE_SCHEMA,
        "row_id": "RR-P5-GREENE-SLICES",
        "terminal": "EXP_INCONCLUSIVE",
        "closed_branch_universe": True,
        "declared_branch_ids": list(GREENE_BRANCHES),
        "declared_cap": GREENE_CAP_CONTRACT,
        "entries": [
            {
                "row_id": "RR-P5-GREENE-SLICES",
                "universe_id": "RR-P5-GREENE-SLICES-UNIVERSE",
                "branch_id": "ROW-CODE-S-PERP",
                "disposition": "capped-inconclusive",
                "cap": GREENE_CAP_CONTRACT,
                "evidence": [{"path": "matroid_polynomial.py",
                              "sha256": implementation_sha256}],
                "unexplored": ["output-weight shells W1 through W1000"],
            },
            {
                "row_id": "RR-P5-GREENE-SLICES",
                "universe_id": "RR-P5-GREENE-SLICES-UNIVERSE",
                "branch_id": "SYZYGY-CODE-S",
                "disposition": "capped-inconclusive",
                "cap": GREENE_CAP_CONTRACT,
                "evidence": [{"path": "matroid_polynomial.py",
                              "sha256": implementation_sha256}],
                "unexplored": ["output-weight shells W5 through W1000"],
            },
        ],
        "branch_results": [
            {
                "branch_id": "ROW-CODE-S-PERP",
                "exact_coefficients": {"W0": 1},
                "numeric_character_cap": ORBIT_CHARACTER_CAP,
                "partial_sparse_dual_input_scan_promoted": False,
            },
            {
                "branch_id": "SYZYGY-CODE-S",
                "exact_coefficients_W0_W4": [1, 0, 0, 3000, 31500],
                "numeric_support_weight_cap": 4,
            },
        ],
    }
    orbit_ledger = {
        "schema": COVERAGE_SCHEMA,
        "row_id": orbit_attempt["row_id"],
        "terminal": orbit_attempt["terminal"],
        "closed_branch_universe": True,
        "declared_branch_ids": ["ALL-G16-CHARACTER-ORBITS"],
        "declared_cap": ORBIT_CAP_CONTRACT,
        "entries": [{
            "row_id": orbit_attempt["row_id"],
            "universe_id": (
                "RR-P7-COMPLETE-DUAL-SHELLS/ORBIT-COMPRESSION-UNIVERSE"
            ),
            "branch_id": "ALL-G16-CHARACTER-ORBITS",
            "disposition": "capped-inconclusive",
            "cap": ORBIT_CAP_CONTRACT,
            "evidence": [{"path": "matroid_polynomial.py",
                          "sha256": implementation_sha256}],
            "unexplored": [
                "all characters and complete G16 orbits in the exact "
                "SHA256-bound complement recorded by branch_result"
            ],
        }],
        "branch_result": {
            "expanded_complete_orbit_count":
                orbit_attempt["expanded_complete_orbit_count"],
            "expanded_character_count": orbit_attempt["expanded_character_count"],
            "unexpanded_frontier": orbit_attempt["unexpanded_frontier"],
        },
        "commands": ["python p5_phase5_checks.py", "python -O p5_phase5_checks.py"],
    }
    tait_certificate = {
        "schema": "P5-TAIT-SCOPED-NEGATIVE-CERTIFICATE-V1",
        "fixture_only": False,
        "row_id": "RR-P5-TAIT",
        "terminal": "THM-NEG",
        "declared_convention": "graphic M(epsilon)",
        "obstruction_branch": "F7",
        "forbidden_minor_certificate_sha256": f7_digest,
        "forbidden_minor_certificate": minor_search["certificate"],
        "unexecuted_positive_chain_branches": list(TAIT_BRANCHES[1:]),
        "logical_scope": (
            "the exact F7 minor obstructs graphic and therefore planar-graphic "
            "realization of M(epsilon); later positive-chain searches are not "
            "classified as negative evidence"
        ),
        "nonclaims": [
            "no cographic obstruction",
            "no link polynomial",
            "no knot class or Reidemeister claim",
        ],
    }
    coverage = {
        "family": MATROID_FAMILY,
        "schema": "P5-MATROID-COVERAGE-BUNDLE-V1",
        "fixture_only": False,
        "greene": greene_ledger,
        "orbit_compression": orbit_ledger,
        "tait_scoped_negative": tait_certificate,
    }
    report = {
        "family": MATROID_FAMILY,
        "schema": MATROID_SCHEMA,
        "epsilon_column_matroid": {
            "object_type": "GF2ColumnMatroid",
            "labeled_element_count": matroid.ground_size,
            "ambient_dimension": matroid.ambient_dimension,
            "rank_oracle": matroid.rank(),
            "exact_linalg_rank": matroid.exact_linalg_rank(),
            "simple": len(set(matroid.columns)) == matroid.ground_size
                and all(matroid.columns),
        },
        "enumerator_typing": {
            "row_code": "S^perp=im(epsilon*) paired only with M(epsilon)",
            "syzygy_code": "S=ker(epsilon) paired only with M*(epsilon)",
            "affine_goal_coset": "forbidden here; signed MacWilliams/Krawtchouk only",
            "coset_counts_imported": False,
        },
        "row_code_normalization": row_normalization,
        "syzygy_W0_W4": syzygy,
        "greene_terminal": "EXP_INCONCLUSIVE",
        "full_enumerator_formulation": {
            "row_code": "sum over all u in GF(2)^64 by wt(epsilon* u)",
            "syzygy_code": "sum over all x in GF(2)^1000 with epsilon x=0 by wt(x)",
            "row_code_normalization": "W0=1",
            "syzygy_code_normalization": "W0=1",
            "completion_criterion": (
                "every one of 2^64 row characters and every one of 2^936 "
                "syzygy words accounted exactly at output weight"
            ),
            "registration_terminal": "REGISTERED",
            "finite_slice_is_full_enumerator": False,
        },
        "orbit_compression_attempt": orbit_attempt,
        "tait_attempt": {
            "row_id": "RR-P5-TAIT",
            "terminal": "THM-NEG",
            "declared_convention": "graphic M(epsilon)",
            "obstruction": "exact F7 minor",
            "minor_search": minor_search,
            "planar_graphic_chain_reached": False,
            "genus_zero_embedding_constructed": False,
            "medial_checkerboard_sign_chain_constructed": False,
        },
        "coverage_sha256": sha256(canonical_json_bytes(coverage)).hexdigest(),
        "nonclaims": [
            "no affine goal-coset coefficient is a Greene coefficient",
            "no support-at-most-3 dual-input scan is a complete output shell",
            "no full Tutte or full code weight enumerator",
            "no matroid polynomial is a link polynomial",
            "no knot class, Reidemeister theorem, or framework retirement",
        ],
    }
    return report, coverage


def main() -> None:
    report, coverage = phase5_matroid_payloads()
    require(report["epsilon_column_matroid"]["rank_oracle"] == 64
            and report["syzygy_W0_W4"]["greene_coefficients_W0_W4"]
                == [1, 0, 0, 3000, 31500]
            and report["greene_terminal"] == "EXP_INCONCLUSIVE"
            and report["tait_attempt"]["terminal"] == "THM-NEG"
            and coverage["fixture_only"] is False,
            "Phase-5 matroid terminal or exact slices regressed")
    print("epsilon column matroid: 1000 labeled elements, rank 64 [ok]")
    print("typed Greene slices: EXP_INCONCLUSIVE; syzygy W0-W4 exact [ok]")
    print("G16 full-enumerator orbit compression: EXP_INCONCLUSIVE [ok]")
    print("graphic Tait convention: THM-NEG by exact F7 minor [ok]")


if __name__ == "__main__":
    main()
