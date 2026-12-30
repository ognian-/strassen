import Axis
open Lean
set_option maxHeartbeats 0
run_meta do
  let env ← getEnv
  let h ← IO.FS.Handle.mk "client.missing" .write
  let mut count := 0
  for line in (← IO.FS.lines "client.keep") do
    let parts := line.splitOn "\t"
    let mut nm := Name.anonymous
    for part in parts[2]!.splitOn "." do
      if part.startsWith "#" then
        nm := Name.num nm ((part.drop 1).toString.toNat?.get!)
      else
        nm := Name.str nm part
    unless env.contains nm do
      h.putStrLn line
      count := count + 1
  h.flush
  logInfo m!"missing {count} names"
