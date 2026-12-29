# Three phases suffice to attain the closed window bound

[Upper bound](campaign57_windowbound.md) · [Earlier six-phase construction](campaign56_twothirds.md) · [Pairs and slopes](fiftyseven/thirdphase.py) · [Checks](../artifacts/campaign57/thirdphase.json)

Let $n=3p=18h$, $h\ge2$ and $q=p/3$. Within the $p$ blocks of length three set the residue bits to **010**. Start the lifts at **001** in every block and replace them by **100** on the three blocks
\[
           0,\ q-1,\ 2q-1\qquad\text{or}\qquad 0,\ q-1,\ 2q .
\]
Use the digit formula $d_i=b_i+u_i-2u_{i+1}$. With no markers the letters read DNE. Each substitution changes the preceding E to N and its own DNE to EED. Thus it preserves the three counts, including the preceding letter. The substitutions never overlap and both schedules are closed. The actual residues have period three because multiplying the digit formula by the powers of two makes the lift terms telescope, giving $J_i=R_i-Mu_i$ with $R_i$ the positive repeated binary string of bits $b_{i+j}$, lowest bit first. The two gap orders are not rotations.

## All powers and exactly matched windows

For any numerical velocity coding the word polynomial is a sum of the three-periodic reference and one fixed four-term difference translated to each marked block, on the circle. At $n$-th roots with $z^3=1$ the markers contribute the same count three. Elsewhere the base vanishes. The two marker sets in block coordinates are related by reflection and translation, hence have the same Fourier magnitudes. This proves equality of all cyclic powers of the complex velocities. It makes no claim of equal open powers.

For **readings** a substitution changes offsets 0 and 2 exactly. For **joint letter and reading records** the extreme changed positions are $-1,2$. Every window too short to see three substitutions has its distribution fixed by the one- and two-marker counts. Indeed start with a fixed phase, list the possible contributing blocks, and use inclusion and exclusion on the observed subsets of those blocks. Once all triples are impossible, the two-point counts give the exact pairs, then subtraction gives singles and the empty case. The markers have the same two-point counts. The first span seeing three runs from the last changed position on the first marker to the first changed position on the third across gaps $q-1,q$. Its inclusive length is
\[
       3(2q-1)-2+1=2p-4
\]
for the readings and one less for the joint record. This window distinguishes the orders, since each changed record identifies a marker at its phase and the reading always specifies its residue phase. Conversely a length-$m$ joint window is determined by $m+1$ successive readings, since the two readings on each edge determine its letter. In reverse the last reading and letter give the next reading by $2J_{i+1}=J_i+Md_i$. The [upper bound](campaign57_windowbound.md) also gives the sharp joint result. Thus the previous first unequal lengths improve by three in both formats.

## The cost of the missing lift

The following prices are for this explicit family. Supply the phase modulo three first. Disclosing the aligned starts in the displayed construction leaves exactly two candidates. They differ at just four lift addresses, $2p-3,2p-1,2p,2p+2$. **One** of these bits then suffices. Another start need not reveal anything.

Without the block origin there are $2p$ distinct rooted candidates, so arbitrary fixed-length labels cost $\lceil\log_2(2p)\rceil$ bits. Equivalently one may disclose the representative's rotation in $\lceil\log_2 p\rceil$ bits and use the one lift reading above. If all three residue phases are initially hidden there are $6p$ possibilities. On the larger family of all nonadjacent marker triples the one-reading deck alone agrees for $p(p-4)(p-5)/6$ choices at fixed phase. This count follows by distributing $p$ into three labelled gaps at least two, choosing one of $p$ starts and dividing by three. Cyclic power separates the prescribed two orbits from the other triples in that family. In fact for each nontrivial $p$-th root we can read its marker magnitude using at least one of its three cube roots. After clearing the common shift the degree-three change polynomial cannot vanish on all three because its two interior coefficients are nonzero. Fourier inversion gives the unordered circular distances. Here $q-1,q,q+1$ are all strictly below half a period and sum to $p$, so these must be the gaps.

If only preinstalled **literal lift bits** are permitted, the minimum is exactly **$2p/3$**, even to decide just the orientation against a hidden block start. Offsets 0 and 2 are complementary readings of membership in the same block, and offset 1 is constant. Exchanging either two neighboring gap lengths or the longest and shortest gives opposite orientations differing at just two blocks at separation one or two. Every translation is possible. Thus the omitted blocks have cyclic separation at least three. Keep all blocks outside one residue class modulo three. If two markers are visible, their oriented spacing either forces the missing marker or gives two positions one or two apart. At most one can be hidden. If only one marker is visible, the two hidden ones must span the unique gap divisible by three, and the remaining two gaps have distinct residues one and two. The visible residue specifies their order, and the visible position fixes the origin. Three hidden markers are impossible. This proves attainability even for full rooted identification.

## Turn the slope around

At slope one all rotations read zero. At each of $1/2,-2,-1/2$ on the same pair, even with start hidden, the two one-reading multisets are **disjoint**. Here is a uniform test. For a reciprocal reverse the digits, using the common scaling. Work at $z=2$ or $-2$ modulo $z^n-1$, allowing a cyclic shift on either side. The change polynomial for digits after clearing its shift is
\[
                 D(z)=-2+z+2z^2-z^3 .
\]
Use $z^3D(1/z)$ after reversal. Multiplication by $z^3-1$ removes both periodic bases. Equality would imply divisibility of the product of $z^3-1$, the change polynomial, and the difference of the two shifted marker polynomials by $z^n-1$. The first two factors have nonzero product of absolute value at most 135 on these three choices. Rotate the last difference so that at least $\lceil n/6\rceil-1$ consecutive empty places are at the high end. It has at most six nonzero coefficients, each $\pm1$, and is nonzero even at $-2$ by leading-term dominance. For $n\ge54$ the product is therefore strictly smaller in magnitude than $2^n-1$. At $n=36$ the archive checks the three exact intersections directly. At the original slope two the vanished factor $D(2)$ is exactly what makes the long ambiguity possible.
