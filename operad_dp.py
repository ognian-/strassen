#!/usr/bin/env python3
"""
operad_dp.py -- Plan 1, Step 4: operadic DP over composition trees (Tool C).

Composition already lives in an operad/PROP, verified [Comp] in
hub_composition.py: substitution of hubs into parents (Kronecker product,
MULTIPLICATIVE cost) and parallel union (direct sum, ADDITIVE cost). The natural
search use is dynamic programming over composition trees with cached optima:
for composite N = n*m, seed  rank(N) <= rank(n) * rank(m)  from cached small-n
optima. This is exactly how tensor-power algorithms are assembled and is the
operational content of the bound omega <= log2(7) [Lit, Comp].

SCOPE (plan-1.md Step 4 / Tool C; theory.md sec.6):
  * This covers the SUBSTITUTION (Kronecker) operad only -> COMPOSITE N.
  * It contributes nothing for PRIME n. For prime and arbitrary sizes the larger
    tensor-decomposition operad -- which also contains tensor RESTRICTIONS and
    DEGENERATIONS (border rank; Coppersmith-Winograd apparatus) -- is what bites,
    and those are precisely the moves that escape the Kronecker operad [Lit].
    Casting restriction/degeneration in the project's gadget language is itself
    an [Open] target. Until then Tool C is a composite-N bound/seed tool only.

What this file does (all machine-verified):
  * construct_rank(N)  -- cheapest ALGORITHMICALLY CONSTRUCTIBLE <N,N,N> via the
    Kronecker operad (+ naive fallback), memoised.
  * construct_algo(N)  -- the actual gadget list; for every composite/Strassen N
    built it is ASSERTED to expand to the goal tensor <N,N,N> (tensor_of==goal),
    so every "rank" reported here is backed by a real verified algorithm.
  * a bound/seed table for small N, each entry tagged Kronecker (composite) vs
    naive (prime -> flat search / Step-5 ISD required), with the local exponent
    log_N(rank) and the literature optimum alongside.
"""
import contextlib, io, sys
from functools import lru_cache

# hub_composition.py verifies its base cases at IMPORT time (no __main__ guard);
# capture that noise so this file's output is self-contained.
with contextlib.redirect_stdout(io.StringIO()):
    from hub_composition import STRASSEN, goal, tensor_of, compose

# ---- literature-known optima (NOT instantiated algorithmically here) --------
# These are upper bounds on the TRUE rank [Lit]; used only as a reference column.
# n=2: Hopcroft-Kerr/Winograd (optimal, == STRASSEN). n=3: Laderman (23 gadgets).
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


# ---- constructible rank DP (Kronecker substitution operad + naive) -----------
# We can actually BUILD and VERIFY these algorithms (compose from the STRASSEN
# base; naive singleton base for any n). cost = gadget count = multiplicative
# complexity; compose multiplies counts, so rank multiplies under Kronecker.

@lru_cache(maxsize=None)
def construct_rank(N):
    """(cost, source, factor) for the cheapest constructible <N,N,N>.
    source in {'strassen' (N==2 base), 'kronecker', 'naive'}; factor=(n,m) or None.
    Picks Kronecker only when it strictly beats naive."""
    if N == 2:
        return (7, 'strassen', None)
    best = None
    for m in range(2, N):
        if N % m:
            continue
        n = N // m
        cn, _, _ = construct_rank(n)
        cm, _, _ = construct_rank(m)
        c = cn * cm
        if best is None or c < best[0]:
            best = (c, 'kronecker', (n, m))
    naive = (N ** 3, 'naive', None)
    return best if (best is not None and best[0] < naive[0]) else naive


@lru_cache(maxsize=None)
def construct_algo(N):
    """Build the gadget list achieving construct_rank(N)."""
    cost, src, fac = construct_rank(N)
    if src == 'strassen':
        return [tuple(d) for d in STRASSEN]
    if src == 'naive':
        return naive_algo(N)
    n, m = fac
    return compose(construct_algo(n), construct_algo(m), base=m)


# ---- verification: every built composite algorithm computes <N,N,N> ---------
def verify(N):
    """Build algo(N), assert it expands exactly to goal(N); return (#gadgets, ok)."""
    algo = construct_algo(N)
    T, _ = tensor_of(algo)
    return len(algo), T == goal(N)


print("=" * 76)
print("STEP 4: operadic DP over composition trees (Tool C) -- Kronecker, composite N")
print("=" * 76)
print("composition = Kronecker product of forms; multiplicative cost MULTIPLIES.")
print("rank(N) <= rank(n)*rank(m) for N = n*m. Base: <2,2,2>=STRASSEN (rank 7).\n")

