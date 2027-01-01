# Two split planes must meet, and their common line matters

[Prediction](campaign65_observations_forecast.md) · [One split](campaign64_observations_halves.md) · [Physical maps](sixtyfive/observations_halves.py) · [Signs, support and work](../artifacts/campaign65/observations_halves.json)

Keep the vertical pairs, every residue XOR, and the same seven stress phases. Let $U$ be the direction of a standard four-position block on the six lower address bits. Let $V,W$ be the directions of the two split packets. They are planes by the XOR condition and neither equals $U$. A simultaneous improvement on all seven phases requires

* $V\cap W\ne0$.
* If $V\ne W$, their common line is **outside** $U$.
* If $V=W$, neither 0 nor 6 can be split. Their two characters in the ordinary role must have **identical slopes**.

Thus even two distinct directions meeting along the most natural block axis fail. The case of two arbitrary splits remains open.

## A common quadratic in the two spectra

On lower addresses $x$ take half-sums $G$ and half-differences $D$ of the two signs above $x$. Their Walsh supports add to the cost. The ordinary packets are four-point planes carrying nonconstant signed characters, from the two equal tape entries, their repeats and the prescribed vertical partners. The exceptional packet carries an odd number of negative signs in $D$. There are forty points of $G$ and twenty-four of $D$. The XOR of each support vanishes. The XOR of **all negative output positions** is zero on each phase, forcing even negative parity in $D$ by its high bit. Indeed $G$ has twenty negatives, and the upper signs in the other channel are those of $-D$. Thus both transforms are divisible by four everywhere.

