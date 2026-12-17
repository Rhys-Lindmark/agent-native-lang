partial def loop (h : IO.FS.Stream) (acc : Int) : IO Int := do
  let line ← h.getLine
  if line.isEmpty then
    return acc
  let digits := (line.toList.filter (fun c => c != '\n' && c != '\r' && c != ' ')).asString
  match digits.toInt? with
  | some n => loop h (acc + n)
  | none => loop h acc

def main : IO Unit := do
  let stdin ← IO.getStdin
  let total ← loop stdin 0
  IO.println total
