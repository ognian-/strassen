"""Separated projected ``h=8`` inventory for Plan 10.

This module counts the two and only two eight-nonlinear solutions of the
six-port parity projection.  It deliberately has no access to a full-mask
``h=8`` problem: the capacity sidecar below is only the triangle-inequality
test on six-core residual weights.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import permutations
from typing import Iterable, Mapping, Sequence

from u3_anchor import AnchoredRoot, anchored_roots
from u3_branch import stable_digest
from u3_margin_core import (
    NONLINEAR_PROFILES,
    ProjectedDomain,
    RootPortSpectrum,
    SpectrumSignature,
    all_root_port_spectra,
    root_port_spectrum,
    widened_margin_domains,
)


FLEXIBLE_FACTOR_H8 = 25 ** 5
H8_FULL_MASK_SOLVER_LAUNCHED = False

# Frozen after the complete producer pass and an independent direct-state
# replay on the declared controls.
EXPECTED_H8_INVENTORY_SHA256 = (
    "064615b0ce9380fb91bf62acb7439a9b2b9c079fcbac8f11e87fc66fe6061cfb"
)
EXPECTED_H8_SPECIAL_PROFILE_SHA256 = (
    "75795e43d24e8a6ba2a3e620f6034e6e7b570e5366139a3f83e051a54b2922e7"
)
EXPECTED_H8_TWO_BUFFER_BY_SPECIAL_PROFILE = (
    6_206_604_356_513_631_168,
    2_131_209_261_028_315_008,
    182_906_524_582_479_872,
    2_131_209_261_028_315_008,
    365_935_252_519_605_312,
    182_906_524_582_479_872,
    2_131_209_261_028_315_008,
    365_935_252_519_605_312,
    365_935_252_519_605_312,
    182_906_524_582_479_872,
)
EXPECTED_H8_REPEATED_BY_BOUNDARY_AND_SPECIAL_PROFILE = (
    (68_105_585_788_316, 8_056_140_801_868, 236_092_004_832, 0,
     6_567_673_821_420, 612_811_106_000, 11_509_661_704,
     137_354_094_760, 7_875_181_592, 0, 4_563_669_326_324,
     403_189_563_704, 8_302_585_392, 260_660_913_736,
     13_432_015_448, 2_085_670_256, 118_512_866_016,
     6_257_574_992, 3_780_664_664, 0),
    (73_996_430_836_972, 6_064_883_593_292, 136_101_312_996, 0,
     8_105_226_311_372, 453_799_979_264, 5_405_036_292,
     209_870_711_248, 6_493_097_328, 0, 7_103_277_723_252,
     435_640_029_800, 5_908_539_104, 583_144_934_248,
     17_723_330_640, 9_164_874_400, 183_104_367_552,
     7_783_056_048, 8_976_185_168, 0),
    (71_927_602_832_296, 6_463_396_631_924, 163_017_367_600, 0,
     7_009_031_645_360, 394_213_485_752, 5_615_432_088,
     185_168_059_736, 4_935_399_896, 0, 7_054_881_062_708,
     473_434_311_024, 7_523_681_320, 537_930_091_520,
     16_058_328_648, 9_676_149_040, 165_910_628_416,
     6_885_517_256, 7_969_027_576, 0),
    (77_705_030_530_648, 6_886_560_400_048, 153_053_372_204, 0,
     7_519_762_201_292, 448_543_687_264, 5_018_642_308,
     202_234_091_960, 7_465_155_840, 0, 8_238_669_392_244,
     544_313_751_832, 7_504_514_656, 611_411_516_544,
     19_543_374_704, 10_220_837_480, 207_455_885_280,
     8_157_315_432, 9_936_836_040, 0),
    (79_133_006_056_420, 8_081_677_763_176, 189_263_703_528, 0,
     7_858_016_464_860, 605_217_635_688, 8_523_608_256,
     221_892_318_064, 11_646_690_368, 0, 7_947_151_221_040,
     599_906_287_464, 8_217_178_704, 576_179_062_520,
     23_111_195_792, 9_934_864_288, 179_939_347_368,
     7_987_379_752, 7_877_310_552, 0),
    (73_047_715_615_284, 7_573_358_795_196, 207_488_732_728, 0,
     6_066_307_541_200, 520_906_007_408, 10_276_011_896,
     128_497_218_120, 7_932_867_520, 0, 8_218_369_259_936,
     579_007_957_552, 8_891_893_368, 466_165_382_808,
     18_032_623_632, 5_265_997_080, 230_093_399_256,
     9_277_549_064, 7_808_368_544, 0),
)
EXPECTED_H8_AGGREGATES: Mapping[str, tuple[int, ...]] = {
    "two_buffer_by_nu222": (
        1_004_857_480_896,
        63_586_283_414_640,
        1_709_931_109_190_976,
        25_337_654_557_055_472,
        223_969_290_963_085_248,
        1_191_384_891_850_933_968,
        3_643_614_128_626_876_032,
        5_692_524_813_067_343_184,
        3_468_152_169_589_451_328,
    ),
    "repeated_port_by_nu222": (
        2_545_536,
        207_708_432,
        7_392_475_872,
        149_872_316_496,
        1_892_971_897_728,
        15_253_100_337_264,
        76_573_889_772_288,
        218_989_540_518_000,
        273_173_964_454_752,
    ),
    "projected_h8_by_nu222": (
        1_004_860_026_432,
        63_586_491_123_072,
        1_709_938_501_666_848,
        25_337_804_429_371_968,
        223_971_183_934_982_976,
        1_191_400_144_951_271_232,
        3_643_690_702_516_648_320,
        5_692_743_802_607_861_184,
        3_468_425_343_553_906_080,
    ),
}
EXPECTED_H8_REPEATED_BY_BOUNDARY_ORDINAL: tuple[tuple[int, ...], ...] = (
    (
        362_466, 29_861_914, 1_072_913_472, 21_954_410_406,
        279_819_429_790, 2_274_762_128_210, 11_519_192_707_836,
        33_224_499_171_382, 41_793_602_655_548,
    ),
    (
        408_178, 33_536_210, 1_200_646_164, 24_467_441_854,
        310_462_134_536, 2_512_097_294_978, 12_660_099_404_208,
        36_337_846_086_110, 45_486_726_966_738,
    ),
    (
        386_824, 31_908_844, 1_146_668_748, 23_449_156_880,
        298_508_219_180, 2_422_659_376_008, 12_243_544_880_016,
        35_233_480_528_428, 44_210_428_527_232,
    ),
    (
        445_102, 36_424_584, 1_298_280_960, 26_332_453_376,
        332_500_002_988, 2_677_147_757_348, 13_425_487_029_992,
        38_347_555_439_972, 47_774_523_671_454,
    ),
    (
        529_526, 41_995_002, 1_457_671_164, 28_907_389_954,
        358_062_783_854, 2_835_617_573_486, 14_016_792_875_412,
        39_532_092_099_838, 48_696_575_169_604,
    ),
    (
        413_440, 33_981_878, 1_216_295_364, 24_761_464_026,
        313_619_327_380, 2_530_816_207_234, 12_708_772_874_824,
        36_314_067_192_270, 45_212_107_464_176,
    ),
)
EXPECTED_H8_CONTROL_ROWS: Mapping[
    int, tuple[tuple[int, ...], tuple[tuple[int, ...], ...]]
] = {
    0: (
        (
            30_750_844, 2_146_848_452, 63_360_700_104,
            1_025_254_767_420, 9_843_687_422_232, 56_497_869_574_540,
            184_629_056_161_064, 303_574_694_263_828,
            192_158_136_768_028,
        ),
        (
            (0, 88, 6_696, 215_444, 3_810_972, 40_112_272,
             251_618_600, 871_992_516, 1_289_004_340),
            (0, 88, 6_696, 215_444, 3_810_972, 40_112_272,
             251_618_600, 871_992_516, 1_289_004_340),
            (0, 88, 6_696, 215_444, 3_810_972, 40_112_272,
             251_618_600, 871_992_516, 1_289_004_340),
            (0, 88, 6_696, 215_444, 3_810_972, 40_112_272,
             251_618_600, 871_992_516, 1_289_004_340),
            (4, 430, 19_432, 486_562, 7_423_936, 70_949_274,
             415_912_872, 1_370_341_766, 1_946_238_188),
            (4, 430, 19_432, 486_562, 7_423_936, 70_949_274,
             415_912_872, 1_370_341_766, 1_946_238_188),
        ),
    ),
    300: (
        (
            0, 0, 1_199_600_208, 54_525_008_520, 979_099_972_512,
            8_675_618_566_128, 38_484_495_172_032, 76_572_345_301_608,
            54_621_107_387_952,
        ),
        (
            (0, 0, 0, 0, 25_984, 1_010_912, 14_789_600,
             96_451_936, 236_580_288),
            (0, 0, 0, 0, 25_984, 1_010_912, 14_789_600,
             96_451_936, 236_580_288),
            (0, 0, 0, 0, 16_056, 626_268, 9_148_368,
             59_219_844, 143_146_920),
            (0, 0, 0, 0, 16_056, 626_268, 9_148_368,
             59_219_844, 143_146_920),
            (0, 0, 312, 23_220, 687_648, 10_534_812, 88_785_816,
             392_097_648, 710_746_848),
            (0, 0, 312, 23_220, 687_648, 10_534_812, 88_785_816,
             392_097_648, 710_746_848),
        ),
    ),
    7_632: (
        (
            20_509_632, 1_543_161_008, 49_247_656_168,
            859_710_698_704, 8_857_909_239_208, 54_141_583_375_168,
            186_309_622_840_744, 316_882_121_724_992,
            204_545_482_529_160,
        ),
        (
            (0, 192, 14_160, 449_216, 7_926_880, 83_924_720,
             532_844_960, 1_878_344_288, 2_836_405_152),
            (0, 192, 14_160, 449_216, 7_926_880, 83_924_720,
             532_844_960, 1_878_344_288, 2_836_405_152),
            (8, 728, 29_344, 680_880, 9_902_112, 92_107_968,
             533_936_024, 1_761_170_424, 2_528_952_080),
            (0, 0, 480, 31_008, 831_488, 11_871_024, 95_298_272,
             408_267_904, 729_772_848),
            (0, 0, 480, 31_008, 831_488, 11_871_024, 95_298_272,
             408_267_904, 729_772_848),
            (8, 728, 29_344, 680_880, 9_902_112, 92_107_968,
             533_936_024, 1_761_170_424, 2_528_952_080),
        ),
    ),
}

TWO_BUFFER_CAPACITY_BOUNDS = (
    ((3, 3), 10),
    ((3, 7), 14),
    ((7, 7), 18),
)
REPEATED_PORT_CAPACITY_BOUNDS = (
    ((2, 2), 8),
    ((2, 6), 12),
    ((6, 6), 16),
)
FINAL_FIVE_FLEXIBLE_WEIGHTS = (0, 2, 4)
_PORT_PERMUTATIONS = tuple(permutations(range(6)))
SPECIAL_PROFILES = ("122", "212", "221", "222")
_PROFILE_ORDINAL = {
    profile: ordinal for ordinal, profile in enumerate(SPECIAL_PROFILES)
}


def _profile_compositions(total: int) -> tuple[tuple[int, ...], ...]:
    """Return the canonical four-profile multisets of a fixed cardinality."""

    return tuple(
        (count_122, count_212, count_221,
         total - count_122 - count_212 - count_221)
        for count_122 in range(total + 1)
        for count_212 in range(total - count_122 + 1)
        for count_221 in range(total - count_122 - count_212 + 1)
    )


TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS = _profile_compositions(2)
REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS = _profile_compositions(3)

# Each row is ``(zero profile counts, six port profile-count rows)``.  Unlike
# ``SpectrumSignature``, no three low-curvature profiles are merged here.
SpecialProfileSignature = tuple[
    tuple[tuple[int, ...], tuple[tuple[int, ...], ...]], ...
]


class H8ProjectionError(ValueError):
    """An ``h=8`` projected count or capacity-only record is malformed."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise H8ProjectionError(message)


