# Exact-Q virtual wiring diagrams

`wiring_diagram.py` constructs a presentation-relative virtual wiring object
for a bounded exact rational matrix-multiplication presentation. It does not
construct a presentation-independent knot or link invariant.

Each nonzero Brent slot becomes one strand and one fatgraph vertex. The slot's
rank-one term is expanded into exact tensor coordinates. A shared face is
admitted only when two distinct slots contain the same full coordinate with
opposite rational coefficients. Sharing a single factor coordinate is not
enough. Equal positive and negative occurrences are paired canonically without
reuse; collective cancellations of unequal magnitudes lie outside this
pairwise model.

Each admitted face produces one four-valent virtual crossing in the
orientation double cover. The coefficient signs determine its sheets and
incidence signs. Tensor-coordinate order, neighboring slot, and edge ID
determine the rotation system; the PD export uses contiguous arc labels and
each closed arc occurs exactly twice.

The executable accepts at most 64 slots and exact input coefficients with
numerator and denominator bit length at most 256. Its verifier reconstructs
the object from the source presentation and checks coordinate bounds,
normalized opposite coefficients, the slot/strand bijection, rotations,
crossings, and PD incidences.

The naive (2\times2) presentation has eight strands and no crossings.
Strassen's presentation has seven strands and twelve pairwise cancelling
faces, hence twelve virtual crossings. The constructor has been exercised on
128 deterministic Strassen-derived presentations; this bounded experiment
does not prove totality or a Reidemeister correspondence.

Run:

```bash
python wiring_diagram.py
```
