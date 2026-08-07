#!/usr/bin/env python3
"""
laderman_link.py -- historical U3 / Laderman support-overlap experiment.

The publishable test of the frame: read the compression 27 -> 23 as link
simplification on the n=3 torus layer (genus ceil((n-2)^2/4) = 1 for n=3).

HONEST STATUS (this file). The Laderman-23 INSTANTIATION remains [Open]: it
needs the explicit published 23-product decomposition [Lit] (three supports
per product, support <= 4). That transcription is not supplied by this file.
This file also reports a bounded coordinate-descent experiment from
three deterministic rank-26-minus-3 starts.  It scans all size-<=4 rank-1 forms
for each one-coordinate refit, but it does not cover all 969 possible deletion
triples and does not prove multi-step path unreachability.

What this historical chart script checks exactly:
  (1) the n=3 support-Gram package (L/det/SNF/W/face-graph/tight-cover/conservation)
      generalised to 729-dim, verified on the naïve-27 disjoint-support baseline;
  (2) genus correction: genus(K_{n,n}) = ceil((n-2)^2/4); n=4 is a TORUS, not
      genus 3 (genus 3 first at n=5); skein ambitions at n=3 AND n=4 on T^2;
  (3) a VERIFIED rank-26 n=3 algorithm (block construction: Strassen on the
      <2,2,2> corner + naive fringe), with the full support package -- the
      first NON-naive n=3 instance the framework runs on;
  (4) an n=3 coordinate-descent experiment: three explicitly reported fringe
      deletion triples stall at coordinate-wise fixed points at error 3.

The Laderman-23 face graph -- the plan's discriminating measurement (sec.7
Step 8 / sec.8 gate) -- stays [Open] and is gated on
the literal transcription. The block-26 instance is structured BY CONSTRUCTION
(it embeds Strassen), so it does not settle the gate; it demonstrates the
machinery and records the obstruction honestly.

Conventions match gadget_universe.build_universe exactly: pos(a,b,c) =
(i_a*n+j_a)*(n*n)^2 + (i_b*n+j_b)*(n*n) + (i_c*n+j_c), a=(i,j) over A-entries,
b=(j,k) over B-entries, c=(i,k) over C-entries; goal <n,n,n> =
sum_{i,j,k} e_{(i,j)} otimes e_{(j,k)} otimes e_{(i,k)}.
"""
import itertools, random, time
from math import ceil, comb, gcd
from gadget_universe import build_universe, pop
from verification import require

n = 3
N2 = n * n
gadgets_u, masks_u, goal, naive, *_ = build_universe(n, cap=2)   # for `pos` convention


def pos(a, b, c):
    """Same indexing as build_universe: a,b,c are (i,j) tuples; per-side i*n+j."""
    ia, ib, ic = a[0] * n + a[1], b[0] * n + b[1], c[0] * n + c[1]
    return ia * N2 * N2 + ib * N2 + ic