def _is_count_vector(values: object) -> bool:
    return (type(values) is tuple and len(values) == 9
            and all(type(value) is int and value >= 0 for value in values))


def _is_profile_vector(values: object, length: int) -> bool:
    return (type(values) is tuple and len(values) == length
            and all(type(value) is int and value >= 0 for value in values))


def _is_digest(value: object) -> bool:
    return (type(value) is str and len(value) == 64
            and all(character in "0123456789abcdef" for character in value))


def _add_colored(
    target: list[int], source: Sequence[int], low: int, high: int,
) -> None:
    """Add one low/222-colored option to a degree-at-most-eight vector."""

    if low:
        for degree, value in enumerate(source):
            target[degree] += low * value
    if high:
        for degree, value in enumerate(source[:-1]):
            target[degree + 1] += high * value


def _freeze_polynomial(values: Sequence[int]) -> tuple[int, ...]:
    typed = tuple(values)
    _require(_is_count_vector(typed), "projected colored count is malformed")
    return typed


@dataclass(frozen=True, slots=True)
class H8ModeCounts:
    """The two disjoint projected populations, refined by ``nu_222``."""

    two_buffer_by_nu222: tuple[int, ...]
    repeated_port_by_port_and_nu222: tuple[tuple[int, ...], ...]

    def __post_init__(self) -> None:
        _require(_is_count_vector(self.two_buffer_by_nu222)
                 and type(self.repeated_port_by_port_and_nu222) is tuple
                 and len(self.repeated_port_by_port_and_nu222) == 6
                 and all(_is_count_vector(row)
                         for row in self.repeated_port_by_port_and_nu222),
                 "h=8 mode vectors must retain six physical nine-lane ports")

    @property
    def repeated_port_by_nu222(self) -> tuple[int, ...]:
        return tuple(sum(row[degree]
                         for row in self.repeated_port_by_port_and_nu222)
                     for degree in range(9))

    @property
    def projected_by_nu222(self) -> tuple[int, ...]:
        return tuple(left + right for left, right in zip(
            self.two_buffer_by_nu222, self.repeated_port_by_nu222,
        ))

    @property
    def two_buffer_population(self) -> int:
        return sum(self.two_buffer_by_nu222)

    @property
    def repeated_port_population(self) -> int:
        return sum(self.repeated_port_by_nu222)


