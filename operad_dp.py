#!/usr/bin/env python3
"""
operad_dp.py -- Plan 1, Step 4: operadic DP over composition trees (Tool C).

Composition lives in an operad/PROP, verified [Comp] in hub_composition.py:
substitution of hubs into parents (Kronecker product, MULTIPLICATIVE cost) and
parallel union (direct sum, ADDITIVE cost). The natural search use is DP over
composition trees with cached optima: for composite N = n*m, seed
rank(N) <= rank(n)*rank(m) from cached small-n optima.

Two ranks are tracked separately (review fix #5 -- fold in known [Lit] optima):
  * bound(N)      -- best KNOWN upper bound: naive / [Lit] optimum (Laderman 23
                     for n=3) / Kronecker of bounds. This is the seed/bound Tool
                     C exists to supply; lit-seeded entries are NOT built here.
  * built_rank(N) -- cheapest ALGORITHMICALLY CONSTRUCTIBLE + verified algorithm
                     (STRASSEN base + naive); Kronecker composes BUILT factors
                     only, so a lit-only factor (n=3) falls back to its naive
                     built cost (27). Every built entry is asserted to expand to
                     the goal tensor <N,N,N>.

Net effect of the lit seed: rank(3)=23 (not 27) cascades -- 6 -> 7*23 = 161
(vs 189), 12 -> 23*49 = 1127 (vs 1323), 24 -> 23*343 = 7889 (vs 9261). Tool C now
seeds at least as well as the literature for every composite N, instead of
strictly worse for 6/12/24/....

SCOPE (plan-1.md Step 4 / Tool C; theory.md sec.6): Kronecker (substitution)
operad only -> COMPOSITE N. Contributes nothing for PRIME n beyond the cached
[Lit] optimum; the larger restriction/degeneration operad (border rank;
Coppersmith-Winograd) is what bites prime/arbitrary sizes, and casting those
moves in gadget language is [Open].
"""
import contextlib, io, math
from functools import lru_cache

# hub_composition.py verifies its base cases at IMPORT time (no __main__ guard);
# capture that noise so this file's output is self-contained.
with contextlib.redirect_stdout(io.StringIO()):
    from hub_composition import STRASSEN, goal, tensor_of, compose

# ---- literature-known optima (NOT instantiated algorithmically here) --------
# [Lit] upper bounds on the TRUE rank, used as cached seeds for the DP.
#   n=2: Hopcroft-Kerr/Winograd (optimal, == STRASSEN).
#   n=3: Laderman 1971 (23 gadgets).
RANK_LIT = {2: 7, 3: 23}


def naive_algo(n):
    """naive <n,n,n>: n^3 singleton gadgets, indices 1..n."""
    return [({(i, j): 1}, {(j, k): 1}, {(i, k): 1})
            for i in range(1, n + 1) for j in range(1, n + 1) for k in range(1, n + 1)]


def is_prime(n):
    if n < 2:
        return False
    f = 2
    while f * f <= n:
        if n % f == 0:
            return False
        f += 1
    return True


# ---- bound(N): best known upper bound (naive / [Lit] / Kronecker of bounds) --
@lru_cache(maxsize=None)
def bound(N):
    """(cost, source, factor) for the best KNOWN upper bound on rank(<N,N,N>).
    source in {'strassen' (==lit for n=2), 'lit', 'kronecker', 'naive'}."""
    if N == 2:
        return (7, 'strassen', None)
    best = (N ** 3, 'naive', None)
    if N in RANK_LIT and RANK_LIT[N] < best[0]:
        best = (RANK_LIT[N], 'lit', None)
    for m in range(2, N):
        if N % m:
            continue
        n = N // m
        c = bound(n)[0] * bound(m)[0]
        if c < best[0]:
            best = (c, 'kronecker', (n, m))
    return best


# ---- built_rank(N): cheapest BUILDABLE + verified algorithm -----------------
# STRASSEN base + naive; Kronecker composes BUILT factors. A lit-only factor
# (n=3) is NOT built here, so it contributes its naive built cost (27), making
# built_rank >= bound (equality iff no lit factor is on the optimal path).
@lru_cache(maxsize=None)
def built_rank(N):
    """(cost, source, factor) for the cheapest constructible+verifiable algorithm."""
    if N == 2:
        return (7, 'strassen', None)
    best = (N ** 3, 'naive', None)
    for m in range(2, N):
        if N % m:
            continue
        n = N // m
        c = built_rank(n)[0] * built_rank(m)[0]
        if c < best[0]:
            best = (c, 'kronecker', (n, m))
    return best


@lru_cache(maxsize=None)
def build_algo(N):
    """Build the gadget list achieving built_rank(N) (strassen / naive / kron)."""
    cost, src, fac = built_rank(N)
    if src == 'strassen':
        return [tuple(d) for d in STRASSEN]
    if src == 'naive':
        return naive_algo(N)
    n, m = fac
    return compose(build_algo(n), build_algo(m), base=m)


def verify(N):
    """Build the BUILT algorithm for N, assert it expands to goal(N)."""
    algo = build_algo(N)
    T, _ = tensor_of(algo)
    return len(algo), T == goal(N)


