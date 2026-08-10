# Syndrome-valid finite censuses

`syndrome_census.py` counts the affine target-syndrome coset, not ordinary
code shells or arbitrary subsets.

## Base (U_2) result

For the 1,000-column support-cap-two dictionary, the target-syndrome
coefficients through weight four are computed exactly:

[
W_0=W_1=W_2=W_3=W_4=0.
]

The identity term is checked directly. For each of the 16 target-preserving
chart symmetries, fixed-subset dynamic programming gives the corresponding
Burnside term, orbit partition, and stabilizer sum. Small toy universes check
the cycle and collision formulas against direct enumeration.

The direct weight-five/six route reaches
(inom{1000}{3}=166,167,000) triples, beyond the retained five-million
work cap. Those bounded runs are inconclusive. The independent cap-free
classification and exact chart restriction settle
(W_0=cdots=W_6=0,W_7=4); that theorem is not attributed to this capped
census.

## Product-action tower

For (k=1), the result mirrors the base calculation through weight four.
For (k=2), the dictionary has (10^6) columns and the acting wreath group
has order (16^2\cdot2=512). A flattening certificate proves the target
cannot be a sum of at most three product columns, so

[
W_0=W_1=W_2=W_3=0
]

for every group term. Higher weights and levels (k\ge3) remain open.

Run:

```bash
python syndrome_census.py
```

The program prints the exact slices and the first unresolved frontiers. Large
JSON mirrors are intentionally not stored.