@dataclass(frozen=True, slots=True)
class H8SpecialProfileMarginals:
    """Exact selected-role profile multisets, without choosing a base term.

    The two-buffer row classifies only the two zero-port terms.  Each physical
    repeated-port row classifies the unordered distinguished triple.  These
    are deliberately scalar marginals beside, rather than a cross-product
    with, the existing total-``nu_222`` lanes.
    """

    two_buffer_by_zero_profile_multiset: tuple[int, ...]
    repeated_port_by_port_and_triple_profile_multiset: tuple[
        tuple[int, ...], ...
    ]

    def __post_init__(self) -> None:
        _require(
            _is_profile_vector(
                self.two_buffer_by_zero_profile_multiset,
                len(TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS),
            )
            and type(
                self.repeated_port_by_port_and_triple_profile_multiset
            ) is tuple
            and len(
                self.repeated_port_by_port_and_triple_profile_multiset
            ) == 6
            and all(
                _is_profile_vector(
                    row, len(REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS)
                )
                for row in (
                    self.repeated_port_by_port_and_triple_profile_multiset
                )
            ),
            "h=8 special-profile marginals have a malformed shape",
        )

    @property
    def two_buffer_population(self) -> int:
        return sum(self.two_buffer_by_zero_profile_multiset)

    @property
    def repeated_port_population(self) -> int:
        return sum(
            sum(row)
            for row in self.repeated_port_by_port_and_triple_profile_multiset
        )

    def to_data(self, boundary_cells: tuple[int, ...]) -> dict[str, object]:
        _require(
            type(boundary_cells) is tuple
            and len(boundary_cells) == 6
            and boundary_cells == tuple(sorted(set(boundary_cells))),
            "special-profile rows need six sorted physical boundary cells",
        )
        return {
            "profiles": list(SPECIAL_PROFILES),
            "two_buffer_zero_profile_compositions": [
                list(row) for row in TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS
            ],
            "two_buffer_counts": list(
                self.two_buffer_by_zero_profile_multiset
            ),
            "repeated_port_triple_profile_compositions": [
                list(row)
                for row in REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS
            ],
            "repeated_port_counts_by_boundary_cell": [
                [cell, list(row)]
                for cell, row in zip(
                    boundary_cells,
                    self.repeated_port_by_port_and_triple_profile_multiset,
                )
            ],
        }


@dataclass(frozen=True, slots=True)
class H8RootInventory:
    """One root's exact, projected, distinct-goal ``h=8`` inventory."""

    root_ordinal: int
    edge_ordinals: tuple[int, int, int]
    boundary_cells: tuple[int, ...]
    modes: H8ModeCounts
    special_profiles: H8SpecialProfileMarginals
    spectrum_quotient_by_nu222: tuple[int, ...]
    repeated_port_rows_sha256: str
    special_profile_rows_sha256: str

    def __post_init__(self) -> None:
        _require(type(self.root_ordinal) is int and 0 <= self.root_ordinal < 7_633
                 and len(self.edge_ordinals) == 3
                 and self.edge_ordinals == tuple(sorted(set(self.edge_ordinals)))
                 and len(self.boundary_cells) == 6
                 and self.boundary_cells == tuple(sorted(set(self.boundary_cells))),
                 "h=8 root identity is malformed")
        _require(type(self.modes) is H8ModeCounts
                 and type(self.special_profiles) is H8SpecialProfileMarginals
                 and _is_count_vector(self.spectrum_quotient_by_nu222),
                 "h=8 root count vectors are malformed")
        _require(self.repeated_port_rows_sha256 == stable_digest({
            "schema": "plan10_h8_physical_repeated_port_rows_v1",
            "root_ordinal": self.root_ordinal,
            "rows": [
                [cell, list(row)] for cell, row in zip(
                    self.boundary_cells,
                    self.modes.repeated_port_by_port_and_nu222,
                )
            ],
        }), "h=8 repeated-port rows lost their physical boundary binding")
        _require(self.modes.projected_by_nu222
                 == self.spectrum_quotient_by_nu222,
                 "separated h=8 modes do not exhaust the projected coefficient")
        _require(
            self.special_profiles.two_buffer_population
            == self.modes.two_buffer_population
            and all(
                sum(profile_row) == sum(nu222_row)
                for profile_row, nu222_row in zip(
                    self.special_profiles
                    .repeated_port_by_port_and_triple_profile_multiset,
                    self.modes.repeated_port_by_port_and_nu222,
                )
            ),
            "h=8 selected-profile marginals do not conserve mode populations",
        )
        _require(
            self.special_profile_rows_sha256 == stable_digest({
                "schema": "plan10_h8_special_profile_marginals_v1",
                "root_ordinal": self.root_ordinal,
                "boundary_cells": list(self.boundary_cells),
                "marginals": self.special_profiles.to_data(
                    self.boundary_cells
                ),
            }),
            "h=8 selected-profile marginals lost their root/port binding",
        )

    def to_data(self) -> list[object]:
        """Return the frozen v2 row retained for its existing digest."""

        return [
            self.root_ordinal,
            list(self.edge_ordinals),
            list(self.boundary_cells),
            list(self.modes.two_buffer_by_nu222),
            [
                [cell, list(row)] for cell, row in zip(
                    self.boundary_cells,
                    self.modes.repeated_port_by_port_and_nu222,
                )
            ],
            list(self.modes.repeated_port_by_nu222),
            list(self.spectrum_quotient_by_nu222),
            self.repeated_port_rows_sha256,
        ]

    def special_profile_data(self) -> dict[str, object]:
        """Return the separately digestible v1 selected-role refinement."""

        return {
            "root_ordinal": self.root_ordinal,
            "edge_ordinals": list(self.edge_ordinals),
            "boundary_cells": list(self.boundary_cells),
            "marginals": self.special_profiles.to_data(self.boundary_cells),
            "special_profile_rows_sha256": self.special_profile_rows_sha256,
        }


def _two_buffer_counts(signature: SpectrumSignature) -> tuple[int, ...]:
    """Count two zero choices and one choice at each port, by color.

    Processing the thirteen goal rows once enforces distinct goals.  The state
    is ``(number_of_zero_choices, occupied_port_mask)``; any second choice at
    a goal or any repeated port is therefore absent from this mode.
    """

    zero = (0,) * 9
    initial = [0] * 9
    initial[0] = 1
    states: dict[tuple[int, int], tuple[int, ...]] = {(0, 0): tuple(initial)}
    for zero_low, zero_222, port_counts in signature:
        output: dict[tuple[int, int], list[int]] = defaultdict(
            lambda: [0] * 9
        )
        for (zero_count, port_mask), polynomial in states.items():
            target = output[(zero_count, port_mask)]
            for degree, value in enumerate(polynomial):
                target[degree] += value  # this goal remains flexible
            if zero_count < 2:
                _add_colored(
                    output[(zero_count + 1, port_mask)],
                    polynomial, zero_low, zero_222,
                )
            for port, (low, high) in enumerate(port_counts):
                bit = 1 << port
                if not port_mask & bit:
                    _add_colored(
                        output[(zero_count, port_mask | bit)],
                        polynomial, low, high,
                    )
        states = {state: tuple(polynomial)
                  for state, polynomial in output.items()
                  if polynomial != list(zero)}
    return _freeze_polynomial(states.get((2, 63), zero))


