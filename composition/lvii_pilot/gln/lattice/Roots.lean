import Jacobian
import PolarCounts

/- Pass from the exterior-power operation used by the transfer to the Euler
   polynomial. All root multiplicities survive, even when roots coincide. -/
set_option autoImplicit false
set_option maxHeartbeats 2400000
noncomputable section

namespace LVII.Jacobian

open Matrix MainClauses.ArithmeticGeometry.FunctorialOperations

/- The eigenbasis argument is adapted from Eigen.exterior in the solution's
   PowerEigenvalues.lean. Here the chosen basis need not be the standard one. -/
open Module

private theorem basisRoots {W ι : Type} [AddCommGroup W] [Module ℂ W]
    [Module.Finite ℂ W] [Fintype ι] (f : W →ₗ[ℂ] W) (b : Basis ι ℂ W)
    (c : ι → ℂ) (h : ∀ i, f (b i) = c i • b i) :
    f.charpoly.roots = Finset.univ.val.map c := by
  classical
  have H : LinearMap.toMatrix b b f = diagonal c := by
    ext i j
    rw [LinearMap.toMatrix_apply, h, map_smul, b.repr_self, Finsupp.smul_single,
      Finsupp.single_apply, diagonal_apply, smul_eq_mul, mul_one]
    by_cases hij : i = j
    · simp [hij]
    · simp [hij, Ne.symm hij]
  rw [← LinearMap.charpoly_toMatrix f b, H, Matrix.charpoly_diagonal]
  have D := Polynomial.roots_multiset_prod_X_sub_C (Finset.univ.val.map c)
  rw [Multiset.map_map] at D
  exact D

theorem on_basis {n m k : ℕ} (r : GL (Fin n) ℂ →* GL (Fin m) ℂ)
    (hr : IsExteriorPower k r) (g : GL (Fin n) ℂ) (α : Fin n → ℂ)
    (b : Basis (Fin n) ℂ (Fin n → ℂ))
    (h : ∀ i, g.val.mulVecLin (b i) = α i • b i) :
    (r g).val.charpoly.roots = (Finset.univ.powersetCard k).val.map
      (fun t => ∏ i ∈ t, α i) := by
  obtain ⟨e, he⟩ := hr
  let _ := Fintype.ofFinite (Set.powersetCard (Fin n) k)
  have U : Finset.univ.powersetCard k =
      Finset.univ.map (Function.Embedding.subtype (· ∈ Set.powersetCard (Fin n) k)) := by
    ext t
    simp [Set.powersetCard.mem_iff]
  rw [← charpoly_mulVecLin, U, Finset.map_val, Multiset.map_map]
  apply basisRoots _ ((b.exteriorPower k).map e.symm)
  intro t
  apply e.injective
  simp only [Basis.map_apply, mulVecLin_apply, he, LinearEquiv.apply_symm_apply, map_smul]
  rw [exteriorPower.basis_apply, exteriorPower.ιMulti_family, exteriorPower.map_apply_ιMulti]
  show _ = (∏ i ∈ t.val, α i) • _
  rw [← Finset.map_orderEmbOfFin_univ t.val t.2, Finset.prod_map,
    ← AlternatingMap.map_smul_univ]
  exact congrArg _ (funext fun i => h _)

private theorem indices :
    (Finset.univ.powersetCard 2 : Finset (Finset (Fin 4))).val =
      {({0,1} : Finset (Fin 4)), {2,3}, {0,2}, {1,2}, {0,3}, {1,3}} := by decide

theorem from_pairs
    (r : GL (Fin 4) ℂ →* GL (Fin 6) ℂ)
    (g : GL (Fin 4) ℂ) (α : Fin 4 → ℂ) (K : (r g).val.charpoly.roots =
      (Finset.univ.powersetCard 2).val.map (fun t => ∏ i ∈ t, α i))
    (q T : ℂ) (h₁ : α 0 * α 1 = q) (h₂ : α 2 * α 3 = q) :
    let a := α 0 + α 1 + α 2 + α 3
    let b := (α 0 + α 1) * (α 2 + α 3) + 2*q
    ((r g).val.charpoly.roots.map (fun x => 1 - x*T)).prod =
      (1-q*T)^2 * (1-(b-2*q)*T+q*(a^2-2*b+2*q)*T^2-
        q^2*(b-2*q)*T^3+q^4*T^4) := by
  rw [K, indices]
  dsimp only
  rw [add_sub_cancel_right]
  refine Eq.trans ?_ ((LVII.Polar.exterior_factor (α 0) (α 1) (α 2) (α 3) q T h₁ h₂).trans ?_)
  · simp [Finset.prod_insert]
    ring
  · ring

theorem via_transfer (ht : type_of% @Results.functoriality_all_representations)
    (r : GL (Fin 4) ℂ →* GL (Fin 6) ℂ) (hr : IsExteriorPower 2 r)
    (g : GL (Fin 4) ℂ) (α : Fin 4 → ℂ) (h : g.val.charpoly.roots = Finset.univ.val.map α) :
    (r g).val.charpoly.roots =
      (Finset.univ.powersetCard 2).val.map (fun t => ∏ i ∈ t, α i) := by
  have H : MainClauses.ArithmeticGeometry.FunctorialOperations.Eigenvalues :=
    ht.2.1.1.2.2.2.1
  exact (H 4 6 2 r g α h).2.1 hr

#print axioms on_basis
#print axioms from_pairs
#print axioms via_transfer

end LVII.Jacobian
