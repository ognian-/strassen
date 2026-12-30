import Lean

/- Replay a selected list of complete declarations added to a Lean environment.
   The stream comes from encode.py. It contains no axioms or unsafe declarations.
   The kernel checks each item, synthesizing eliminators itself. A separate export
   of the result allows comparison with the published data. -/

namespace LVII.Replay
open Lean

private def word (b : ByteArray) (i : Nat) : Nat :=
  b[4*i]!.toNat + 256 * (b[4*i+1]!.toNat + 256 *
    (b[4*i+2]!.toNat + 256 * b[4*i+3]!.toNat))

private def getString (b : ByteArray) (i : Nat) : String × Nat :=
  let n := word b i
  let data := b.extract (4*i+4) (4*i+4+n)
  ((String.fromUTF8? data).get!, i + 1 + (n+3)/4)

private def binder (n : Nat) : BinderInfo :=
  match n with
  | 0 => .default
  | 1 => .implicit
  | 2 => .strictImplicit
  | 3 => .instImplicit
  | _ => panic! "bad binder"

private def indices {α : Type} [Inhabited α]
    (b : ByteArray) (i : Nat) (a : Array α) : List α × Nat :=
  let n := word b i
  ((List.range n).map fun j => a[word b (i+j+1)]!, i + n + 1)

private def inductiveAt (b : ByteArray) (i : Nat) (ns : Array Name)
    (es : Array Expr) : Declaration × Nat :=
  let (params, k) := indices b (i+4) ns
  let count := word b k
  let cs : List Constructor := (List.range count).map fun j =>
    ⟨ns[word b (k+2*j+1)]!, es[word b (k+2*j+2)]!⟩
  let ty := ⟨ns[word b (i+1)]!, es[word b (i+2)]!, cs⟩
  (.inductDecl params (word b (i+3)) [ty] false, k+2*count+1)

private def ordinaryAt (b : ByteArray) (i : Nat) (ns : Array Name)
    (es : Array Expr) : Declaration × Nat :=
  let (params, k) := indices b (i+5) ns
  let (group, j) := indices b k ns
  let val : ConstantVal := ⟨ns[word b (i+1)]!, params, es[word b (i+2)]!⟩
  let body := es[word b (i+3)]!
  let hints : ReducibilityHints :=
    match word b (i+4) with
    | 0 => .opaque
    | 1 => .abbrev
    | h+2 => .regular h.toUInt32
  let d : Declaration :=
    match word b i with
    | 17 => .thmDecl ⟨val, body, group⟩
    | 18 => .defnDecl ⟨val, body, hints, .safe, group⟩
    | 19 => .opaqueDecl ⟨val, body, false, group⟩
    | _ => panic! "bad declaration"
  (d,j)

def load (file : System.FilePath) : CoreM Unit := do
  let b ← IO.FS.readBinFile file
  let w := word b
  let mut ns : Array Name := #[.anonymous]
  let mut ls : Array Level := #[.zero]
  let mut es : Array Expr := #[]
  let mut i := 0
  let mut doneCount := 0
  while i*4 < b.size do
    let tag := w i
    let a := w (i+1)
    match tag with
    | 0 =>
      let (s,j) := getString b (i+2)
      ns := ns.push (.str ns[a]! s)
      i := j
    | 1 =>
      ns := ns.push (.num ns[a]! (w (i+2)))
      i := i+3
    | 2 =>
      ls := ls.push (.param ns[a]!)
      i := i+2
    | 3 =>
      ls := ls.push (.succ ls[a]!)
      i := i+2
    | 4 | 5 =>
      let x := ls[w (i+2)]!
      ls := ls.push (if tag == 4 then .max ls[a]! x else .imax ls[a]! x)
      i := i+3
    | 6 =>
      es := es.push (.app es[a]! es[w (i+2)]!)
      i := i+3
    | 7 =>
      let (us,j) := indices b (i+2) ls
      es := es.push (.const ns[a]! us)
      i := j
    | 8 =>
      es := es.push (.bvar a)
      i := i+2
    | 9 =>
      es := es.push (.sort ls[a]!)
      i := i+2
    | 10 | 11 =>
      let k := binder (w (i+4))
      let ty := es[w (i+2)]!
      let body := es[w (i+3)]!
      es := es.push (if tag == 10 then .lam ns[a]! ty body k else .forallE ns[a]! ty body k)
      i := i+5
    | 12 =>
      es := es.push (.letE ns[a]! es[w (i+2)]! es[w (i+3)]! es[w (i+4)]! (w (i+5) == 1))
      i := i+6
    | 13 =>
      es := es.push (.proj ns[a]! (w (i+2)) es[w (i+3)]!)
      i := i+4
    | 14 | 15 =>
      let (s,j) := getString b (i+1)
      es := es.push (.lit (if tag == 14 then .natVal s.toNat?.get! else .strVal s))
      i := j
    | 16 | 17 | 18 | 19 =>
      let (d,j) := if tag == 16 then inductiveAt b i ns es else ordinaryAt b i ns es
      match (← getEnv).addDeclCore 0 65536 d none (doCheck := true) with
      | .error e => throwKernelException e
      | .ok env => setEnv env
      i := j
      doneCount := doneCount + 1
      if doneCount % 2000 == 0 then
        IO.println s!"{doneCount} checked, last {ns[a]!}"
    | _ => throwError "bad tag {tag} at word {i}"
  unless i*4 == b.size do throwError "invalid length"
  logInfo m!"Checked {doneCount} declarations, {es.size} expressions, {ns.size-1} names"

end LVII.Replay