def _one_repeated_port_counts(
    signature: SpectrumSignature, distinguished_port: int,
) -> tuple[int, ...]:
    """Count the canonical unordered three-choice distinguished-port sets.

    Goal rows are consumed in canonical order.  The distinguished multiplicity
    advances from zero to three without designating any one of its three terms
    as a base; consequently each increasing triple of goals is visited once,
    not three times.  Every other port is capped at one and zero choices are
    excluded.
    """

    _require(type(distinguished_port) is int
             and 0 <= distinguished_port < 6,
             "distinguished port is outside the six-port projection")
    other_ports = tuple(port for port in range(6)
                        if port != distinguished_port)
    other_bit = {port: 1 << ordinal
                 for ordinal, port in enumerate(other_ports)}
    zero = (0,) * 9
    initial = [0] * 9
    initial[0] = 1
    states: dict[tuple[int, int], tuple[int, ...]] = {(0, 0): tuple(initial)}
    for _, _, port_counts in signature:
        output: dict[tuple[int, int], list[int]] = defaultdict(
            lambda: [0] * 9
        )
        for (distinguished_count, other_mask), polynomial in states.items():
            target = output[(distinguished_count, other_mask)]
            for degree, value in enumerate(polynomial):
                target[degree] += value  # this goal remains flexible
            if distinguished_count < 3:
                low, high = port_counts[distinguished_port]
                _add_colored(
                    output[(distinguished_count + 1, other_mask)],
                    polynomial, low, high,
                )
            for port in other_ports:
                bit = other_bit[port]
                if not other_mask & bit:
                    low, high = port_counts[port]
                    _add_colored(
                        output[(distinguished_count, other_mask | bit)],
                        polynomial, low, high,
                    )
        states = {state: tuple(polynomial)
                  for state, polynomial in output.items()
                  if polynomial != list(zero)}
    return _freeze_polynomial(states.get((3, 31), zero))


def _increment_profile(
    composition: tuple[int, ...], profile_ordinal: int,
) -> tuple[int, ...]:
    updated = list(composition)
    updated[profile_ordinal] += 1
    return tuple(updated)


def _two_buffer_special_profile_counts(
    signature: SpecialProfileSignature,
) -> tuple[int, ...]:
    """Classify the unordered zero-port pair by its four-profile multiset."""

    initial_composition = (0,) * len(SPECIAL_PROFILES)
    states: dict[tuple[int, int, tuple[int, ...]], int] = {
        (0, 0, initial_composition): 1
    }
    for zero_profiles, port_profiles in signature:
        output: dict[tuple[int, int, tuple[int, ...]], int] = defaultdict(int)
        for (zero_count, port_mask, composition), population in states.items():
            output[(zero_count, port_mask, composition)] += population
            if zero_count < 2:
                for profile_ordinal, count in enumerate(zero_profiles):
                    if count:
                        output[(
                            zero_count + 1,
                            port_mask,
                            _increment_profile(composition, profile_ordinal),
                        )] += population * count
            for port, profile_counts in enumerate(port_profiles):
                bit = 1 << port
                count = sum(profile_counts)
                if count and not port_mask & bit:
                    output[(zero_count, port_mask | bit, composition)] += (
                        population * count
                    )
        states = output
    return tuple(
        states.get((2, 63, composition), 0)
        for composition in TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS
    )


def _one_repeated_port_special_profile_counts(
    signature: SpecialProfileSignature, distinguished_port: int,
) -> tuple[int, ...]:
    """Classify the base-free distinguished triple by profile multiset."""

    _require(type(distinguished_port) is int
             and 0 <= distinguished_port < 6,
             "special-profile distinguished port is outside the projection")
    other_ports = tuple(
        port for port in range(6) if port != distinguished_port
    )
    other_bit = {
        port: 1 << ordinal for ordinal, port in enumerate(other_ports)
    }
    initial_composition = (0,) * len(SPECIAL_PROFILES)
    states: dict[tuple[int, int, tuple[int, ...]], int] = {
        (0, 0, initial_composition): 1
    }
    for _, port_profiles in signature:
        output: dict[tuple[int, int, tuple[int, ...]], int] = defaultdict(int)
        for (distinguished_count, other_mask, composition), population in (
            states.items()
        ):
            output[(distinguished_count, other_mask, composition)] += population
            if distinguished_count < 3:
                for profile_ordinal, count in enumerate(
                    port_profiles[distinguished_port]
                ):
                    if count:
                        output[(
                            distinguished_count + 1,
                            other_mask,
                            _increment_profile(composition, profile_ordinal),
                        )] += population * count
            for port in other_ports:
                bit = other_bit[port]
                count = sum(port_profiles[port])
                if count and not other_mask & bit:
                    output[(
                        distinguished_count,
                        other_mask | bit,
                        composition,
                    )] += population * count
        states = output
    return tuple(
        states.get((3, 31, composition), 0)
        for composition in REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS
    )


@lru_cache(maxsize=None)
def _special_profile_marginals_from_signature(
    signature: SpecialProfileSignature,
) -> H8SpecialProfileMarginals:
    """Count the two minimal selected-role profile marginals exactly."""

    _require(type(signature) is tuple and len(signature) == 13,
             "special-profile counter needs thirteen projected goal rows")
    _require(
        all(
            len(zero_profiles) == 4
            and len(port_profiles) == 6
            and all(len(row) == 4 for row in port_profiles)
            and all(
                type(value) is int and value >= 0
                for row in (zero_profiles,) + port_profiles
                for value in row
            )
            for zero_profiles, port_profiles in signature
        ),
        "special-profile signature has malformed count rows",
    )
    return H8SpecialProfileMarginals(
        _two_buffer_special_profile_counts(signature),
        tuple(
            _one_repeated_port_special_profile_counts(signature, port)
            for port in range(6)
        ),
    )


@lru_cache(maxsize=None)
def _mode_counts_from_signature(signature: SpectrumSignature) -> H8ModeCounts:
    """Count both modes for a canonical projection signature."""

    _require(type(signature) is tuple and len(signature) == 13,
             "h=8 mode counter needs thirteen projected goal rows")
    two_buffer = _two_buffer_counts(signature)
    repeated_rows = tuple(
        _one_repeated_port_counts(signature, port) for port in range(6)
    )
    return H8ModeCounts(two_buffer, repeated_rows)


def _permute_signature(
    signature: SpectrumSignature, permutation: tuple[int, ...],
) -> SpectrumSignature:
    return tuple(sorted(
        (zero_low, zero_222,
         tuple(port_counts[port] for port in permutation))
        for zero_low, zero_222, port_counts in signature
    ))


