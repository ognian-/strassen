import GaussianModel.FiniteCovers.Entropy.FlagCalculus.Bounds

/- Extra consequences of the actual Gaussian flag API in gln. The nonnegative
   defect, the exact equality test and the joint budget use the very same
   two reads in one model. No Hilbert embedding is assumed. -/
noncomputable section
namespace LVII.Flags

open FiniteCoverTheory.Entropy GaussianFoundations GaussianFoundations.Flag
     GaussianFoundations.Motives Function

variable {L : Lin} [World L] {C : Constants L} {G : Gauss C}
  {Ω : Type} [Fintype Ω] {α β κ : Type*}
  (M : Model G Ω) {x : Ω → α} {y : Ω → β} {c : Ω → κ}

abbrev both (x : Ω → α) (y : Ω → β) (w : Ω) := (x w, y w)

abbrev residue (x : Ω → α) (y : Ω → β) (c : Ω → κ) :=
  d2 (M.flag x + M.flag y) (M.flag c + M.flag (both x y))

omit [Fintype Ω] in
private theorem first : x.FactorsThrough (both x y) :=
  fun _ _ e => congrArg Prod.fst e
omit [Fintype Ω] in
private theorem second : y.FactorsThrough (both x y) :=
  fun _ _ e => congrArg Prod.snd e

theorem lower (cx : c.FactorsThrough x) :
    info x y - ent c ≤ residue M x y c * √(ent (both x y)) := by
  have t : c.FactorsThrough (both x y) := fun _ _ e => cx (congrArg Prod.fst e)
  have bound := le_pair_add_left (M.flag x) (M.flag y) (M.flag (both x y))
  rw [M.pair_flag_of_factors first, M.pair_flag_of_factors second] at bound
  have b := (le_abs_self _).trans (abs_pair_sub_le (M.flag x + M.flag y)
    (M.flag c + M.flag (both x y)) (M.flag (both x y)))
  rw [add_comm (M.flag c), pair_add_self, M.norm_flag_sq, Flag.pair_comm (M.flag (both x y)),
    M.pair_flag_of_factors t, M.norm_flag] at b
  rw [info_eq, residue, add_comm (M.flag c)]
  change ent x + ent y - ent (both x y) - ent c ≤ _
  linarith

theorem exact_iff (cx : c.FactorsThrough x) (cy : c.FactorsThrough y) :
    M.flag x + M.flag y = M.flag c + M.flag (both x y) ↔ info x y = ent c := by
  have b : residue M x y c ^ 2 ≤ info x y - ent c := M.d2_add_sq_le cx cy
  constructor
  · intro a
    have d := lower (y := y) M cx
    rw [residue, a, d2_self] at d
    linarith [sq_nonneg (residue M x y c)]
  · intro a
    apply d2_eq_zero.mp
    change residue M x y c = 0
    nlinarith [sq_nonneg (residue M x y c)]

theorem joint_budget (cx : c.FactorsThrough x) (cy : c.FactorsThrough y) :
    residue M x y c ^ 2 + d2 (M.flag x) (M.flag y) ^ 2 ≤ ent (both x y) - ent c := by
  have t : c.FactorsThrough (both x y) := fun _ _ e => cx (congrArg Prod.fst e)
  have a := quadrilateral_add (M.flag x) (M.flag c) (M.flag y) (M.flag (both x y))
  rw [d2_comm (M.flag x) (M.flag c), d2_comm (M.flag (both x y)) (M.flag x),
    M.d2_flag_of_factors cx, M.d2_flag_of_factors cy,
    M.d2_flag_of_factors second, M.d2_flag_of_factors first, M.d2_flag_of_factors t] at a
  simp only [Real.sq_sqrt (given_nonneg ..)] at a
  rw [given_of_factors cx, given_of_factors cy, given_of_factors second,
    given_of_factors first, given_of_factors t] at a
  unfold residue
  linarith

theorem tight_budget (h : Injective (both x y)) :
    d2 (M.flag x + M.flag y) (M.flag (both x y)) ^ 2 +
      d2 (M.flag x) (M.flag y) ^ 2 = ent (both x y) := by
  have j := M.flag_of_injective h
  have e : ‖M.total 1‖ ^ 2 = ent (both x y) := j ▸ M.norm_flag_sq (both x y)
  rw [j, d2_sq, d2_sq, Flag.norm_add_sq, (M.parallel_flag x).pair_add (M.parallel_flag y),
    M.pair_flag_total, M.pair_flag_total, M.norm_flag_sq, M.norm_flag_sq, e]
  ring

#print axioms lower
#print axioms exact_iff
#print axioms joint_budget
#print axioms tight_budget

end LVII.Flags
