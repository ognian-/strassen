#!/usr/bin/env python3
"""
mixing_bound.py -- Step 10 (plan-2.md): spectral and stationary-rarity probes.

Plan sec.5/(5): ergodic theory is "obstruction theory for SEARCH, not
classification." The short-syzygy random walk on the finite abelian group
F_2^|U| (step set = the 34 500 wt-3/4 syzygies) is a Markov chain; Diaconis
theory says its eigenvalues are CHARACTER AVERAGES over the step set. This
script computes exact weight-1 modes, sampled modes, and a stationary-measure
bound. The latter has a Kac recurrence interpretation, not an arbitrary-start
first-hitting interpretation.

The walk: state x in F_2^N (N=1000); step = XOR a uniform short syzygy.
It preserves the syndrome eps(x) (steps are syzygies), so it decomposes into
the 2^64 cosets of S=ker(eps); on the goal coset C it is ergodic (steps span S,
dim 936). Characters chi_a(x)=(-1)^{pop(a&x)} have eigenvalue
        lambda_a = (1/M) sum_{s in steps} (-1)^{pop(a & s)},   M = |steps| = 34500.

KEY REFRAME: weight-1 characters give an upper bound on the spectral gap and
therefore a lower bound on relaxation time; sampled characters do not prove a
matching mixing bound. Independently, low-weight states have extremely small
stationary measure. Kac's formula then bounds their mean recurrence interval
when conditioned on a stationary visit. It does not bound first hitting from
the naive state, an arbitrary state, or an unconditioned stationary start.
"""
import itertools, math, random, time
from gadget_universe import build_universe, pop, load_syzygies, syzygy_toggle_vectors
from gadget_universe import gf2_rank

gadgets, masks, goal, naive, *_ = build_universe(2, cap=2)
N = len(masks)
R = 64  # tensor dim
syz = load_syzygies("u2_syzygies_w4.json")
steps = syzygy_toggle_vectors(syz.get(3, [])) + syzygy_toggle_vectors(syz.get(4, []))
M = len(steps)
naive_mask = sum(1 << g for g in naive)
print("=" * 74)
print("STEP 10 -- MIXING OBSTRUCTION for the short-syzygy random walk")
print("=" * 74)
print(f"walk on F_2^{N}; step set = {M} short syzygies (wt-3/4); they span S=ker eps,")
print(f"dim S = {N - R} = 936. Preserves syndrome -> {2**64} cosets; goal coset |C|=2^936.\n")

# ----------------------------------------------------------- A. character averages
# c_g = #steps containing gadget g  ->  eigenvalue of weight-1 char e_g is
#   lambda_{e_g} = 1 - 2 c_g / M .
cg = [0] * N
for s in steps:
    w = s
    while w:
        lsb = w & -w
        cg[lsb.bit_length() - 1] += 1
        w ^= lsb
nz = [c for c in cg if c]   # gadgets that appear in >=1 step (= non-isolated)
print("--- A. SPECTRUM via character averages ---")
print(f"gadgets in >=1 step: {len(nz)}/{N};  c_g distribution: min {min(nz)}, "
      f"max {max(nz)}, mean {sum(nz)//len(nz)}.")
lam1 = [1 - 2 * c / M for c in cg]   # weight-1 eigenvalues (<1 for c>0)
# second eigenvalue lower bound = max over a not in S^perp of lambda_a.
# weight-1 chars with c_g>0 are not in S^perp; their max gives a concrete lower bound.
maxlam1 = max(l for c, l in zip(cg, lam1) if c > 0)
gmax = next(g for g in range(N) if cg[g] > 0 and abs(lam1[g] - maxlam1) < 1e-12)
gap_upper = 1 - maxlam1
relaxation_lower = 1 / gap_upper
print(f"weight-1 eigenvalue lambda_{{e_g}} = 1 - 2 c_g/M; MAX = {maxlam1:.5f} "
      f"(at gadget g={gmax}, c_g={cg[gmax]})")
print(f"  -> spectral gap (1-lambda_2) <= {gap_upper:.5f};  relaxation time "
      f">= {math.floor(relaxation_lower)} steps (raw bound "
      f"{relaxation_lower:.6f}; no matching mixing-time upper bound is proved).")

# random weight-2 and random-a eigenvalues (typical |lambda| ~ 1/sqrt(M))
random.seed(1)
def lam_of(a):
    tot = 0
    for s in steps:
        tot += 1 - 2 * (pop(a & s) & 1)
    return tot / M
rand_lams = [lam_of(random.getrandbits(N)) for _ in range(400)]
mean_abs = sum(abs(x) for x in rand_lams) / len(rand_lams)
max_abs = max(abs(x) for x in rand_lams)
print(f"random-character eigenvalues (400 samples): mean|lambda| = {mean_abs:.5f} "
      f"(~1/sqrt(M)={1/math.sqrt(M):.5f}), max|lambda| = {max_abs:.5f}.")