@lru_cache(maxsize=None)
def _canonical_to_physical_permutation(
    physical_signature: SpectrumSignature,
    canonical_signature: SpectrumSignature,
) -> tuple[int, ...]:
    """Recover which sorted physical boundary port occupies each atlas port."""

    _require(len(physical_signature) == len(canonical_signature) == 13,
             "h=8 port relabeling needs thirteen goal rows")
    for permutation in _PORT_PERMUTATIONS:
        if _permute_signature(physical_signature, permutation) == canonical_signature:
            return permutation
    raise H8ProjectionError(
        "canonical spectrum cannot be relabeled to its physical boundary ports"
    )


def _physical_mode_counts(spectrum: RootPortSpectrum) -> H8ModeCounts:
    """Relabel cached atlas-port counts into sorted physical boundary order."""

    canonical = _mode_counts_from_signature(spectrum.canonical_signature)
    physical_signature = tuple(sorted(
        projection.factor_row() for projection in spectrum.projections
    ))
    # At canonical position ``j``, the spectrum canonicalizer placed physical
    # port ``permutation[j]``.  Invert that assignment for root serialization.
    permutation = _canonical_to_physical_permutation(
        physical_signature, spectrum.canonical_signature,
    )
    physical_rows: list[tuple[int, ...] | None] = [None] * 6
    for canonical_port, physical_port in enumerate(permutation):
        physical_rows[physical_port] = (
            canonical.repeated_port_by_port_and_nu222[canonical_port]
        )
    _require(all(row is not None for row in physical_rows),
             "canonical-to-physical port map is not bijective")
    return H8ModeCounts(
        canonical.two_buffer_by_nu222,
        tuple(row for row in physical_rows if row is not None),
    )


@lru_cache(maxsize=None)
def _special_profile_factor_row(
    goal: int, boundary_cells: tuple[int, ...],
) -> tuple[tuple[int, ...], tuple[tuple[int, ...], ...]]:
    """Project one literal goal while retaining all four nonlinear profiles."""

    boundary_mask = sum(1 << cell for cell in boundary_cells)
    port_ordinal = {
        cell: ordinal for ordinal, cell in enumerate(boundary_cells)
    }
    zero = [0] * len(SPECIAL_PROFILES)
    ports = [[0] * len(SPECIAL_PROFILES) for _ in range(6)]
    domain = widened_margin_domains()[goal]
    for choice in domain.nonlinear_choices:
        _require(choice.profile in NONLINEAR_PROFILES
                 and choice.profile in _PROFILE_ORDINAL,
                 "special-profile projection met an unknown profile")
        overlap = choice.junk_mask & boundary_mask
        _require(overlap.bit_count() <= 1,
                 "special-profile choice reaches several seed ports")
        profile = _PROFILE_ORDINAL[choice.profile]
        if not overlap:
            zero[profile] += 1
            continue
        cell = (overlap & -overlap).bit_length() - 1
        ports[port_ordinal[cell]][profile] += 1
    return tuple(zero), tuple(tuple(row) for row in ports)


def _physical_special_profile_signature(
    spectrum: RootPortSpectrum,
) -> SpecialProfileSignature:
    rows = tuple(sorted(
        _special_profile_factor_row(projection.goal, spectrum.boundary_cells)
        for projection in spectrum.projections
    ))
    collapsed = tuple(sorted(
        (
            sum(zero_profiles[:3]), zero_profiles[3],
            tuple(
                (sum(profile_counts[:3]), profile_counts[3])
                for profile_counts in port_profiles
            ),
        )
        for zero_profiles, port_profiles in rows
    ))
    physical_signature = tuple(sorted(
        projection.factor_row() for projection in spectrum.projections
    ))
    _require(collapsed == physical_signature,
             "four-profile projection does not collapse to the port spectrum")
    return rows


def _permute_special_profile_signature(
    signature: SpecialProfileSignature, permutation: tuple[int, ...],
) -> SpecialProfileSignature:
    return tuple(sorted(
        (
            zero_profiles,
            tuple(port_profiles[port] for port in permutation),
        )
        for zero_profiles, port_profiles in signature
    ))


def _physical_special_profile_marginals(
    spectrum: RootPortSpectrum,
) -> H8SpecialProfileMarginals:
    """Count a cached canonical signature, then restore physical port rows."""

    physical_signature = tuple(sorted(
        projection.factor_row() for projection in spectrum.projections
    ))
    permutation = _canonical_to_physical_permutation(
        physical_signature, spectrum.canonical_signature,
    )
    profiled = _physical_special_profile_signature(spectrum)
    canonical_profiled = _permute_special_profile_signature(
        profiled, permutation,
    )
    canonical = _special_profile_marginals_from_signature(
        canonical_profiled
    )
    physical_rows: list[tuple[int, ...] | None] = [None] * 6
    for canonical_port, physical_port in enumerate(permutation):
        physical_rows[physical_port] = (
            canonical.repeated_port_by_port_and_triple_profile_multiset[
                canonical_port
            ]
        )
    _require(all(row is not None for row in physical_rows),
             "special-profile canonical-to-physical map is not bijective")
    return H8SpecialProfileMarginals(
        canonical.two_buffer_by_zero_profile_multiset,
        tuple(row for row in physical_rows if row is not None),
    )


def _spectrum_quotient(spectrum: RootPortSpectrum) -> tuple[int, ...]:
    values = []
    for nu222 in range(9):
        quotient, remainder = divmod(
            spectrum.coefficient(8, nu222), FLEXIBLE_FACTOR_H8,
        )
        _require(remainder == 0,
                 "h=8 projected coefficient lost its five flexible factors")
        values.append(quotient)
    return tuple(values)


def root_h8_inventory(
    root: AnchoredRoot,
    spectrum: RootPortSpectrum | None = None,
) -> H8RootInventory:
    """Return one exact projected inventory; no full junk mask is inspected."""

    _require(type(root) is AnchoredRoot,
             "h=8 root inventory needs a literal anchored root")
    typed_spectrum = root_port_spectrum(root) if spectrum is None else spectrum
    _require(type(typed_spectrum) is RootPortSpectrum
             and typed_spectrum.edge_ordinals == root.edge_ordinals,
             "h=8 spectrum belongs to another anchored root")
    modes = _physical_mode_counts(typed_spectrum)
    special_profiles = _physical_special_profile_marginals(typed_spectrum)
    port_rows_digest = stable_digest({
        "schema": "plan10_h8_physical_repeated_port_rows_v1",
        "root_ordinal": root.ordinal,
        "rows": [
            [cell, list(row)] for cell, row in zip(
                typed_spectrum.boundary_cells,
                modes.repeated_port_by_port_and_nu222,
            )
        ],
    })
    special_profile_digest = stable_digest({
        "schema": "plan10_h8_special_profile_marginals_v1",
        "root_ordinal": root.ordinal,
        "boundary_cells": list(typed_spectrum.boundary_cells),
        "marginals": special_profiles.to_data(
            typed_spectrum.boundary_cells
        ),
    })
    return H8RootInventory(
        root.ordinal,
        root.edge_ordinals,
        typed_spectrum.boundary_cells,
        modes,
        special_profiles,
        _spectrum_quotient(typed_spectrum),
        port_rows_digest,
        special_profile_digest,
    )


