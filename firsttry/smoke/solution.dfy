import opened Std.Wrappers
import Std.FileIO

method Main() {
  var r := Std.FileIO.ReadBytesFromFile("/dev/stdin");
  if r.Failure? {
    print "0\n";
    return;
  }
  var bytes := r.value;
  var total: int := 0;
  var cur: int := 0;
  var neg := false;
  var inNum := false;
  var i := 0;
  while i < |bytes|
    invariant 0 <= i <= |bytes|
  {
    var b := bytes[i] as int;
    if b == 45 {
      neg := true;
    } else if 48 <= b <= 57 {
      cur := cur * 10 + (b - 48);
      inNum := true;
    } else if b == 10 {
      if inNum {
        total := total + (if neg then -cur else cur);
      }
      cur := 0;
      neg := false;
      inNum := false;
    }
    i := i + 1;
  }
  if inNum {
    total := total + (if neg then -cur else cur);
  }
  print total, "\n";
}