print("  -> typical eigenvalues are tiny; the spectrum is dominated by the weight-1")
print("     modes in this sample. A full spectral maximum and mixing bound remain open.\n")

# ----------------------------------------------------------- B. stationary weight
# Build a basis of S = ker(eps): RREF the masks (64-bit) to get pivot gadget
# columns and their reduced forms; each free gadget f gives a syzygy
#   e_f  XOR  (pivot gadgets matching masks[f]'s reduction).
# Uniform S-element = XOR of a Bernoulli(1/2) subset of the kernel basis;
# uniform coset element = naive XOR (uniform S-element).
basis = {}                      # tensor-coord hb -> reduced pivot mask
row_of = {}                     # tensor-coord pivot row -> gadget column that introduced it
piv = []                        # pivot gadget columns (order of introduction)
for j in range(N):
    x = masks[j]
    while x:
        hb = x.bit_length() - 1
        if hb in basis:
            x ^= basis[hb]
        else:
            basis[hb] = x          # x is the reduced form; its high bit is hb
            row_of[hb] = j
            piv.append(j)
            break
red = basis                      # {tensor-coord hb -> reduced pivot mask}
free = [j for j in range(N) if j not in set(piv)]
kbasis = []
for f in free:
    xr = masks[f]
    contrib = 1 << f
    changed = True
    while changed:
        changed = False
        for hb in sorted(red, reverse=True):
            if (xr >> hb) & 1:
                xr ^= red[hb]
                contrib ^= 1 << row_of[hb]
                changed = True
    if xr != 0:
        raise RuntimeError("kernel construction failed")
    kbasis.append(contrib)
print(f"kernel basis of S: {len(kbasis)} vectors (dim S = {N - R}); rank check "
      f"span(steps)={gf2_rank(steps)} == dim S={N - R}.")

random.seed(2)
weights = []
for _ in range(2000):
    s = 0
    for b in kbasis:
        if random.getrandbits(1):
            s ^= b
    weights.append(pop(naive_mask ^ s))
weights.sort()
mean_w = sum(weights) / len(weights)
print(f"\n--- B. STATIONARY (uniform coset) WEIGHT distribution: 2000 samples ---")
print(f"  weight of naive xor (uniform S-element): min {weights[0]}, "
      f"median {weights[len(weights)//2]}, mean {mean_w:.1f}, max {weights[-1]}.")
print(f"  -> the uniform coset element has weight ~N/2 = {N//2}; weight-7 algorithms")
print(f"     live in the extreme LOWER tail. Probability(wt <= 15) in sample: "
      f"{sum(1 for w in weights if w <= 15)}/{len(weights)}.\n")

# ----------------------------------------------------------- C. stationary rarity / recurrence
def recurrence_log2(r):
    """Lower bound on -log2 stationary mass, hence on log2 mean recurrence.

    The coset's weight-<=r elements are a subset of all weight-<=r subsets.
    Kac's formula turns the reciprocal stationary-mass bound into a mean return
    interval when the initial state is distributed as stationarity conditioned
    on the low-weight set. It is not a general first-hitting-time bound.
    """
    cnt = sum(math.comb(N, k) for k in range(r + 1))
    return (N - R) - math.log2(cnt), cnt

print("--- C. STATIONARY RARITY / KAC RECURRENCE (rigorous) ---")
for r in (7, 15, 23):
    lg, cnt = recurrence_log2(r)
    safe_exp = math.floor(lg)
    print(f"  weight <= {r:>2}: #subsets <= {cnt:.3e};  stationary measure <= "
          f"2^-{safe_exp};  mean recurrence >= 2^{safe_exp} steps "
          f"(raw log2 reciprocal bound {lg:.6f}).")
print("  (bound: weight-<=r coset elements subset of weight-<=r subsets of N gadgets.)")
print("  -> for r=7, Kac bounds the return interval conditioned on a stationary visit.")
print("     It does not bound first hitting from the naive or an arbitrary start.")

print("\n--- VERDICT (Step 10) ---")
print(f"The weight-1 modes prove gap <= {gap_upper:.4f}, hence relaxation >=")
print(f"{math.floor(relaxation_lower)} steps (raw bound {relaxation_lower:.6f}); sampled modes do not prove a matching mixing time.")
print("Support counting proves stationary mass(weight<=7) <= 2^{-878}; Kac gives")
print("a conditioned mean recurrence interval >= 2^878. Arbitrary-start and")
print("unconditioned stationary first-hitting bounds, full TV mixing, and")
print("conductance of structured basins remain [Open].")
