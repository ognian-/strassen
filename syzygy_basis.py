#!/usr/bin/env python3
"""
syzygy_basis.py -- Plan 1, Step 3 (CORRECTED per review):

  Tool B = a GF(2) short-syzygy move-atom basis, REFRAMED.

The original Step 3.4 asked whether toggling this basis accelerates a beam.
The corrected exact statement is narrower: no weight-3/4 toggle immediately
decreases the naive solution's weight, but 24 weight-4 toggles are neutral.
The finite width-128/depth-12 beam below is an empirical calibration, not a
proof that every local/beam strategy fails.  Since the short moves span the
kernel, some (possibly uphill/neutral) sequence necessarily connects naive to
Strassen.  The basis is justified as input to decoding-style methods.

Corrections applied here: exact one-toggle profile, decoding interpretation,
and a d* ground-truth anchor for the bounded beam experiment.

Uses shared gadget_universe helpers + persisted short syzygies (u2_syzygies_w4.json).
"""
import sys
from collections import Counter
from gadget_universe import (
    build_universe, load_syzygies, syzygy_toggle_vectors, gf2_rank, pop,
)
from uniform_search import strassen_keys


# ----------------------------------------------------------------- universe
gadgets, masks, goal, naive, FA, FB, FC = build_universe(2, cap=2)
N, DIMT = len(masks), 64


class SyzygyVerificationError(RuntimeError):
    pass


def require(condition, message):
    if not condition:
        raise SyzygyVerificationError(message)


def to_named(g):
    def side(fs, L): return frozenset(f"{L}{i+1}{j+1}" for (i, j) in fs)
    fa, fb, fc = g
    return (side(fa, "A"), side(fb, "B"), side(fc, "C"))


named = [to_named(g) for g in gadgets]
n2i = {k: i for i, k in enumerate(named)}
stras_idx = [n2i[k] for k in strassen_keys()]
dstar = 0
for g in naive:
    dstar ^= 1 << g
for g in stras_idx:
    dstar ^= 1 << g        # d* = naive XOR Strassen  (weight 15)

print("=" * 74)
print("STEP 3 (corrected): GF(2) short-syzygy move-atom basis + d* anchor")
print("=" * 74)

# ----------------------------------------------------------------- basis
syz = load_syzygies("u2_syzygies_w4.json")


def validated_move_vectors(groups):
    """Validate the complete persisted move fixture before using its profile."""
    require(set(groups) == {3, 4}, f"unexpected persisted move weights: {set(groups)}")
    require(len(groups[3]) == 3000 and len(groups[4]) == 31500,
            "expected exactly 3000 weight-3 and 31500 weight-4 moves")
    vectors = []
    for declared_weight in (3, 4):
        for support in groups[declared_weight]:
            require(isinstance(support, (list, tuple)),
                    "move support must be a list or tuple")
            require(len(support) == declared_weight,
                    "move support length differs from its declared weight")
            require(len(set(support)) == declared_weight,
                    "move support contains a duplicate coordinate")
            require(all(isinstance(g, int) and 0 <= g < N for g in support),
                    "move support contains an out-of-range coordinate")
            vector = sum(1 << g for g in support)
            boundary = 0
            for g in support:
                boundary ^= masks[g]
            require(boundary == 0, "persisted move has nonzero tensor boundary")
            vectors.append((declared_weight, vector))
    require(len(vectors) == 34500, "persisted move fixture is incomplete")
    require(len({vector for _, vector in vectors}) == len(vectors),
            "persisted move fixture contains duplicates")
    return vectors


vecs = validated_move_vectors(syz)
vecs.sort(key=lambda x: x[0])                             # greedy min-weight first

basis = {}        # highbit -> echelon vector
origin = {}       # highbit -> raw toggle-bitmask (for coordinate reconstruction)
basis_wt = []     # weight of each chosen basis vector, in selection order
for w, v in vecs:
    x = v
    while x:
        hb = x.bit_length() - 1
        if hb in basis:
            x ^= basis[hb]
        else:
            basis[hb] = x
            origin[hb] = v
            basis_wt.append(w)
            break
        # note: a vector that fully reduces to 0 is dependent -> skipped
rank = len(basis)
ker_dim = N - gf2_rank([m for m in masks])
require(rank == ker_dim, f"short-move rank {rank} != kernel dimension {ker_dim}")
require(all(w == 3 for w in basis_wt), "minimum-weight basis unexpectedly uses wt-4")
print(f"persisted short syzygies: {len(vecs)} (wt-3 {len(syz.get(3, []))}, "
      f"wt-4 {len(syz.get(4, []))})")
print(f"greedy GF(2) basis rank = {rank}  (target dim ker eps = {ker_dim})  "
      f"full: {rank == ker_dim}")
print(f"basis weight distribution: {dict(Counter(basis_wt))}")
print("  -> the basis is ENTIRELY weight-3 (3000 wt-3 syzygies already over-span S);")
print("     no wt-4 vector is needed. This is the sparsest possible move-atom basis.")