@lru_cache(maxsize=1)
def all_root_h8_inventories() -> tuple[H8RootInventory, ...]:
    """Count the separated projected modes for all 7,633 roots exactly."""

    roots = anchored_roots()
    spectra = all_root_port_spectra()
    _require(len(roots) == len(spectra) == 7_633,
             "h=8 all-root inputs changed")
    result = tuple(root_h8_inventory(root, spectrum)
                   for root, spectrum in zip(roots, spectra))
    _require(tuple(row.root_ordinal for row in result) == tuple(range(7_633)),
             "h=8 inventory lost canonical root order")
    return result


def _sum_vectors(vectors: Iterable[Sequence[int]]) -> tuple[int, ...]:
    output = [0] * 9
    for vector in vectors:
        _require(len(vector) == 9, "h=8 aggregate received a short vector")
        for index, value in enumerate(vector):
            output[index] += value
    return tuple(output)


def independent_direct_mode_counts(
    projections: Sequence[ProjectedDomain],
) -> H8ModeCounts:
    """Independent control: count degree eight, then classify terminal states.

    Unlike the producer's two mode-specific recurrences, this route retains a
    single state ``(selected, zero_count, six_port_multiplicities, nu_222)``.
    Only after all thirteen goal rows have been processed are terminal states
    assigned to either mode.
    """

    typed = tuple(projections)
    _require(len(typed) == 13
             and all(type(item) is ProjectedDomain for item in typed),
             "independent h=8 replay needs thirteen projected domains")
    # Counts above three can never reach either terminal pattern.  Keeping
    # selected<=8 and zero<=2 is likewise a safe target-specific truncation.
    states: dict[tuple[int, int, tuple[int, ...], int], int] = {
        (0, 0, (0,) * 6, 0): 1
    }
    for projection in typed:
        output: dict[tuple[int, int, tuple[int, ...], int], int] = defaultdict(int)
        for state, population in states.items():
            selected, zero_count, port_multiplicities, nu222 = state
            output[state] += population
            if selected == 8:
                continue
            if zero_count < 2:
                for color, count in enumerate(projection.zero_counts):
                    if count:
                        output[(selected + 1, zero_count + 1,
                                port_multiplicities, nu222 + color)] += (
                                    population * count
                                )
            for port, pair in enumerate(projection.port_counts):
                if port_multiplicities[port] >= 3:
                    continue
                updated = list(port_multiplicities)
                updated[port] += 1
                multiplicities = tuple(updated)
                for color, count in enumerate(pair):
                    if count:
                        output[(selected + 1, zero_count, multiplicities,
                                nu222 + color)] += population * count
        states = output

    two = [0] * 9
    repeated = [[0] * 9 for _ in range(6)]
    for (selected, zero_count, multiplicities, nu222), population in states.items():
        if selected != 8:
            continue
        if zero_count == 2 and multiplicities == (1,) * 6:
            two[nu222] += population
        elif (zero_count == 0
              and tuple(sorted(multiplicities)) == (1, 1, 1, 1, 1, 3)):
            distinguished = multiplicities.index(3)
            repeated[distinguished][nu222] += population
    return H8ModeCounts(tuple(two), tuple(tuple(row) for row in repeated))


@dataclass(frozen=True, slots=True)
class CapacityBound:
    """A necessary precursor-weight ceiling, and nothing stronger."""

    mode: str
    extra_mask_sizes: tuple[int, int]
    precursor_weight_ceiling: int

    def __post_init__(self) -> None:
        _require(self.mode in ("two_buffer", "repeated_port")
                 and len(self.extra_mask_sizes) == 2
                 and self.extra_mask_sizes
                 == tuple(sorted(self.extra_mask_sizes))
                 and all(type(size) is int and size > 0
                         for size in self.extra_mask_sizes)
                 and self.precursor_weight_ceiling
                 == 4 + sum(self.extra_mask_sizes),
                 "h=8 capacity row violates its triangle-inequality ceiling")

    def admits(self, residual_weight: int) -> bool:
        _require(type(residual_weight) is int and residual_weight >= 0,
                 "precursor residual weight must be nonnegative")
        return (residual_weight % 2 == 0
                and residual_weight <= self.precursor_weight_ceiling)

    def to_data(self) -> list[object]:
        return [self.mode, list(self.extra_mask_sizes),
                self.precursor_weight_ceiling]


CAPACITY_CENSUS_SCHEMA = "plan10_h8_capacity_census_v2"
CAPACITY_CENSUS_RAW_ROOT_COUNT = 7_633
CAPACITY_CENSUS_REQUIRED_CEILING = 18
CAPACITY_COVERAGE_KINDS = frozenset((
    "literal_all_roots",
    "verified_orbit_transport",
))


def _canonical_weight_histogram(
    histogram: Mapping[int, int],
) -> tuple[tuple[int, int], ...]:
    typed = dict(histogram)
    _require(
        all(
            type(weight) is int and weight >= 0
            and type(count) is int and count >= 0
            for weight, count in typed.items()
        ),
        "capacity histogram is malformed",
    )
    return tuple(sorted(
        (weight, count) for weight, count in typed.items() if count
    ))


def _capacity_census_payload(
    coverage_kind: str,
    raw_root_count: int,
    completed_raw_root_count: int,
    residual_weight_ceiling: int,
    source_coverage_sha256: str,
    residual_weight_histogram: tuple[tuple[int, int], ...],
) -> dict[str, object]:
    return {
        "schema": CAPACITY_CENSUS_SCHEMA,
        "coverage_kind": coverage_kind,
        "raw_root_count": raw_root_count,
        "completed_raw_root_count": completed_raw_root_count,
        "residual_weight_ceiling": residual_weight_ceiling,
        "source_coverage_sha256": source_coverage_sha256,
        "residual_weight_histogram": [
            list(row) for row in residual_weight_histogram
        ],
    }


