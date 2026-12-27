# Campaign LV · The same five rays can need four or five reports

[Four rays](campaign55_rays.md) · [Centre comparison](campaign55_shelljoint.md) · [Branch updates](campaign55_arrivalorders.md) · [Prediction](fiftyfive/integral_protocol.md) · [Panel](fiftyfive/rayjoins.py) · [Evidence](../artifacts/campaign55/rayjoins.json) · [Tests](../test_composition55_rayjoins.py)

**Moving the seam shortens every minimal failed restriction on five sites, but the decision still has degree five. Adding a second ring can raise its degree to eight.** A marked change of radius repairs a different defect in the formal restriction map. These conclusions concern specified observations of actual spiral sites.

## Mark a seam and a reading

Use the [one-based spiral](liv_pilot/shells.py). Take east, north, northwest, west and south in that order. Write their unit coordinates as $u_i$ with $0\le i<5$ and put
$$
 a=(-3,-1,0,1,3),\qquad (x,y)=r u_i,\qquad
 n_{ic}(r)=1+4r^2+(a_i+8[i<c])r.
$$
Only $c=0$ uses the original labels. Moving the start just before ray $c$ adds a full perimeter to each passed reading, keeping the sites fixed. Adding a *common* integer to all readings always preserves the interpolation image by substitution.

At radius five first omit the northwest corner. Test whether $x^2$ on the retained labels is an integral polynomial in $n$ modulo 125. For every cut all triples pass and the whole list fails, as expected from the rotated order and the [pilot](campaign55_rays.md). Now use $x^2 y$ modulo 625. At $c=0$ these are the labels 86, 96, 101, 106, 116 and just the middle value is nonzero, at 125. Starting with east, west and south one may insert north and the corner in either order. The first joint failure occurs at five.

For a direct proof on this single ring, let a request contain the corner and some zero sites $J$. A necessary and sufficient condition is
$$
 \sum_{j\in J}v_5(n_{2c}-n_{jc})\le 3.
$$
Sufficiency follows by taking a multiple of the product of those linear factors, since its corner value generates the required ideal modulo 625. For necessity any failed request contains a minimal one. At cut zero a minimal failure has the four zeros. At a displaced cut it contains the one zero with contact two and two others of contact one. In either proposed case the displayed sum is four. Every other product denominator on that list has valuation at most four. The highest divided difference therefore has valuation $-1$ on every lift, impossible for an integral polynomial. This proves necessity, including the classification of minimal failures.

At $c=1,2$ the contact-two partner is east. At $c=3,4$ it is south. Write $X_I=\prod_{i\in I}X_i$ for the indicator that all named requests were made. At a displaced cut with special pair $P$ (corner and partner), the exact failure indicator is
$$
        \sum_{J\subseteq P^c,\ |J|=2} X_{P\cup J} - 2X_{\{0,1,2,3,4\}} .
$$
Each pair of component failures has union all five, giving $-3+1=-2$ by inclusion–exclusion. At the original cut the only term is the full product with coefficient one. This supplies a request family whose degree survives every displacement among these seams. The minimum size of a failed restriction and the degree of the decision on all requests differ. The unique square centre is still the origin, earlier than every site. The [four-report bound under clipping or ordering](campaign55_shelljoint.md) applies to that centre question. Its ordered rectangle in turn fails the centre test with the zero polynomial still available.

## An adjacent ring, compatible classes and a missing source

Append the same rays at radius six (127, 139, 145, 151, 163 before displacement). Require **one** polynomial for the selected subset of the ten measured sites. Number the new requests 5 through 9. In the table $h$ is the base-five logarithm of the full image size. The partition column counts splits of all ten sites into two labelled classes with a polynomial for each class. Independent assignments of polynomials within one class do not increase that count.

| Seam | $h$ | Minimal failures by size | Feasible subsets of 1,024 | Labelled splits | Degree | Single source losses removing all failure |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| 0 | 26 | 6 of four, 1 of five | 832 | 640 | 6 | 2 |
| 1, 2 | 25 | 1 of two, 1 of three, 6 of four | 576 | 256 | 8 | none |
| 3 | 25 | 1 of two, 6 of four | 636 | 336 | 8 | none |
| 4 | 29 | 1 of two, 3 of four | 672 | 384 | 7 | none |

Every case needs at least two classes. Subsets of feasible sets are feasible, so this is also the minimum number of sets in an unrestricted compatible cover. At seam zero the six new four-site failures consist of the corner at five, west at six and two of the other four inner rays. The west label 151 has contact two with 101. At seam one there is already a failed pair on the outer ring, east and northwest, with equal label residues and unequal values modulo five. No failure needs both sites in a *chosen* split when those sites belong to different classes and the rest of the split is compatible.

To replay, use Newton products on the selected sites, choosing each next pivot to minimize the valuation of the current product. In modulus $5^N$, a pivot of truncated valuation $d$ offers $N-d$ digits. Subtract any solution at the pivot. Its ambiguity annihilates the product on every remaining site by minimality. Monic division proves sufficiency. Summing digit counts gives $h$. The conductor in the coordinate product is the largest product ideal contained in the image. Its $i$-th exponent is $N-h(S)+h(S\setminus i)$ by the size of the kernel of deletion. This computes actual coordinate ideals even when a denominator reaches the available precision.