def ent(x):
    return (x // n, x % n)


def build_mask(SA, SB, SC):
    """GF(2) mask of the rank-1 tensor (A-form)(B-form)(C-form) with supports
    SA subset of A-entries {(i,j)}, SB subset of B-entries {(j,k)},
    SC subset of C-entries {(i,k)}."""
    m = 0
    for a in SA:
        for b in SB:
            for c in SC:
                m ^= 1 << pos(a, b, c)
    return m


# ----------------------------------------------------------- exact linear alg
def det_bareiss(M):
    A = [row[:] for row in M]; sz = len(A); sign = 1; prev = 1
    for k in range(sz - 1):
        if A[k][k] == 0:
            p = next((r for r in range(k + 1, sz) if A[r][k]), None)
            if p is None:
                return 0
            A[k], A[p] = A[p], A[k]; sign = -sign
        for i in range(k + 1, sz):
            for j in range(k + 1, sz):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sign * A[sz - 1][sz - 1]


def minors_gcd_fast(M, k, cap=200000):
    sz = len(M); g = 0; tried = 0
    for rows in itertools.combinations(range(sz), k):
        for cols in itertools.combinations(range(sz), k):
            g = gcd(g, det_bareiss([[M[i][j] for j in cols] for i in rows]))
            tried += 1
            if g == 1 or tried > cap:
                return g
    return g


def elem_divisors(M, cap=200000):
    # Invariant factors e_k = D_k / D_{k-1}, D_k = gcd of all k-minors. The D_k
    # form a divisibility chain (D_k | D_{k+1}), so D_k == 1 gives NO information
    # about D_{k+1} -- do NOT early-break on D_k == 1 (a latent bug in the prior
    # draft; it coincidentally held for L = I_27 but miscalculates the Strassen
    # corner, whose SNF is (1,1,1,1,3,15,420) with det 18900).
    sz = len(M); prev, out = 1, []
    for k in range(1, sz + 1):
        d = minors_gcd_fast(M, k, cap)
        out.append(d // prev if d else 0)
        prev = d if d else prev
    return out


def gf2_rank(rows):
    basis = {}
    for v in rows:
        x = v
        while x:
            hb = x.bit_length() - 1
            if hb in basis:
                x ^= basis[hb]
            else:
                basis[hb] = x; break
    return len(basis)


# ----------------------------------------------------------- support-Gram package
def linking_matrix(masks_alg):
    r = len(masks_alg)
    return [[pop(masks_alg[a] & masks_alg[b]) for b in range(r)] for a in range(r)]


def analyse_algorithm(name, masks_alg, verbose=True):
    """Support-chart package for a list of GF(2) masks:
       Gram matrix L, det/SNF (for small r), internal weight W, face graph,
       tight-cover, and the sec.4 conservation law W = sum_cells C(k_c,2) >= (sum|m|-|Phi|)/2."""
    r = len(masks_alg)
    L = linking_matrix(masks_alg)
    W = sum(L[a][b] for a in range(r) for b in range(a + 1, r))
    cover = {}
    for m in masks_alg:
        w = m
        while w:
            lsb = w & -w; p = lsb.bit_length() - 1; w ^= lsb
            cover[p] = cover.get(p, 0) + 1
    sumCk2 = sum(comb(k, 2) for k in cover.values())
    sumsizes = sum(pop(m) for m in masks_alg)
    phi = pop(goal)
    rhs = (sumsizes - phi) / 2
    tight = all(k <= 2 for k in cover.values())
    edges = sum(1 for a in range(r) for b in range(a + 1, r) if L[a][b])
    if verbose:
        print(f"  {name}: r={r} gadgets; sum|m|={sumsizes}; |Phi|={phi}; W={W}.")
        print(f"    sum_cells C(k,2) = {sumCk2}  == W: {sumCk2 == W}  "
              f"(conservation identity); RHS (sum|m|-|Phi|)/2 = {rhs:.1f}; "
              f"W >= RHS: {W >= rhs};  equality (TIGHT): {W == rhs}.")
        print(f"    tight-cover (no cell >=3x): {tight}.")
        print(f"    face graph: {edges} shared-face edges over {r} gadgets "
              f"(mean degree {2*edges/r:.2f}).")
        if r <= 12:
            det = det_bareiss(L)
            ed = elem_divisors(L)
            gf2 = gf2_rank([sum((L[i][j] & 1) << j for j in range(r)) for i in range(r)])
            print(f"    det L = {det};  elementary divisors = {ed};  "
                  f"GF(2)-rank mod 2 = {gf2}/{r}.")
    return dict(r=r, W=W, tight=tight, sumCk2=sumCk2, edges=edges,
                cover=cover, conservation_ok=(sumCk2 == W), L=L)


# ===========================================================================
print("=" * 74)
print("STEP 8 -- U3 / LADERMAN SUPPORT-OVERLAP CHART (tensor dim 729)")
print("=" * 74)
print(f"goal <3,3,3>: weight {pop(goal)}; literature bounds are not reverified here.")
print(f"layer K_{{3,3}} genus = ceil((3-2)^2/4) = {ceil((n-2)**2/4)} (TORUS); "
      f"3 hexagonal faces (V-E+F = 6-9+3 = 0).\n")

# ---- (2) genus correction (plan sec.2 table) ----
print("--- (2) genus formula fixture (literature formula; arithmetic check only) ---")
for nn in range(2, 7):
    g = ceil((nn - 2) ** 2 / 4)
    surf = {0: "S^2", 1: "T^2 (torus)", 3: "genus-3", 4: "genus-4"}[g]
    print(f"  n={nn}: layer genus {g} ({surf})")
print("  -> n=4 is a TORUS (genus 1), NOT genus 3; genus 3 first occurs at n=5.")
print("     skein-algebra ambitions at n=3 AND n=4 both live on T^2.\n")

# ---- (1) naive-27 sanity (framework verification) ----
print("--- (1) naive-27 support-chart fixture ---")
naive_masks = [build_mask({(i, j)}, {(j, k)}, {(i, k)})
               for i in range(n) for j in range(n) for k in range(n)]
require(len(naive_masks) == 27, "naive n=3 fixture must have 27 terms")
xor = 0
for m in naive_masks:
    xor ^= m
require(xor == goal, "naive-27 does not equal the GF(2) target")
print(f"  GF(2) XOR of 27 naive singletons == goal: {xor == goal}  (729-dim).")
naive_report = analyse_algorithm("naive 27", naive_masks)
require(naive_report["W"] == 0 and naive_report["tight"]
        and naive_report["conservation_ok"],
        "naive-27 support diagnostics changed")
require(naive_report["L"] == [[int(i == j) for j in range(27)] for i in range(27)],
        "naive-27 support Gram matrix is not the identity")
print(f"  -> naïve representative: L = I_27, W=0, tight, conservation identity holds.")
print(f"     (no shared faces; every product cell covered exactly once.)\n")

# ===========================================================================
# (3) VERIFIED RANK-26 n=3 ALGORITHM: block construction.
#   <3,3,3> split as i,j,k in {0,1} (the <2,2,2> corner) + the fringe (some
#   index = 2). The corner is 2x2x2 matrix mult -> STRASSEN (7 gadgets, rank 7,
#   transplanted verbatim from the n=2 decomposition); the 19 fringe goal cells
#   are done as singletons. Rank 7 + 19 = 26 < 27 (naive). GF(2)-verified.
# ===========================================================================
print("=" * 74)
print("(3) VERIFIED RANK-26 n=3 ALGORITHM  (Strassen <2,2,2> corner + naive fringe)")
print("=" * 74)
corner = [(i, j) for i in (0, 1) for j in (0, 1)]   # corner[0]=(0,0),..,corner[3]=(1,1)


def cform(idxset):
    return frozenset(corner[t] for t in idxset)


# Strassen support patterns (indices into the 4 corner entries), matching
# hub_composition.STRASSEN transplanted to the n=3 corner.
STRASSEN_CORNER = [
    ({0, 3}, {0, 3}, {0, 3}),   # M1 = (a00+a11)(b00+b11)(c00+c11)
    ({2, 3}, {0},    {2, 3}),   # M2
    ({0},    {1, 3}, {1, 3}),   # M3
    ({3},    {2, 0}, {0, 2}),   # M4
    ({0, 1}, {3},    {0, 1}),   # M5
    ({2, 0}, {0, 1}, {3}),      # M6
    ({1, 3}, {2, 3}, {0}),      # M7
]
corner_masks = [build_mask(cform(sa), cform(sb), cform(sc))
                for (sa, sb, sc) in STRASSEN_CORNER]
# verify the corner alone computes the 8 corner goal cells
corner_goal = 0
for i in (0, 1):
    for j in (0, 1):
        for k in (0, 1):
            corner_goal ^= build_mask({(i, j)}, {(j, k)}, {(i, k)})
cxor = 0
for m in corner_masks:
    cxor ^= m
require(cxor == corner_goal, "Strassen corner does not equal its GF(2) target")
print(f"  Strassen corner (7 gadgets): GF(2) XOR == 8 corner goal cells: "
      f"{cxor == corner_goal}  [transplants n=2 Strassen verbatim]")

fringe_masks = []
for i in range(n):
    for j in range(n):
        for k in range(n):
            if i in (0, 1) and j in (0, 1) and k in (0, 1):
                continue                      # corner cell (handled by Strassen)
            fringe_masks.append(build_mask({(i, j)}, {(j, k)}, {(i, k)}))
block26 = corner_masks + fringe_masks
xor = 0
for m in block26:
    xor ^= m
require(len(fringe_masks) == 19 and len(block26) == 26,
        "block fixture has the wrong term count")
require(xor == goal, "block-26 does not equal the GF(2) target")
print(f"  block-26 (7 corner + {len(fringe_masks)} fringe singletons): "
      f"GF(2) XOR == <3,3,3> goal: {xor == goal}   slots = {len(block26)} (< 27 naïve)")

print("\n  support-Gram package on block-26:")
res = analyse_algorithm("block-26", block26)
L26 = res["L"]
# the fringe singletons share no cell with anything -> L is block-diagonal:
# (7x7 Strassen corner) ⊕ I_19. Confirm and report the corner block invariants.
iso = [a for a in range(26) if not any(L26[a][b] for b in range(26) if b != a)]
clus = [a for a in range(26) if a not in iso]
Lcorner = [[L26[a][b] for b in clus] for a in clus]
det_c = det_bareiss(Lcorner)
ed_c = elem_divisors(Lcorner)
gf2_c = gf2_rank([sum((Lcorner[i][j] & 1) << j for j in range(len(clus)))
                  for i in range(len(clus))])
require(res["W"] == 12 and res["tight"] and res["conservation_ok"],
        "block-26 support diagnostics changed")
require(len(clus) == 7 and len(iso) == 19,
        "block-26 support Gram block structure changed")
require(det_c == 18900 and ed_c == [1, 1, 1, 1, 3, 15, 420] and gf2_c == 6,
        "embedded Strassen support-Gram fixture changed")
print(f"  block structure: {len(clus)}-gadget Strassen-corner cluster + "
      f"{len(iso)} isolated fringe singletons (L block-diagonal) [checked].")
print(f"  corner cluster L = the n=2 Strassen support-Gram matrix (embedded in 729-dim):")
print(f"    det = {det_c};  elementary divisors = {ed_c};  "
      f"GF(2)-rank mod 2 = {gf2_c}/{len(clus)}.")
print(f"  -> det(L(block-26)) = det(L_corner) * 1^19 = {det_c}  (the n=2 Strassen")
print(f"     determinant 18900, inherited VERBATIM); the n=2 W_7 face-sharing wheel")
print(f"     is literally present in the corner. block-26 is TIGHT-cover and")
print(f"     satisfies the sec.4 conservation identity (W=12=(sum|m|-|Phi|)/2).")
print(f"  -> BUT this structure is built in (the corner IS Strassen): block-26 does")
print(f"     NOT test the plan's gate. The irreducible Laderman-23 face graph is the")
print(f"     discriminating measurement, and it is [Open] (needs the literal forms).")
print()

# ===========================================================================
# (4) BOUNDED n=3 COORDINATE-DESCENT EXPERIMENT.
#   The natural local move at n=3 = refit ONE gadget to the optimal rank-1 form
#   (minimising |mask xor target| over ALL supports of size <= 4 -- the Laderman
#   cap). Three deterministic choices of deleted fringe singletons are tested.
#   This is not an exhaustive statement about all C(19,3)=969 choices or about
#   paths containing neutral/uphill steps.
# ===========================================================================
print("=" * 74)
print("(4) n=3 BOUNDED COORDINATE-DESCENT EXPERIMENT (3 of 969 deletions)")
print("=" * 74)
COORDS = list(range(9))
SUBS = [s for sz in range(1, 5) for s in itertools.combinations(COORDS, sz)]   # 255/side
SUBS_bits = [sum(1 << c for c in s) for s in SUBS]
print(f"  local move: refit one gadget to the rank-1 form (size<=4 per side) that")
print(f"  minimises |mask xor target|, over all {len(SUBS)}^3 = {len(SUBS)**3} forms. "
      f"(support<=4 = the Laderman cap [Lit].)")


def target_ab(target):
    """T[a][b] = 9-bit c-mask of target cells (a,b,*)."""
    T = [[0] * 9 for _ in range(9)]
    w = target
    while w:
        lsb = w & -w; p = lsb.bit_length() - 1; w ^= lsb
        ic = p % 9; ib = (p // 9) % 9; ia = p // 81
        T[ia][ib] |= 1 << ic
    return T


def best_fit(T):
    """Optimal rank-1 fit to target T[a][b]=c-mask: maximise 2*pop(box&T)-|box|.
    Returns (frozenset SA, frozenset SB, frozenset SC, score)."""
    best_score = -10 ** 9; best = None
    for sci, SC in enumerate(SUBS):
        sz = len(SC); SCb = SUBS_bits[sci]
        M = [[pop(T[a][b] & SCb) for b in range(9)] for a in range(9)]
        for SA in SUBS:
            sa = len(SA)
            colsum = [0] * 9
            for a in SA:
                Ma = M[a]
                for b in range(9):
                    colsum[b] += Ma[b]
            order = sorted(range(9), key=lambda b: -colsum[b])
            run = 0
            for sb in range(1, 5):
                run += colsum[order[sb - 1]]
                if run <= 0:
                    break
                score = 2 * run - sz * sa * sb
                if score > best_score:
                    best_score = score
                    best = (frozenset(SA), frozenset(order[:sb]), frozenset(SC))
    return best, best_score


# self-check: best_fit on the full goal returns a singleton (score 1) -- no
# size<=4 box covers 2 aligned goal cells without also paying >=2 non-goal cells.
bf, sc = best_fit(target_ab(goal))
print(f"  self-check: best rank-1 fit to the full goal is a singleton (score {sc}): {bf}")

fringe_idx = list(range(7, 26))   # indices of the 19 fringe singletons in block26
DELETION_TRIPLES = ((11, 21, 24), (13, 18, 25), (11, 12, 18))
require(all(tuple(sorted(random.Random(100 + seed).sample(fringe_idx, 3))) == triple
            for seed, triple in enumerate(DELETION_TRIPLES)),
        "named deletion triples no longer match their deterministic seeds")


def descend(init_masks, sweeps, seed, t0):
    """Coordinate descent: cyclically refit each gadget to its optimal rank-1
    fit. Stops at a fixed point (no gadget changes in a full sweep)."""
    rng = random.Random(seed); r = len(init_masks); masks = init_masks[:]
    for sweep in range(sweeps):
        changed = False
        for i in rng.sample(range(r), r):
            others = 0
            for j in range(r):
                if j != i:
                    others ^= masks[j]
            (SA, SB, SC), _ = best_fit(target_ab(goal ^ others))
            nm = build_mask([ent(x) for x in SA], [ent(x) for x in SB], [ent(x) for x in SC])
            if nm != masks[i]:
                masks[i] = nm; changed = True
        T = 0
        for m in masks:
            T ^= m
        err = pop(T ^ goal)
        if (sweep < 3) or err == 0 or not changed:
            print(f"    sweep {sweep + 1}: residual error = {err}  "
                  f"(fixed point: {not changed})  t={time.monotonic()-t0:.0f}s", flush=True)
        if not changed:
            break
    T = 0
    for m in masks:
        T ^= m
    return masks, pop(T ^ goal)


def fixed_point_ok(masks):
    """Verify a genuine coordinate-wise local min: every gadget already equals
    its own optimal refit (so no single-gadget move changes the config)."""
    r = len(masks)
    for i in range(r):
        others = 0
        for j in range(r):
            if j != i:
                others ^= masks[j]
        (SA, SB, SC), _ = best_fit(target_ab(goal ^ others))
        nm = build_mask([ent(x) for x in SA], [ent(x) for x in SB], [ent(x) for x in SC])
        if nm != masks[i]:
            return False
    return True


t0 = time.monotonic()
print(f"  init: rank-26 block minus 3 fringe singletons -> 23 gadgets (target rank 23):")
stalls = 0
outcomes = []
for seed, named_drop in enumerate(DELETION_TRIPLES):
    drop = set(named_drop)
    init = [m for k, m in enumerate(block26) if k not in drop]
    require(len(init) == 23, "rank-26-minus-3 fixture must have 23 terms")
    print(f"  -- restart {seed} (drop fringe {sorted(d % 19 for d in drop)}) --")
    masks, err = descend(init, sweeps=8, seed=seed, t0=t0)
    fp = fixed_point_ok(masks)
    print(f"     final error = {err}; coordinate-wise fixed point: {fp}")
    outcomes.append((named_drop, err, fp))
    if err == 3 and fp:
        stalls += 1
require(stalls == 3 and all(err == 3 and fixed for _, err, fixed in outcomes),
        f"registered three-run outcome changed: {outcomes}")
print(f"  -> {stalls}/3 named runs stall at error 3 as a coordinate-wise fixed point [EXP chart].")
print(f"  Scope: exactly these 3 deletion triples and this coordinate-descent rule.")
print(f"  No claim is made for the other 966 triples or for multi-step paths.")
print(f"  runtime: {time.monotonic()-t0:.0f}s\n")

# ===========================================================================
print("=" * 74)
print("--- VERDICT (Step 8) ---")
print("=" * 74)
print("(1) n=3 support-Gram framework checked on naive-27: L/det/SNF/")
print("    W/face-graph/tight-cover/conservation-law all generalise to 729-dim.")
print("(2) Genus-formula arithmetic: n=4 is a TORUS (genus 1, not 3); genus 3 first")
print("    at n=5. Skein ambitions at n=3 AND n=4 both live on T^2.")
print("(3) A verified 26-slot n=3 presentation (Strassen corner + fringe): the")
print("    first non-naive n=3 fixture; support-Gram form block-diagonal (n=2 Strassen")
print("    corner, det 18900 / W_7, inherited verbatim) + 19 isolates; tight-cover;")
print("    conservation identity W=12. Structured BY CONSTRUCTION -> does not test")
print("    the plan's gate (that needs the irreducible Laderman-23).")
print("(4) Bounded n=3 experiment [Empirical chart]: for 3 named deletion triples, coordinate")
print("    descent using optimal size-<=4 one-gadget refits stalls at error 3.")
print("    This neither covers all 969 triples nor proves path unreachability.")
print("OPEN: the Laderman-23 support-overlap graph -- a chart measurement")
print("  that still needs an independently sourced literal 23-product transcription. It is")
print("  not reached by the three bounded runs above; no impossibility is inferred.")
print("  The framework is ready and auto-verifying (analyse_algorithm +")
print("  the GF(2) gate): supply the 23 (SA,SB,SC) triples and the full package runs.")