print("=" * 78)
print("STEP 4: operadic DP over composition trees (Tool C) -- Kronecker, composite N")
print("=" * 78)
print("Two ranks: bound(N) = best known (naive/[Lit]/Kronecker); built_rank(N) =\n"
      "cheapest BUILDABLE+verified (STRASSEN+naive; lit factor n=3 -> naive 27).\n")

N_VERIFY, N_TABLE = 16, 32

print(f"{'N':>3} {'prime':>5} {'bound':>7} {'source':>12} {'factor':>7} "
      f"{'naive':>7} {'log_N':>7} {'Lit':>4} {'built@bound':>11}")
print("-" * 78)
for N in range(2, N_TABLE + 1):
    bcost, bsrc, bfac = bound(N)
    brcost, _, _ = built_rank(N)
    lw = math.log(bcost) / math.log(N)
    lit = RANK_LIT.get(N, "-")
    at = "YES" if brcost == bcost else f"no({brcost})"
    facstr = f"{bfac[0]}x{bfac[1]}" if bfac else "-"
    print(f"{N:>3} {'Y' if is_prime(N) else 'n':>5} {bcost:>7} {bsrc:>12} {facstr:>7} "
          f"{N**3:>7} {lw:>7.4f} {str(lit):>4} {at:>11}")
print("-" * 78)
print("built@bound: YES = bound is constructible+verified here; no(X) = bound is\n"
      "  [Lit]-seeded (not built); X is the buildable fallback rank (verified).\n")

# ---- verification log (built algorithms asserted to compute <N,N,N>) --------
print("--- verification log (built algorithms; tensor_of == goal) ---")
for N in range(2, N_VERIFY + 1):
    bcost, bsrc, bfac = bound(N)
    brcost, brsrc, brfac = built_rank(N)
    ng, ok = verify(N)
    assert ok, f"built algorithm for N={N} does NOT compute <{N},{N},{N}>!"
    def tag(src, fac):
        return src if fac is None else f"{src}({fac[0]}x{fac[1]})"
    lit_note = ""
    if brcost != bcost:
        lit_note = (f"  [bound {bcost} is LIT-seeded via {tag(bsrc, bfac)}; "
                    f"buildable fallback rank {brcost} ({tag(brsrc, brfac)}) VERIFIED]")
    else:
        lit_note = f"  [bound {bcost} built+verified: {tag(brsrc, brfac)}]"
    print(f"  <{N},{N},{N}>: built rank {brcost} ({ng} gadgets, OK){lit_note}")
print("-> every built algorithm expands exactly to the goal tensor.")

# ---- lit-seed upgrade summary (review fix #5) -------------------------------
print("\n--- [Lit] seed upgrade (review fix #5): rank(3)=23 cascades ---")
upgrades = []
for N in range(2, N_TABLE + 1):
    bcost = bound(N)[0]
    brcost = built_rank(N)[0]
    if bcost < brcost:
        upgrades.append((N, bcost, brcost, brcost - bcost))
print(f"{'N':>3} {'bound(lit-seeded)':>18} {'built(no lit)':>15} {'improvement':>12}")
for N, bc, brc, d in upgrades:
    print(f"{N:>3} {bc:>18} {brc:>15} {d:>12}")
print("=> Tool C now seeds at least as well as the literature for every composite N")
print("   (was strictly worse for 6/12/24/... when rank(3)=27 was used).")

# ---- scope notes ------------------------------------------------------------
print("\n--- SCOPE (plan-1.md Step 4) ---")
primes = [N for N in range(2, N_TABLE + 1) if is_prime(N)]
print(f"PRIME N in range: {primes}")
print("  Kronecker gives nothing for prime n beyond the cached [Lit] optimum (n=3 -> 23).")
print("  Real improvement for prime n needs the larger tensor-decomposition operad")
print("  (restriction + degeneration / border rank; Coppersmith-Winograd) [Lit], whose")
print("  gadget-language formulation is [Open]. Flat search for prime n is the Step-5")
print("  ISD decoder's job (syndrome decoding of S = ker eps).")
print("\nCOMPOSITE N: best local exponents reachable (bound, incl. [Lit] seed):")
best = min((math.log(bound(N)[0]) / math.log(N), N, bound(N)[0])
           for N in range(2, N_TABLE + 1))
print(f"  log_N(rank) = {best[0]:.4f} at N={best[1]} (rank {best[2]}); the Strassen-tower")
print("  value log2(7)=2.8074 recurs at every power of 2; the Laderman seed lifts")
print("  multiples of 3 toward it (e.g. 6->2.836, 12->2.828, 24->2.823). Reproduces")
print("  omega <= log2(7) [Comp, Lit] and seeds toward it for 2^a 3^b sizes.")

print("\n--- VERDICT ---")
print("Tool C is a composite-N bound/seed generator. bound(N) now folds in [Lit]")
print("optima (Laderman 23) so it never reports worse than known; built_rank(N) is the")
print("machine-verified constructible algorithm. It is NOT a search for prime n and")
print("does not capture restriction/degeneration [Open]. Combined with Tools A/B and")
print("Step-5 ISD it seeds composite instances; prime instances need decoding + the")
print("larger operad.")