The [archive](../artifacts/campaign55/rayjoins.json) supplies every minimal mask, its nonzero linear witness and the multilinear coefficients obtained by subset inversion. The witness on a mask multiplies each Lagrange leading coefficient by $5^M$ with $M$ at least $N$ and the largest denominator valuation. These weighted sums vanish on all polynomials and were checked to be nonzero on the given data. Any witness for a minimal failure needs every site of the mask, so duplicating it costs the minimum twice its size in taps to that mask against one invalid reading. On ten sites, displacement can even allow an original source to be lost before installation. The tests independently use integral Hermite bases on all maximal successes and minimal failures, as well as on the deletion kernels.

## Formal restrictions and conductors

Now use the actual coordinate polynomials as maps over $K[[r]]$, $K=\mathbb Q$ or $\mathbb F_5$, with $r$ marked. In the product of five copies take the closed algebra $A$ generated by $x,y$ and the closed algebra $B$ generated by $n$. Thus at order $j$, the coefficient vectors are evaluations through degree $j$ in the two spatial slopes or in the one shifted slope. Remove the common $1+4r^2$ first. Conversely each such homogeneous contribution can be made independently by multiplication by powers of $r$.

For all cuts over the rationals, and cut zero over $\mathbb F_5$, one obtains

| Image | Ranks at orders 0,1,2,3,4 | Missing length | Conductor exponents |
| --- | --- | ---: | --- |
| $A$ | 1,3,5,5,5 | 6 | all 2 |
| $B$ | 1,2,3,4,5 | 10 | all 4 |
| $A+B$ | 1,4,5,5,5 | 5 | all 2 |
| $A\cap B$ | 1,1,3,4,5 | 11 | all 4 |

For example $1,x,y,x^2,xy$ at unit scale span every spatial tuple. The first four axes rule out an affine expression for the shifted slope in these cases (or check the five-site ranks directly). The label calculation is Vandermonde interpolation. The panel adjoins each coordinate indicator to the evaluated spaces to determine its first order of appearance, giving all conductor exponents. The sum is a ring since everything of order two or higher belongs. The difference map from $A\oplus B$ onto $A+B$ has diagonal kernel $A\cap B$, hence $6+10=5+11$.

Under displaced seams in characteristic five, $B$ identifies the contact-two pair **at every order**. Its ranks become $1,2,3,4,4,\dots$ and the intersection ranks $1,1,3,4,4,\dots$. The conductor in the labelled product is zero on both merged positions and has exponent three elsewhere. Missing lengths through $r^{N-1}$ are $N+6$ and $N+7$ for $N\ge3$. The spatial and sum ranks persist. In the sum one exponent drops to one at position $3,4,0,1$ respectively for cuts 1 through 4. In the normalization of the *distinct* label germs there are four branches. A zero conductor coordinate in the larger product records loss of a branch name.

For both rings together let the reader know $r$ but withhold the band $h=0,1$ in $r+h$. In the ten-coordinate product substitute
$$
 ((r+h)u_i,\ 1+4h^2+b_i h+(8h+b_i)r+4r^2),\qquad b_i=a_i+8[i<c].
$$
The spatial algebra is the inner $A$ times five unrestricted coordinates. The outer sites are distinct from one another and the origin at $r=0$, so polynomial separation lifts over the complete base. Explicitly one can isolate an outer site by multiplying coordinate differences vanishing at every other site and dividing by its unit value there. The label algebra restricts onto the inner $B$. Therefore the sum is the inner sum times five free positions, with missing length five. The intersection costs one dimension more than the label algebra by the difference sequence. This comparison also holds after truncation for $N\ge2$ since only the inner first-order condition is added.

For the label algebra first collapse equal germs. On the distinct ones, the Vandermonde determinant gives missing length equal to the sum of their pair contacts. The conductor exponent at a distinct germ is the sum of its contacts with all others by monic interpolation. To return to the ten-coordinate ambient product set the conductor ideal to zero at every repeated position and add $N$ lost dimensions per redundant branch at precision $N\ge4$. For the intersection take the coordinatewise intersection with the spatial conductor. The [panel](fiftyfive/rayjoins.py) records all ten ideals.

| Field | Seam | Repeated positions | Distinct germs | Missing length on distinct germs |
| --- | --- | --- | ---: | ---: |
| $\mathbb Q$ | all | none | 10 | 10 |
| $\mathbb F_5$ | 0 | 1=8 | 9 | 10 |
| $\mathbb F_5$ | 1 | 0=2, 1=8, 5=7 | 7 | 6 |
| $\mathbb F_5$ | 2 | 0=2, 5=7 | 8 | 10 |
| $\mathbb F_5$ | 3 | 2=4, 7=9 | 8 | 10 |
| $\mathbb F_5$ | 4 | 2=4, 7=9 | 8 | 6 |

In particular the inner north and outer west polynomials coincide identically in characteristic five at cut zero, although the integer readings differ by 55 at radius five. Giving the physical radius $\rho$ permits multiplication by the band idempotent $\rho-r$. It eliminates cross-band identifications and retains all within-band ambiguities. One binary distinction suffices and is necessary to separate those two equal germs.

The two coefficient settings make different predictions. Before a sheaf identification one needs the actual base, overlap arrows, maps on repeated labels and a compatible comparison of coefficients. A shared obstruction size gives none of these. In reverse the conductor computation predicts which branch names can be recovered by coordinate-supported readings, while the actual integer demands supply a test of any proposed specialization. Reproduce with `python -B -m composition.campaign55 rayjoins` and `python -B -m unittest test_composition55_rayjoins`.
