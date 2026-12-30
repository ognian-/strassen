import Rebuilt

set_option Elab.async false
set_option maxHeartbeats 0
set_option maxRecDepth 8192

run_meta do
  LVII.Replay.load "g1.bin"

#print axioms AdmissibleClasses.T.step1G_of
#print axioms AdmissibleClasses.T.exS
