# Studying the contexts as subjects

[Network and notation](experiments.md#1-when-an-angle-or-a-metric-restores-a-hidden-path) · [Interactive comparison](atlas.html#contexts)

Keep the same four paths. All edge weights are one except on path two, where they are $r,1/r$. The first two paths acquire the rotation $E=e^{2\mathrm i\theta}$. A and B started the experiment. C and D challenge the proposed equivalence between a new angle and a new edge weight.

## An inventory in three numbers

For any four unit phases, retain
\[
 S=\eta_1+\eta_2+\eta_3+\eta_4,\qquad X=\eta_1+\eta_2,\qquad Y=\eta_2.
\]
These numbers have operational meanings. Write $H^{(j)}$ for the $(P,Q)$ entry of the $j$th time derivative at zero, and $\delta=r+1/r-2$.

1. With $r=1,\theta=0$ read $S=H^{(2)}$.
2. With $r=1$ turn to $\theta=\pi/2$. Read $S-2X=H^{(2)}$. Alternatively the first angular derivative of $H^{(2)}$ at zero is $2\mathrm i X$.
3. At angle zero choose $r=2$. Read $H^{(3)}=-(10+\delta) S-\delta Y$ with $\delta=1/2$.

Thus a baseline and two changes made **separately** determine three summaries. The full response to every combined change has a simple rule. In the notation of the network proof, let $G$ be the Laplace transform of the two-terminal block. Then
\[
 -[G^{-1}]_{PQ}
   =\frac{S+(E-1)X}{z+2}
    +E Y\left(\frac1{z+2+\delta}-\frac1{z+2}\right).
\]
This follows by grouping the four terms in the eliminated network. The diagonal entries of $G^{-1}$ are known independently of the phases. Thus the three numbers are sufficient, and the recovery steps show they are necessary in the sense that any complete record must determine them. Paths 3 and 4 retain only their sum. We have found the exact common record **within this family**. Allowing an independent change to path 3 breaks it.

The first relevant time derivatives can be computed without Laplace inversion.
\[
 H^{(2)}=S+(E-1)X,\qquad
 H^{(3)}=-(10+\delta)H^{(2)}-\delta E Y .
\]
In particular $X$ and $Y$ have separate origins but their effects enter the same measurement. This is a way to test an inferred rule against an intervention withheld during reconstruction.

## Which contexts are interchangeable?

| Subject | Phases | $S$ | $X$ | $Y$ |
|---|---|---:|---:|---:|
| A | $(1,-1,1,-1)$ | 0 | 0 | $-1$ |
| B | $(1,\mathrm i,-1,-\mathrm i)$ | 0 | $1+\mathrm i$ | $\mathrm i$ |
| C | $(-1,1,1,-1)$ | 0 | 0 | 1 |
| D | $(-1,-1,1,1)$ | 0 | $-2$ | $-1$ |

Start with an observer given $S$. A choice of extra equipment supplies $X$, $Y$, both or neither.

* For A versus B alone either addition suffices. They are interchangeable for that decision if costs are ignored.
* For A versus C one needs $Y$. For A versus D one needs $X$.
* For the full board the angle and weight reports have directed costs one bit in each direction. The joint report identifies all four subjects. Neither of the two extra reports is a function of the other.

Now hide the **context**. A black box accepts any two of the four supplied subjects. It returns one bit saying whether its retained reports separate them. The responses are

| Hidden context | A vs B | A vs C | A vs D |
|---|---:|---:|---:|
| Baseline | 0 | 0 | 0 |
| Plus angle | 1 | 0 | 1 |
| Plus weight change | 1 | 1 | 0 |
| Plus both | 1 | 1 | 1 |

**A vs C and A vs D identify the context in two queries**, optimal since there are four possibilities. Starting with A vs B instead raises the worst-case minimum to three, because one answer leaves three candidates. The pair that started the discovery is a poor first test for identifying the rule. No one-bit query could distinguish the instrument measuring a first angular derivative from the one measuring the quarter turn here if it only reports separation and both have the baseline. They are genuinely interchangeable in this family under that test.

## A check on a new joint setting

Reserve $r=3$ and $\theta=\pi/4$ from the three calibration readings. The above rule predicts the following exact derivatives, to be compared with direct multiplication of the six-dimensional generator. The entries are predictions from the stated model, not blinded experimental data.

| Subject | $H^{(2)}$ | $H^{(3)}$ |
|---|---:|---:|
| A | $0$ | $4\mathrm i/3$ |
| B | $-2$ | $24$ |
| C | $0$ | $-4\mathrm i/3$ |
| D | $2-2\mathrm i$ | $-68/3+24\mathrm i$ |

A control challenging the common record uses the phases of A and exchanges its last two entries. This leaves $S,X,Y$ unaltered. Taking the two weights on path 3 to $2,1/2$ instead of changing path 2 separates these cases at derivative three. The new missing information is the individual phase on path 3. This also shows how to reopen an earlier merger when a new movement becomes admissible.

## Crossing from multiplication to the network

Here is a specific two-way transfer. On the [multiplication side](experiments.md#2-moving-the-multiplication-law-and-its-encoding-independently), evaluating $F_t$ at two parameters or measuring a value and a slope gives the same information. On the network let $B=H^{(2)}$ and form the corrected third reading $C=-H^{(3)}-(10+\delta)B$. Then
\[
           B=S+(E-1)X,\qquad C=\delta E Y.
\]
Use the **phase** $E$ as coordinate. The coefficient $X$ is recovered by the same two-value difference as $bd$ in the gadget. Using the physical knob $\theta$ requires the derivative factor $2\mathrm i E$. Using $\log r$ in place of $\delta$ is singular at the baseline. This is one way a promising transfer can appear to fail solely because of the parameter chosen.

In reverse, the network shows how an interaction can remain unconstrained by two separate deformations. If we knew only that $C$ was affine in each control, the rival $C+\kappa\delta(E-1)$ would fit every calibration above for every complex $\kappa$. Elimination of the actual graph excludes that rival. If the graph law is being *inferred*, test a mixed setting. At $r=3$ and $\theta=\pi/4$ this rival changes $C$ by $4(\mathrm i-1)\kappa/3$. This observation challenges an inference from the calibration data. It does not assert that every rival is realized by a graph of the stated form.

The same challenge applies to the compiler. If a family of candidate outputs depends on two independent parameters, fitting both one-axis restrictions cannot detect an extra term $uv\,G$ vanishing on the two axes. Test the corner before treating the separate restrictions as a common law. As a minimal control on the original slots, take the base product $F_{-1}$ and $G=(0,bc-ad)$. Every axial restriction uses $167$. At $uv\ne0$ the additional second coordinate has unequal coefficients on $bc$ and $ad$. The installed triple only contains symmetric forms, so fails. The original slot $M_2$ supplies $bc$ after extracting $ac$, hence $167$ with $2$ suffices. This is a deliberately constructed alternative theory. A test of the common object needs alternatives like it.
