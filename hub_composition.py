#!/usr/bin/env python3
"""
hub_composition.py -- gadgets as temporary hub vertices: composition = Kronecker.

A gadget collapsed to a hub 0-cell (carrying its product value) can serve as a
vertex inside a parent gadget. Collapsing the hub ("simplification") substitutes
the child into the parent: forms multiply (Kronecker product of coefficient
vectors), multiplication count multiplies. Here:

    Strassen (x) Strassen  =  the 4x4 algorithm with 7^2 = 49 multiplications
    Strassen^3             =  the 8x8 algorithm with 7^3 = 343 multiplications.

We verify both expand EXACTLY to the goal tensors <4,4,4> and <8,8,8>, i.e. the
hub trees simplify to the naive complexes. This is the ω <= log2(7) argument,
seen as iterated distributivity balls glued face-to-face (a ball again).
"""

# Strassen, keyed by (row, col) index pairs in {1,2}^2.
STRASSEN = [
    ({(1,1):1,(2,2):1}, {(1,1):1,(2,2):1}, {(1,1):1,(2,2):1}),   # M1
    ({(2,1):1,(2,2):1}, {(1,1):1},         {(2,1):1,(2,2):-1}),  # M2
    ({(1,1):1},         {(1,2):1,(2,2):-1},{(1,2):1,(2,2):1}),   # M3
    ({(2,2):1},         {(2,1):1,(1,1):-1},{(1,1):1,(2,1):1}),   # M4
    ({(1,1):1,(1,2):1}, {(2,2):1},         {(1,1):-1,(1,2):1}),  # M5
    ({(2,1):1,(1,1):-1},{(1,1):1,(1,2):1},{(2,2):1}),            # M6
    ({(1,2):1,(2,2):-1},{(2,1):1,(2,2):1},{(1,1):1}),            # M7
]
NAIVE2 = [({(i,j):1},{(j,k):1},{(i,k):1})
          for i in (1,2) for j in (1,2) for k in (1,2)]

def goal(n):
    return {((i,j),(j,k),(i,k)): 1 for i in range(1,n+1)
                                   for j in range(1,n+1)
                                   for k in range(1,n+1)}

def tensor_of(gadgets):
    T, total = {}, 0
    for fa, fb, fc in gadgets:
        total += len(fa)*len(fb)*len(fc)
        for a, va in fa.items():
            for b, vb in fb.items():
                for c, vc in fc.items():
                    T[(a,b,c)] = T.get((a,b,c),0) + va*vb*vc
    return {k: v for k, v in T.items() if v}, total

# sanity: known base cases
t2, tot2 = tensor_of(STRASSEN)
assert t2 == goal(2), "Strassen must compute <2,2,2>"
tn, _ = tensor_of(NAIVE2)
assert tn == goal(2)
print(f"base: Strassen computes <2,2,2>  [7 gadgets, {tot2} expansion terms -> 8 naive]")

def kron_form(f_out, f_in, base):
    """hub composition: parent form f_out over blocks, child f_in inside each block."""
    g = {}
    for (r1, c1), v1 in f_out.items():
        for (r2, c2), v2 in f_in.items():
            key = (base*(r1-1)+r2, base*(c1-1)+c2)   # outer = coarse index bits
            g[key] = g.get(key, 0) + v1*v2
    return g

def compose(outer_algo, inner_algo, base):
    return [(kron_form(go[0], gi[0], base),
             kron_form(go[1], gi[1], base),
             kron_form(go[2], gi[2], base))
            for go in outer_algo for gi in inner_algo]

# depth-2: 4x4 -----------------------------------------------------------------
S2 = compose(STRASSEN, STRASSEN, base=2)
t4, tot4 = tensor_of(S2)
assert t4 == goal(4), "Strassen^2 must compute <4,4,4>"
print(f"depth 2: <4,4,4> computed by {len(S2)} gadgets = 7^2 multiplications")
print(f"         expansion has {tot4} terms; cancellations leave {len(t4)} naive products")

# depth-3: 8x8 -----------------------------------------------------------------
S3 = compose(STRASSEN, S2, base=4)
t8, tot8 = tensor_of(S3)
assert t8 == goal(8), "Strassen^3 must compute <8,8,8>"
print(f"depth 3: <8,8,8> computed by {len(S3)} gadgets = 7^3 multiplications")
print(f"         expansion has {tot8} terms; cancellations leave {len(t8)} naive products")

# one composed gadget, displayed as a hub tree ---------------------------------
ga, gb, gc = compose([STRASSEN[2]], [STRASSEN[4]], base=2)[0]   # M3 (x) M5
print()
print("example hub tree  (outer M3: A11*(B12-B22)->C12,C22; inner M5: that A11-hub")
print("is itself (A11+A12)*B22 ):")
for nm, f in (("A-part", ga), ("B-part", gb), ("C-part", gc)):
    print(f"  {nm}: " + "  ".join(f"{v:+d}*X{ij}" for ij, v in sorted(f.items())))
print(f"  one multiplication, expands to {len(ga)*len(gb)*len(gc)} naive products")
print()
print("omega bound: multiplications for 2^k x 2^k = 7^k -> omega <= log2(7) = 2.8074")
