# When a carry changes a whole evaluation lattice

[Projection and its first changing power](campaign57_gainprojection.md) · [Literal queries](fiftyseven/gainbox.py) · [Labelled bases](../artifacts/campaign57/gainbox.json) · [Uniform elimination](fiftyseven/gainfamily.py) · [Polynomial pivots](../artifacts/campaign57/gainfamily.json) · [Tests](../test_composition57_phasegraphs.py)

Keep the two dyadic phase classes $\beta=6,14\bmod 16$ of the gain graph $Y=F_\beta(X)$. Write $u=v_2(2+\beta)$. The first class means $u=3$ and the second $u\ge4$, including the limiting digit map. All starts are available. Query the actual common powers $X^iY^j$ with $0\le i,j<k$. The list consists of the valuations of the $k^2$ Smith factors over the dyadic integers, in ascending order. The sum is the length of the quotient of the free row module by the generated evaluations, in bits.

**Every phase in each class gives the same list within the indicated range.** The two lists differ only in the following entries, indexed starting at one. The last column gives the maximum order across both classes.

| $k$ | Sum at $u=3$ | Sum at $u\ge4$ | Positions and changes | Maximum |
|---:|---:|---:|---|---:|
|2|4|4|none|3|
|3|24|24|none|8|
|4|72|72|none|11|
|5|163|164|25, $17\to18$|18|
|6|316|316|none|21|
|7|539|540|47, $21\to22$|26|
|8|848|848|none|29|
|9|1257|1259|76 and 81, $27\to28$ and $36\to37$|37|
|10|1794|1794|none|41|

This alternating pattern is a finite result. At five and cap 18 the number of observable bits differs by one. At six it agrees again **at every cap**, despite containing the five by five panel. A projection back onto the old named coordinates retains the old distinction. The simple common polynomial $H$ in the [projection experiment](campaign57_gainprojection.md) already distinguishes the two at three and cap six. Both mechanisms show why the invariant-factor list is insufficient for deciding which named question to sell after a choice of measurements.

## Covering every parameter in a class

The first calculation retains actual starts as a row basis, appending bits at the low end and reducing by least-order entries modulo $2^{64}$. On one append the graph changes by $(X,Y)\mapsto(2X+t,\beta Y+t)$ with $t=0,1$. This acts linearly on the requested column space. Starting at zero, the row modules are nested because leading zeros are allowed. Equality of successive lists gives equality of the nested finite modules, so all future starts are covered. The actual phase list uses both the old $-1/4$ angle control and $3\le u\le10$ in the new family. Its maximal recorded basis depth is nine.

To certify infinitely many parameters take one list of labels $L$ from each class. Include the row at zero and the rows at $2x,2x+1$ for every $x\in L$ as extra rows. Substitute $\beta_0+16T$ in **each** row with $T$ a free dyadic integer. Work to cap $1+e_{\max}$ for the proposed list of orders $e_i$. Initially degree $j$ in $T$ carries $2^{4j}$ by the binomial theorem.

At each elimination step verify coefficientwise divisibility of the entire remaining rectangle, including the extras, by $2^{e_i-e_{i-1}}$, starting at order zero. Divide and reduce the working cap accordingly. Choose a pivot in a remaining basis row with odd constant coefficient and every other coefficient even. This is a unit for every $T$. After permuting rows and columns to put it first, multiply each remaining row by the pivot and subtract its own first entry times the pivot row. This is a unit row operation after every specialization. Delete the cleared column and the pivot row. These polynomial products keep all degrees until their coefficients vanish at the current precision. Unsigned arithmetic modulo $2^{64}$ followed by the smaller mask gives precisely the required reductions.

The pivot checks succeed without subdividing either class. They certify both the proposed list on $L$ and the same list after adjoining the extra rows. Since the largest order is strictly below the cap, the span over the dyadic integers contains every multiple of $2^{e_{\max}}$. The finite equality therefore lifts. Both append operators preserve the original span and it contains the initial row. This proves full coverage and equality of the lists for all parameters in the two balls.

## A uniform stopping rule at arbitrary degree

The following bound does not require the tabulated behavior to continue. For every $v_2(2-\beta)=2$ put $D=2k-2$ and
\[
             E=D^2+D+\sum_{d=1}^{D} v_2(d!).
\]
The full box has largest order at most $E$. Even the finite starts with at most $2D$ binary digits suffice for this bound. Hence reduction at cap $E+1$ together with the append test is a terminating rule for any $k$.

To prove this, first work with every polynomial of total degree at most $D$. Set $S=(X+Y)/2$, $T=(X-Y)/2$, and $b=\beta/2\equiv-1\bmod4$. Switching on digit $i$ translates $(S,T)$ by $2^i v_i$ with
\[
       v_i=((1+b^i)/2,(1-b^i)/2).
\]
Modulo two these vectors alternate between the two coordinate units. For $r+s=d$ take the mixed difference at zero using the first $r$ even and the first $s$ odd positions. Each argument is a legal subset of digits less than $2D$. The difference on any integral polynomial in $S,T$ is divisible coefficientwise by $2^{r(r-1)+s^2}$ since every translation occurs at least once. This exponent is at most $D^2$. Normalize by that power. The result vanishes below degree $d$ and on degree $d$ acts by the product of the $d$ directional derivatives $v_i\cdot\nabla$.

At each degree, as $r$ varies, the formal products of these differential operators give the ordinary derivative basis modulo two. The change matrix is invertible over the dyadic integers. Thus after the single common loss of at most $D^2$ bits, the resulting triangular system in the coefficients of $P(S+T,S-T)$ costs at most $v_2(d!)$ further bits at each descending degree, from the diagonal factorials $r!s!$. Higher-degree terms in each normalized row are integral and have already been determined to the running precision. Returning to $(X,Y)$ costs at most $D$ bits once. In particular a primitive polynomial cannot vanish on all these inputs modulo $2^{E+1}$. This proves the bound, also on the restricted box by zero extension of its coefficients.

This is a sufficient precision. At $k=10$ the actual maximum in the two balls is only 41. The constructive proof also explains why the limiting phase $-2$ is regular here although a Vandermonde test using just single-bit starts would see only two directions.