By [expansion modulo eight](campaign64_observations_halves.md#a-split-meeting-four-blocks), the parity of each transform divided by four has the same polar matrix. A plane with directions $u,v$ contributes $u v^t+v u^t$, and the entire domain contributes zero. With the exception intact the eight ordinary standard planes cancel, leaving the sum of the forms of $V,W$. If the exception itself split, there are nine standard contributions so the pair to use is $U$ and the **other** split direction. For a pair of planes meeting in dimensions zero, one, two the respective ranks are four, two, zero by choosing a common basis of their intersection and extending on both sides. A binary quadratic with polar rank four contributes at least 24 support points, hence **48 combined**. This rules out skew directions since at least two of the four exceptional labels $0,1,6,9$ remain intact. Moreover if a split packet is exceptional in any listed phase, the other plane must meet $U$.

## A shared line of all three planes

Suppose the two planes entering the polar sum differ, and there is a line with nonzero vector $l$ in $U,V,W$. Pair along $l$ and pass to the 32 pair positions. Each of $G,D$ splits again into two disjoint signed sets by parallel versus opposite signs. Their transform supports add. In each original channel the total pair-position XOR is nonzero, the sum modulo $l$ of the two distinct other directions in its polar pair.

For $D$, the twelve pairs use both signs since the exception splits its two pairs between the channels. Consequently **$D$ costs at least 24**. The [twelve-pair estimate](campaign64_observations_halves.md#a-split-into-parallel-pairs) depends only on the XOR and both channels being nonempty. For clarity, an odd set costs 32. For even sets the channel with nonzero XOR costs at least 16, exactly 20 at size four and at least 18 at size eight. The other costs at least $8,12,4,11$ at respective possible sizes $4,6,8,10$. Below total 26 the only possibility is a four-point first channel and an eight-point second channel which is an affine three-flat.

For $G$ there are twenty pairs. If both channels are nonempty, use the same forced 16 and at least two in the other by uncertainty. If a single channel carries all twenty, its Walsh coefficients are two modulo four on one half of the frequencies, determined by the nonzero XOR $q$. Using only that half would make the support invariant under translation by $q$, giving ten pairs and zero XOR. Using one extra frequency would make $G(x)\pm G(x+q)$ on the pair space a nonzero constant in magnitude. A doubly occupied pair exists and gives even magnitude. A singly occupied pair also exists and gives one. Thus **$G$ costs at least 18**. The combined 42 excludes the first target of strict improvement over 41 whenever $V\ne W$ and $l$ is common.

When the exception itself is split the same proof reaches **44**. Here $G$ uses nine standard blocks and one split. As in LXIV, if $G$ costs less than 20 the nine ordinary block addresses must XOR to zero after projection identifying the two split blocks $A,B$ and sending their common image to zero. This statement concerns $G$ alone. The complementary $D$ set uses five whole blocks and the remaining halves at $A,B$. If it costs less than 26, the eight-point three-flat above projects from pair positions to block addresses. Since only seven addresses are available its projected size must be four, using both pair positions of each of four whole blocks. The four projected addresses XOR to zero. The fifth whole block projects to a nonzero value. Removing these five blocks and $A,B$ from all sixteen contradicts the required XOR of the other nine. This argument uses the odd sign of the exception but allows it to occupy different blocks. It applies also to **parallel** split planes in this role. For $V=W$ we therefore cannot split label 0 or 6, with respective thresholds 41,44.

## Parallel directions and two intact exceptions

When $V=W$ and the exception is intact both parities are affine. Any nonzero parity costs at least 32. If the parity for $D$ vanishes then $c=\widehat D/8$ is integral with squared norm 24. Restrict $D$ to the exceptional block. The unnormalized Walsh transform of its four signs has magnitude two in every bin. Inverting the full transform on this block therefore requires $\sum |c|\ge4$ in **each** of the four slope bins. With at most eleven entries the least possible squared norm exceeds 24. For instance distribute the entries as evenly as possible, $3,3,3,2$, giving $6+6+6+8=26$. The general minimum follows by equalizing integer magnitudes within each bin, whose costs for one through four entries are $16,8,6,4$. Thus $D$ always costs at least twelve. Meeting either of the first thresholds requires the parity for $G$ to vanish identically.

When changing exception from 0 to 6, the two split contributions to that parity stay the same. In every packet which remains ordinary its sign can change only by a global factor, as the same two equal tape bits supply it. Each ordinary intact packet contributes the indicator of its slope bin. Subtracting the parity equations gives the claimed equality of slopes for 0 and 6. This is a test of the same installed permutation across phases. Separate minimizations do not impose it.

## Return to paid maps

Start on the [intact map with supports 40 and 42](campaign63_observations_sensors.md). For ordered packet pair $(q,r)$ move the first lower address in packet $q$ and its difference-one partner to $44,45$. In packet $r$ use difference $u$ and exchange with $v,v+u$. Move the vertical partners on every exchange. All 42 residue constraints and all 336 absolute sign checks pass at each installation.

| Pair | $v,u$ | Directed | Cyclic | Drops out of 336 | First two supports |
|---|---|---:|---:|---:|---|
| 0,6 | 52,1 | 2508 | 302 | 16 | 66,61 |
| 0,6 | 60,1 | 2484 | 310 | 28 | 68,67 |
| 0,6 | 52,2 | 2528 | 306 | 10 | 66,61 |
| 0,6 | 60,2 | 2492 | 318 | 8 | 68,67 |
| 1,9 | 52,1 | 2412 | 310 | 22 | 71,67 |
| 1,9 | 60,1 | 2404 | 318 | 10 | 68,63 |
| 1,9 | 52,2 | 2500 | 318 | 10 | 77,73 |
| 1,9 | 60,2 | 2488 | 330 | 8 | 76,69 |

The first four maps respectively have a shared block line, equal directions, skew directions and a shared line outside $U$. Reducing directed work from 2444 to 2404 on a later map increases cyclic work from 302 to 318. The common-line test returns the [two-cube observation](campaign65_observations_path.md) to harmonic geometry. In the Hamming replacement disjoint translates of different directions can be superposed. Here even a shared line can cost too much, since the *other* channel must use both sides. The unrestricted existence and paid optimum with two splits remain undecided.