# ---- bound/seed table --------------------------------------------------------
import math

N_VERIFY = 16                 # full tensor verification up to here (Strassen^4)
N_TABLE = 32                  # rank numbers reported (no tensor build) up to here

print(f"{'N':>3} {'prime':>5} {'rank':>7} {'source':>10} {'factor':>8} "
      f"{'naive N^3':>10} {'local w':>8} {'Lit ub':>7} {'verified':>9}")
print("-" * 76)
for N in range(2, N_TABLE + 1):
    cost, src, fac = construct_rank(N)
    local_w = math.log(cost) / math.log(N) if N > 1 else float('nan')
    lit = RANK_LIT.get(N, "-")
    prime = is_prime(N)
    if N <= N_VERIFY:
        ng, ok = verify(N)
        vstr = f"{ng}g,ok" if ok else f"{ng}g,FAIL"
    else:
        vstr = "(nb)"        # numbers only, not built
    facstr = f"{fac[0]}x{fac[1]}" if fac else "-"
    print(f"{N:>3} {'Y' if prime else 'n':>5} {cost:>7} {src:>10} {facstr:>8} "
          f"{N**3:>10} {local_w:>8.4f} {str(lit):>7} {vstr:>9}")

print("-" * 76)
print("legend: source = how the constructible optimum is reached (strassen base,")
print("  kronecker n*m, or naive); local w = log_N(rank); verified = built + asserted")
print("  to expand to <N,N,N>; (nb) = numbers-only (tensor not built for N>16).\n")

# ---- explicit verification log for the composite/Strassen entries ------------
print("--- verification log (composite & Strassen N built and checked) ---")
for N in range(2, N_VERIFY + 1):
    cost, src, fac = construct_rank(N)
    if src == 'naive' and N != 2:
        continue
    ng, ok = verify(N)
    tag = "OK" if ok else "FAIL"
    note = ""
    if src == 'kronecker':
        note = f"  = <{fac[0]},{fac[0]},{fac[0]}> o <{fac[1]},{fac[1]},{fac[1]}> " \
               f"({construct_rank(fac[0])[0]}*{construct_rank(fac[1])[0]})"
    elif src == 'strassen':
        note = "  = STRASSEN base [Lit, optimal]"
    print(f"  <{N},{N},{N}>: rank {cost} ({ng} gadgets)  source={src}  [{tag}]{note}")
    assert ok, f"constructed algorithm for N={N} does NOT compute <{N},{N},{N}>!"

print("-> every composite/Strassen entry is a verified real algorithm (tensor_of==goal).")

# ---- scope notes -------------------------------------------------------------
print("\n--- SCOPE (plan-1.md Step 4) ---")
primes = [N for N in range(2, N_TABLE + 1) if is_prime(N)]
print(f"PRIME N in range: {primes}")
print("  For prime n the Kronecker operad gives NOTHING beyond naive (no nontrivial")
print("  factoring); the only constructible algorithm here is naive (rank n^3).")
print("  Real improvement for prime n needs the larger tensor-decomposition operad")
print("  (restriction + degeneration / border rank; Coppersmith-Winograd) [Lit],")
print("  whose gadget-language formulation is [Open]. Flat search for prime n is")
print("  the Step-5 ISD decoder's job (syndrome decoding of S = ker eps).")
print("\nCOMPOSITE N: the DP yields a concrete bound/seed. Best local exponents")
best = min((math.log(construct_rank(N)[0]) / math.log(N), N, construct_rank(N)[0])
           for N in range(2, N_TABLE + 1) if construct_rank(N)[1] != 'naive')
print(f"  reachable here: log_N(rank) = {best[0]:.4f} at N={best[1]} "
      f"(rank {best[2]}) -- the Strassen-tower value log2(7)=2.8074 recurs at every")
print("  power of 2 (7, 49, 343, 2401, ...), reproducing omega <= log2(7) [Comp, Lit].")

print("\n--- VERDICT ---")
print("Tool C is a composite-N bound/seed generator: it memoises small-n optima and")
print("multiplies them under Kronecker composition (verified). It is NOT a search for")
print("prime n, and it does not capture restriction/degeneration. Combined with Tools")
print("A/B (move graph + basis) and Step-5 ISD, it seeds composite instances; prime")
print("instances must be attacked by decoding + (eventually) the larger operad.")
