import Axis
import Replay

set_option Elab.async false
set_option maxHeartbeats 0
set_option maxRecDepth 8192

run_meta do
  LVII.Replay.load "step.bin"

-- The export transmits definitions but omits the elaborator attribute tables.
attribute [reducible] CharactersWithLocalConditions.Qb CharactersWithLocalConditions.Fld
  CharactersWithLocalConditions.G AdelicSymplecticBasics.Pl AdelicSymplecticBasics.Fv
  AutomorphicTensorProduct.CF.rk AutomorphicTensorProduct.CF.f AutomorphicTensorProduct.Isob
  AutomorphicTensorProduct.Pl AutomorphicRepresentationsGL.IdeleGroup₃
  AutomorphicRepresentationsGL.FiniteAdeles₄

#print axioms SolubleTowers.step1
#print axioms SolubleTowers.S1.mkR
#print axioms SolubleTowers.S1.mkU
