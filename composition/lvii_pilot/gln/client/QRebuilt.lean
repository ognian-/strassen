import Rebuilt
import SingleTarget

set_option Elab.async false
set_option maxHeartbeats 0
set_option maxRecDepth 8192

run_meta do
  LVII.Replay.load "qb.bin"

attribute [reducible] SolubleTowers.Qb.pP
  SolubleTowers.Qb.GaloisCosetSpace SolubleTowers.N.PrimeIndexedFunctionSystem
attribute [instance_reducible, instance] SolubleTowers.Qb.ftI

#print axioms SolubleTowers.Qb.core
#print axioms SolubleTowers.N.sep1
