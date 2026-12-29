import GaussianModel.RationalPoints.Statement.Examples

/- Extract a common quaternionic structure and the two-point part of the
   volume from the three rational-points clauses in gln. The clauses are
   explicit hypotheses. This file imports definitions from the solution. -/
noncomputable section
namespace LVII.Cup

open GaussianFoundations GaussianFoundations.Points GaussianFoundations.Integers
open ComplexConjugate
open scoped InnerProductSpace

variable {k : Type} [Field k] [Ground k] {L : Lin} [World L] [Module k L.M]
    {Θ : Integers.Theta L} {Z : Flow} {N : Cover Θ Z}
    {H : Type} [NormedAddCommGroup H] [InnerProductSpace ℂ H]
    {h : H1 k N H} {ω : H →ₗ[ℂ] H →ₗ[ℂ] ℂ} {ε : ℝ}

theorem mixed (c : h.IsCup ω ε) (u v : Fin 2 → H) :
    4 * (∑ i, ∑ j, (ε * conj (ω (u i) (u j)) * ω (v i) (v j)).re) =
    8 * ε * (conj (ω (u 0) (u 1)) * ω (v 0) (v 1)).re := by
  have skew (a b : H) : ω b a = -ω a b := by
    have r := c.alternating (a+b)
    rw [map_add ω a b, LinearMap.add_apply, map_add, map_add, c.alternating, c.alternating,
        zero_add, add_zero] at r
    exact (neg_eq_of_add_eq_zero_right r).symm
  simp only [Fin.sum_univ_two, c.alternating, skew (u 0) (u 1), skew (v 0) (v 1)]
  simp [Complex.mul_re, Complex.mul_im]
  ring

theorem two_angles (a b : ℂ) :
    (conj a * b).re - Complex.I * ((conj a * (Complex.I*b)).re : ℂ) = conj a * b := by
  apply Complex.ext <;> simp [Complex.mul_re, Complex.mul_im]
  ring

variable [Sheaves L] [Places L]

theorem same_operator (d : h.RationalPointsDuality) (z : h.ZerosArePoints₂)
    (c : h.IsCup ω ε) :
    ∃ J : H ≃ₗᵢ⋆[ℂ] H, (∀ u v, ω u v = ⟪J u, v⟫_ℂ) ∧ (∀ u, J (J u) = -u) ∧
      (∀ a u, J (h.U a u) = h.U a (J u)) ∧ (∀ u, ⟪J u, u⟫_ℂ = 0) ∧
      (∀ a u (b : ℂ), h.U a u = b • u → h.U a (J u) = conj b • J u) := by
  obtain ⟨J, e, sq⟩ := z.quaternions c
  obtain ⟨T, f, _, comm, _⟩ := d.star c
  have eq (u : H) : J u = T u := ext_inner_right ℂ fun v => (e u v).symm.trans (f u v)
  have hc (a u) : J (h.U a u) = h.U a (J u) := by rw [eq, eq, comm]
  refine ⟨J, e, sq, hc, fun u => (e u u).symm.trans (c.alternating u), ?_⟩
  intro a u b q
  rw [← hc, q, map_smulₛₗ]

/-- The three clauses jointly give one example satisfying both directions.
No extra assumption of a nonempty collection of cohomology models is needed. -/
theorem one_model (p : PointsAreZeros) (q : ZerosArePoints) (r : HardExampleExists) :
    ∃ (L : Lin) (_ : World L) (_ : Sheaves L) (_ : Places L) (_ : Integers.Large L)
      (k : Type) (_ : Field k) (_ : Ground k) (_ : CharZero k) (_ : Module k L.M)
      (_ : Scalars k L) (Θ : Integers.Theta L) (Z : Flow) (N : Cover Θ Z)
      (H : Type) (_ : NormedAddCommGroup H) (_ : InnerProductSpace ℂ H) (h : H1 k N H),
      Z.Lie ∧ Hard L ∧ h.TheoremB ∧ h.RationalPointsDuality ∧ h.ZerosArePoints₂ := by
  obtain ⟨M, world, ⟨sh, pl, lg, K, fld, gr, ch, md, sc, A, B, C, lie, _⟩, hard⟩ := r
  have both := p.2 K M A B C lie
  obtain ⟨V, add, ip, ⟨v⟩⟩ := both.1.exists_H1
  exact ⟨M, world, sh, pl, lg, K, fld, gr, ch, md, sc, A, B, C, V, add, ip, v,
    lie, hard, (both.2 V v).2.1, (both.2 V v).2.2, q K M A B C lie hard V v⟩

theorem positive_sign (b : h.TheoremB) (d : h.RationalPointsDuality)
    (z : h.ZerosArePoints₂) (c : h.IsCup ω ε) (π π' : Irrep Z)
    (pair : π.IsConjugate π') (pos : 0 < h.mult π) (eq : h.mult π = h.mult π') :
    ε = 1 := by
  obtain ⟨m, ord, _⟩ := b.order π
  obtain ⟨_, _, _, _, sign⟩ := d.star c
  have hm := z.eq ord
  apply (sign π π' m pair ord hm (eq.symm.trans hm)).1
  by_contra! hle
  have hm0 : m = 0 := Nat.eq_zero_of_le_zero hle
  rw [hm, hm0] at pos
  simp at pos

#print axioms positive_sign
#print axioms mixed
#print axioms two_angles
#print axioms same_operator
#print axioms one_model

end LVII.Cup
