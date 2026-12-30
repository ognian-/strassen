import Target

noncomputable section
open scoped Classical
open SolubleTowers.GroupRingCancellation
namespace SolubleTowers.GroupRingCancellation.Readings

variable {Ψ G 𝒞 W Γ : Type} [CommGroup Ψ] [CommGroup G] [MulAction Ψ 𝒞] [Fintype Γ]
  (d : Readings Ψ (G × G) 𝒞 W (Γ × Γ)) (eta : Γ → G →* Ψ)

def ProductAction : Prop :=
  ∀ i : Γ × Γ, ∀ t : G × G, d.lam i t = eta i.1 t.1 * eta i.2 t.2

/-- At one new place separate one selected coordinate. -/
def AxisFresh : Prop :=
  ∀ a : Γ, ∀ T : Finset W, ∃ w ∉ T, ∃ u : G,
    d.Good T (u,1) ∧ d.Good T (1,u) ∧ eta a u ∉ d.Un w ∧
    ∀ b, b ≠ a → eta b u ∈ d.Un w

/-- At a given place use one character, twice, for the identity conjugate. -/
def AxisOrder (g : Γ) : Prop :=
  ∀ w, ∃ u : G, (u,u) ∈ d.U w ∧
    2 * (∑ j, (d.Y j w).card) < orderOf (d.val w (eta g u)) ∧
    ∀ b, b ≠ g → d.val w (eta b u) = 1

theorem axis_fresh (h : d.ProductAction eta) (hr : d.AxisFresh eta) :
    d.PairwiseFresh := by
  unfold ProductAction at h
  intro i j hji T
  have divout {H : Subgroup Ψ} {x y : Ψ} (hx : x ∈ H) (hy : y ∉ H) :
      x/y ∉ H := by
    intro he
    apply hy
    simpa using H.div_mem hx he
  by_cases e : j.1 = i.1
  · have ne : j.2 ≠ i.2 := fun z => hji (Prod.ext e z)
    obtain ⟨w,hw,u,_,hu,hout,hin⟩ := hr i.2 T
    exact ⟨w,hw,(1,u),hu,by simpa [h] using divout (hin j.2 ne) hout⟩
  · obtain ⟨w,hw,u,hu,_,hout,hin⟩ := hr i.1 T
    exact ⟨w,hw,(u,1),hu,by simpa [h] using divout (hin j.1 e) hout⟩

theorem axis_mark (h : d.ProductAction eta) (g : Γ) (ho : d.AxisOrder eta g) :
    d.DiagonalMark (g,g) := by
  unfold ProductAction at h
  intro w
  obtain ⟨u,hu,ord,off⟩ := ho w
  refine ⟨(u,u),hu,d.val w (eta g u),ord,?_,?_⟩
  · simp [h,sq]
  intro j hj
  by_cases e : j.1 = g
  · have ne : j.2 ≠ g := fun z => hj (Prod.ext e z)
    right
    simp [h,e,off j.2 ne]
  · by_cases f : j.2 = g
    · right
      simp [h,f,off j.1 e]
    · left
      simp [h,off j.1 e,off j.2 f]

theorem axis_target (h : d.ProductAction eta) (hr : d.AxisFresh eta)
    (g : Γ) (ho : d.AxisOrder eta g) :
    ∃ B : Γ × Γ → Multiset 𝒞, d.S 1 = ∑ j, B j ∧
      ∀ w, (∀ x ∈ B (g,g), d.Sp w x) ∧
        (B (g,g)).bind (d.ev w) = d.Y (g,g) w :=
  d.target (d.axis_fresh eta h hr) (g,g) (d.axis_mark eta h g ho)

end SolubleTowers.GroupRingCancellation.Readings

#print axioms SolubleTowers.GroupRingCancellation.Readings.axis_target