@dataclass(frozen=True, slots=True)
class CapacityCensusProvenance:
    """Digest-bound provenance for a bounded six-core residual census."""

    coverage_kind: str
    raw_root_count: int
    completed_raw_root_count: int
    residual_weight_ceiling: int
    source_coverage_sha256: str
    residual_weight_histogram: tuple[tuple[int, int], ...]
    census_sha256: str

    def __post_init__(self) -> None:
        _require(
            self.coverage_kind in CAPACITY_COVERAGE_KINDS
            and type(self.raw_root_count) is int
            and self.raw_root_count == CAPACITY_CENSUS_RAW_ROOT_COUNT
            and type(self.completed_raw_root_count) is int
            and 0 <= self.completed_raw_root_count <= self.raw_root_count
            and type(self.residual_weight_ceiling) is int
            and self.residual_weight_ceiling >= 0
            and _is_digest(self.source_coverage_sha256)
            and type(self.residual_weight_histogram) is tuple
            and all(
                type(row) is tuple and len(row) == 2
                for row in self.residual_weight_histogram
            ),
            "capacity census provenance is malformed",
        )
        canonical = _canonical_weight_histogram(
            dict(self.residual_weight_histogram)
        )
        _require(
            canonical == self.residual_weight_histogram
            and all(
                weight <= self.residual_weight_ceiling
                for weight, _ in canonical
            ),
            "capacity census histogram is noncanonical or exceeds its ceiling",
        )
        expected = stable_digest(_capacity_census_payload(
            self.coverage_kind,
            self.raw_root_count,
            self.completed_raw_root_count,
            self.residual_weight_ceiling,
            self.source_coverage_sha256,
            self.residual_weight_histogram,
        ))
        _require(
            _is_digest(self.census_sha256) and self.census_sha256 == expected,
            "capacity census digest does not bind its coverage and histogram",
        )

    @classmethod
    def create(
        cls,
        residual_weight_histogram: Mapping[int, int],
        *,
        coverage_kind: str,
        completed_raw_root_count: int,
        residual_weight_ceiling: int,
        source_coverage_sha256: str,
    ) -> "CapacityCensusProvenance":
        histogram = _canonical_weight_histogram(
            residual_weight_histogram
        )
        payload = _capacity_census_payload(
            coverage_kind,
            CAPACITY_CENSUS_RAW_ROOT_COUNT,
            completed_raw_root_count,
            residual_weight_ceiling,
            source_coverage_sha256,
            histogram,
        )
        return cls(
            coverage_kind,
            CAPACITY_CENSUS_RAW_ROOT_COUNT,
            completed_raw_root_count,
            residual_weight_ceiling,
            source_coverage_sha256,
            histogram,
            stable_digest(payload),
        )

    @property
    def exclusion_coverage_complete(self) -> bool:
        return (
            self.completed_raw_root_count == self.raw_root_count
            and self.residual_weight_ceiling
            >= CAPACITY_CENSUS_REQUIRED_CEILING
        )

    def to_data(self) -> dict[str, object]:
        payload = _capacity_census_payload(
            self.coverage_kind,
            self.raw_root_count,
            self.completed_raw_root_count,
            self.residual_weight_ceiling,
            self.source_coverage_sha256,
            self.residual_weight_histogram,
        )
        payload["census_sha256"] = self.census_sha256
        payload["exclusion_coverage_complete"] = (
            self.exclusion_coverage_complete
        )
        return payload


@lru_cache(maxsize=1)
def capacity_bounds() -> tuple[CapacityBound, ...]:
    rows = tuple(
        CapacityBound("two_buffer", sizes, ceiling)
        for sizes, ceiling in TWO_BUFFER_CAPACITY_BOUNDS
    ) + tuple(
        CapacityBound("repeated_port", sizes, ceiling)
        for sizes, ceiling in REPEATED_PORT_CAPACITY_BOUNDS
    )
    _require(max(row.precursor_weight_ceiling for row in rows
                 if row.mode == "two_buffer") == 18
             and max(row.precursor_weight_ceiling for row in rows
                     if row.mode == "repeated_port") == 16,
             "h=8 mode capacity maxima changed")
    return rows


def capacity_sidecar_report(
    residual_weight_histogram: Mapping[int, int] | None = None,
    *,
    census_provenance: CapacityCensusProvenance | None = None,
    coverage_complete: bool | None = None,
) -> dict[str, object]:
    """Classify an optional six-core census using only necessary ceilings.

    Exclusion requires a digest-bound, all-root census through weight 18.  The
    legacy ``coverage_complete`` flag is reported but deliberately has no
    authority.  An absent, ad-hoc, or partial census is non-exclusionary.  This
    helper never constructs, enumerates, joins, or solves an eight-nonlinear
    word.
    """

    _require(
        coverage_complete is None or type(coverage_complete) is bool,
        "legacy capacity coverage flag is malformed",
    )
    _require(
        census_provenance is None
        or type(census_provenance) is CapacityCensusProvenance,
        "capacity census provenance has the wrong type",
    )
    if census_provenance is None:
        histogram_rows = (
            () if residual_weight_histogram is None
            else _canonical_weight_histogram(residual_weight_histogram)
        )
    else:
        histogram_rows = census_provenance.residual_weight_histogram
        if residual_weight_histogram is not None:
            _require(
                _canonical_weight_histogram(residual_weight_histogram)
                == histogram_rows,
                "capacity histogram differs from its digest-bound census",
            )
    histogram = dict(histogram_rows)
    survivors = {}
    for row in capacity_bounds():
        key = f"{row.mode}:{row.extra_mask_sizes[0]}+{row.extra_mask_sizes[1]}"
        survivors[key] = sum(count for weight, count in histogram.items()
                             if row.admits(weight))
    mode_survivors = {
        mode: sum(count for weight, count in histogram.items()
                  if any(row.mode == mode and row.admits(weight)
                         for row in capacity_bounds()))
        for mode in ("two_buffer", "repeated_port")
    }
    grounded_complete = bool(
        census_provenance is not None
        and census_provenance.exclusion_coverage_complete
    )
    can_exclude = bool(
        grounded_complete
        and all(value == 0 for value in mode_survivors.values())
    )
    return {
        "kind": "plan10_h8_capacity_sidecar_v2_digest_bound_census",
        "mathematical_scope": "six_core_residual_weight_triangle_inequality_only",
        "final_five_flexible_residual_weights": list(
            FINAL_FIVE_FLEXIBLE_WEIGHTS
        ),
        "bounds": [row.to_data() for row in capacity_bounds()],
        "observed_residual_weight_histogram": dict(sorted(histogram.items())),
        "coverage_complete": grounded_complete,
        "census_provenance": (
            None if census_provenance is None
            else census_provenance.to_data()
        ),
        "census_sha256": (
            None if census_provenance is None
            else census_provenance.census_sha256
        ),
        "legacy_coverage_complete_claim": coverage_complete,
        "ungrounded_complete_claim_ignored": bool(
            coverage_complete is True and not grounded_complete
        ),
        "survivors_by_bound": survivors,
        "survivors_by_mode": mode_survivors,
        "capacity_exclusion_authorized": can_exclude,
        "h8_full_mask_solver_launched": H8_FULL_MASK_SOLVER_LAUNCHED,
    }