# ----------------------------------------------------------------- d* anchor (#3)
# Express d* in basis coordinates: how many basis vectors XOR to d*, and does
# the reconstruction match?  This is a nontrivial acceptance test tying the basis
# to the one known deep syzygy (d*, weight 15, in span(S) but not itself short).
x = dstar
coords = 0          # bitmask over basis-vectors... track via origin XOR instead
n_basis_vecs = 0
while x:
    hb = x.bit_length() - 1
    if hb in basis:
        x ^= basis[hb]
        n_basis_vecs += 1
    else:
        break
reduces_to_zero = (x == 0)
# reconstruct by re-reducing, accumulating the XOR of raw origin vectors
y = dstar
recon = 0
while y:
    hb = y.bit_length() - 1
    if hb in basis:
        y ^= basis[hb]
        recon ^= origin[hb]
    else:
        break
print("\n--- d* ground-truth anchor (correction #3) ---")
print(f"d* = naive XOR Strassen: weight {pop(dstar)}; reduces to 0 on basis: "
      f"{reduces_to_zero}")
print(f"d* needs {n_basis_vecs} basis vectors (of {rank}) to represent")
print(f"reconstruction matches d*: {recon == dstar}  (reconstructed weight {pop(recon)})")
require(reduces_to_zero and recon == dstar, "d* basis reconstruction failed")
print("  -> the basis faithfully represents the unique deep syzygy; this is the")
print("     acceptance test the original Step 3 lacked.")

# ------------------------------------------------------- exact one-toggle profile
print("\n--- REGISTERED EXACT CHART CHECK: one-toggle profile ---")
naive_mask = sum(1 << g for g in naive)
profile = Counter()
neutral = decreasing = 0
for w, v in vecs:
    overlap = pop(v & naive_mask)
    delta = w - 2 * overlap
    profile[(w, overlap, delta)] += 1
    neutral += delta == 0
    decreasing += delta < 0
require(neutral == 24, f"expected 24 neutral toggles, got {neutral}")
require(decreasing == 0, f"found {decreasing} immediately decreasing toggles")
EXPECTED_PROFILE = Counter({
    (3, 0, 3): 2928,
    (3, 1, 1): 72,
    (4, 0, 4): 30516,
    (4, 1, 2): 960,
    (4, 2, 0): 24,
})
require(profile == EXPECTED_PROFILE,
        f"complete one-toggle profile changed: {dict(sorted(profile.items()))}")

# End-to-end negative fixture: corrupt one persisted move coordinate and run
# the same fixture validator.
bad_syz = {weight: [list(support) for support in supports]
           for weight, supports in syz.items()}
replacement = next(g for g in range(N) if g not in bad_syz[3][0])
bad_syz[3][0][0] = replacement
mutation_rejected = False
try:
    validated_move_vectors(bad_syz)
except SyzygyVerificationError:
    mutation_rejected = True
require(mutation_rejected, "corrupted persisted move was not rejected")
print(f"one-toggle (weight, naive-overlap, delta) distribution: {dict(sorted(profile.items()))}")
print("  24 weight-4 toggles are neutral; none of the 34,500 toggles decreases weight.")
print("  corrupted persisted move rejected end-to-end  [negative control ok]")
print("  This proves only a non-strict one-step local minimum, not path unreachability.")

# Optional deterministic beam probe. It has a fixed work limit (12 depths) and
# is excluded from the exact manifest because its negative outcome proves no
# theorem.
if "--experiment" in sys.argv:
    S = [v for _, v in vecs]
    W = 128
    beam = {sum(1 << g for g in naive)}
    tsel = sum(1 << g for g in stras_idx)
    best = pop(next(iter(beam)))
    hit7 = False
    for depth in range(12):
        cand = {x ^ s for x in beam for s in S}
        scored = sorted(cand, key=pop)
        beam = set(scored[:W])
        best = min(best, pop(scored[0]))
        if best == 7:
            hit7 = True
            break
    closest = min(pop(x ^ tsel) for x in beam)
    print(f"\nDeterministic beam probe (W={W}, all {len(S)} toggles, "
          f"{depth + 1} depths):")
    print(f"  reached weight 7: {hit7}   global best weight: {best}")
    print(f"  closest Hamming distance from any beam state to Strassen: {closest}")
    print("  => empirical result for this fixed work limit only; no global path claim.")
else:
    print("\nBeam experiment skipped (use --experiment); exact gate is deterministic.")

# ----------------------------------------------------------------- verdict
print("\n--- VERDICT (corrections #1, #2) ---")
print("The basis is a faithful sparse representation of S (rank 936, all wt-3, d* in")
print("span). Its marginal value over the RAW short-syzygy list is nil for TOGGLING")
print("(any spanning set works; independence is unused by a beam). Its justified use")
print("is as structure fed to DECODING-style search (syndrome / information-set")
print("decoding, see isd_decode.py). Naive has no decreasing short toggle, but has 24")
print("neutral ones; bounded beam failure is empirical and does not exclude a path.")