@lru_cache(maxsize=1)
def h8_projection_report() -> dict[str, object]:
    """Freeze the exact all-root inventory and its separated aggregates."""

    rows = all_root_h8_inventories()
    two = _sum_vectors(row.modes.two_buffer_by_nu222 for row in rows)
    repeated = _sum_vectors(
        row.modes.repeated_port_by_nu222 for row in rows
    )
    repeated_by_boundary_ordinal = tuple(
        _sum_vectors(
            row.modes.repeated_port_by_port_and_nu222[port] for row in rows
        )
        for port in range(6)
    )
    _require(_sum_vectors(repeated_by_boundary_ordinal) == repeated,
             "physical repeated-port rows do not conserve their aggregate")
    _require(repeated_by_boundary_ordinal
             == EXPECTED_H8_REPEATED_BY_BOUNDARY_ORDINAL,
             "all-root physical repeated-port marginals changed")
    two_buffer_by_special_profile = tuple(
        sum(
            row.special_profiles.two_buffer_by_zero_profile_multiset[index]
            for row in rows
        )
        for index in range(len(TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS))
    )
    repeated_by_boundary_ordinal_and_special_profile = tuple(
        tuple(
            sum(
                row.special_profiles
                .repeated_port_by_port_and_triple_profile_multiset[port][index]
                for row in rows
            )
            for index in range(
                len(REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS)
            )
        )
        for port in range(6)
    )
    _require(
        sum(two_buffer_by_special_profile) == sum(two)
        and all(
            sum(profile_row) == sum(nu222_row)
            for profile_row, nu222_row in zip(
                repeated_by_boundary_ordinal_and_special_profile,
                repeated_by_boundary_ordinal,
            )
        ),
        "all-root selected-profile marginals do not conserve mode totals",
    )
    projected = _sum_vectors(row.spectrum_quotient_by_nu222 for row in rows)
    _require(tuple(left + right for left, right in zip(two, repeated))
             == projected,
             "all-root h=8 mode aggregates do not conserve the spectrum")
    digest = stable_digest({
        "schema": "plan10_separated_h8_projection_v2_physical_ports",
        "rows": [row.to_data() for row in rows],
    })
    special_profile_digest = stable_digest({
        "schema": "plan10_h8_special_profile_marginals_v1",
        "rows": [row.special_profile_data() for row in rows],
    })
    _require(
        special_profile_digest == EXPECTED_H8_SPECIAL_PROFILE_SHA256
        and two_buffer_by_special_profile
        == EXPECTED_H8_TWO_BUFFER_BY_SPECIAL_PROFILE
        and repeated_by_boundary_ordinal_and_special_profile
        == EXPECTED_H8_REPEATED_BY_BOUNDARY_AND_SPECIAL_PROFILE,
        "all-root h=8 selected-role profile marginals changed",
    )
    controls = {
        ordinal: (
            rows[ordinal].modes.two_buffer_by_nu222,
            rows[ordinal].modes.repeated_port_by_port_and_nu222,
        )
        for ordinal in (0, 300, 7_632)
    }
    if EXPECTED_H8_INVENTORY_SHA256:
        _require(digest == EXPECTED_H8_INVENTORY_SHA256,
                 "all-root h=8 inventory digest changed")
        _require({
            "two_buffer_by_nu222": two,
            "repeated_port_by_nu222": repeated,
            "projected_h8_by_nu222": projected,
        } == dict(EXPECTED_H8_AGGREGATES),
                 "all-root h=8 aggregate populations changed")
        _require(controls == dict(EXPECTED_H8_CONTROL_ROWS),
                 "h=8 frozen root controls changed")
    _require(H8_FULL_MASK_SOLVER_LAUNCHED is False,
             "Plan 10 must not launch an h=8 full-mask solver")
    return {
        "kind": "plan10_separated_h8_projection_v2_physical_ports",
        "root_count": len(rows),
        "spectrum_type_count_used": len({
            spectrum.canonical_signature
            for spectrum in all_root_port_spectra()
        }),
        "two_buffer_by_nu222": list(two),
        "repeated_port_by_nu222": list(repeated),
        "repeated_port_by_boundary_ordinal_and_nu222": [
            list(row) for row in repeated_by_boundary_ordinal
        ],
        "special_profiles": list(SPECIAL_PROFILES),
        "two_buffer_zero_profile_compositions": [
            list(row) for row in TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS
        ],
        "two_buffer_by_zero_profile_multiset": list(
            two_buffer_by_special_profile
        ),
        "repeated_port_triple_profile_compositions": [
            list(row)
            for row in REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS
        ],
        "repeated_port_by_boundary_ordinal_and_triple_profile_multiset": [
            list(row)
            for row in repeated_by_boundary_ordinal_and_special_profile
        ],
        "projected_h8_by_nu222": list(projected),
        "mode_population": {
            "two_buffer": sum(two),
            "repeated_port": sum(repeated),
        },
        "root_rows_sha256": digest,
        "special_profile_rows_sha256": special_profile_digest,
        "control_rows": {
            ordinal: {
                "boundary_cells": list(rows[ordinal].boundary_cells),
                "two_buffer_by_nu222": list(values[0]),
                "repeated_port_by_boundary_cell_and_nu222": [
                    [cell, list(row)] for cell, row in zip(
                        rows[ordinal].boundary_cells, values[1],
                    )
                ],
                "repeated_port_by_nu222": list(
                    rows[ordinal].modes.repeated_port_by_nu222
                ),
                "repeated_port_rows_sha256": (
                    rows[ordinal].repeated_port_rows_sha256
                ),
                "special_profile_marginals": (
                    rows[ordinal].special_profiles.to_data(
                        rows[ordinal].boundary_cells
                    )
                ),
                "special_profile_rows_sha256": (
                    rows[ordinal].special_profile_rows_sha256
                ),
            }
            for ordinal, values in controls.items()
        },
        "capacity_sidecar": capacity_sidecar_report(),
        "distinct_goal_rule": "one projected choice per sorted goal row",
        "repeated_port_rule": (
            "unordered three-goal selection; no distinguished base term"
        ),
        "flexible_factor_removed": FLEXIBLE_FACTOR_H8,
        "h8_full_mask_solver_launched": H8_FULL_MASK_SOLVER_LAUNCHED,
    }


__all__ = [
    "CAPACITY_CENSUS_RAW_ROOT_COUNT", "CAPACITY_CENSUS_REQUIRED_CEILING",
    "CAPACITY_CENSUS_SCHEMA", "CAPACITY_COVERAGE_KINDS",
    "EXPECTED_H8_AGGREGATES", "EXPECTED_H8_CONTROL_ROWS",
    "EXPECTED_H8_INVENTORY_SHA256",
    "EXPECTED_H8_REPEATED_BY_BOUNDARY_AND_SPECIAL_PROFILE",
    "EXPECTED_H8_REPEATED_BY_BOUNDARY_ORDINAL",
    "EXPECTED_H8_SPECIAL_PROFILE_SHA256",
    "EXPECTED_H8_TWO_BUFFER_BY_SPECIAL_PROFILE",
    "FINAL_FIVE_FLEXIBLE_WEIGHTS",
    "FLEXIBLE_FACTOR_H8", "H8_FULL_MASK_SOLVER_LAUNCHED",
    "H8ModeCounts", "H8ProjectionError", "H8RootInventory",
    "H8SpecialProfileMarginals",
    "REPEATED_PORT_SPECIAL_PROFILE_COMPOSITIONS", "SPECIAL_PROFILES",
    "REPEATED_PORT_CAPACITY_BOUNDS", "TWO_BUFFER_CAPACITY_BOUNDS",
    "TWO_BUFFER_SPECIAL_PROFILE_COMPOSITIONS",
    "CapacityBound", "CapacityCensusProvenance",
    "all_root_h8_inventories", "capacity_bounds",
    "capacity_sidecar_report", "h8_projection_report",
    "independent_direct_mode_counts", "root_h8_inventory",
]
