const text: string = new TextDecoder().decode(await new Response(Deno.stdin.readable).arrayBuffer());

type Ins = { op: string; args: string[] };
const prog: Ins[] = [];
const labels = new Map<string, number>();
let dup = false;
for (const raw of text.split("\n")) {
  const h = raw.indexOf("#");
  const line = (h >= 0 ? raw.slice(0, h) : raw).trim();
  if (line === "") continue;
  if (/^[A-Za-z_][A-Za-z0-9_]*:$/.test(line)) {
    const name = line.slice(0, -1);
    if (labels.has(name)) dup = true;
    else labels.set(name, prog.length);
    continue;
  }
  const parts = line.split(/\s+/);
  prog.push({ op: parts[0], args: parts.slice(1) });
}

function validate(): string | null {
  if (dup) return "ERR duplicate label";
  const zero = new Set(["add", "sub", "mul", "div", "mod", "lt", "eq", "dup", "swap", "over", "drop", "print", "ret", "halt"]);
  const jumps = new Set(["jmp", "jz", "call"]);
  for (const { op, args } of prog) {
    if (zero.has(op)) {
      if (args.length !== 0) return "ERR bad instruction";
    } else if (op === "push") {
      if (args.length !== 1 || !/^-?\d+$/.test(args[0])) return "ERR bad instruction";
    } else if (jumps.has(op)) {
      if (args.length !== 1) return "ERR bad instruction";
      if (!labels.has(args[0])) return "ERR unknown label";
    } else return "ERR bad instruction";
  }
  return null;
}

const out: string[] = [];
const verr = validate();
if (verr !== null) {
  console.log(verr);
} else {
  const st: bigint[] = [];
  const calls: number[] = [];
  let pc = 0;
  let steps = 0;
  let err: string | null = null;
  const need = (n: number): boolean => {
    if (st.length < n) { err = "ERR stack underflow"; return false; }
    return true;
  };
  while (pc < prog.length) {
    if (steps >= 100000) { err = "ERR step limit"; break; }
    steps++;
    const { op, args } = prog[pc];
    pc++;
    if (op === "push") st.push(BigInt(args[0]));
    else if (op === "add" || op === "sub" || op === "mul" || op === "div" || op === "mod" || op === "lt" || op === "eq") {
      if (!need(2)) break;
      const b = st.pop()!;
      const a = st.pop()!;
      if (op === "add") st.push(a + b);
      else if (op === "sub") st.push(a - b);
      else if (op === "mul") st.push(a * b);
      else if (op === "lt") st.push(a < b ? 1n : 0n);
      else if (op === "eq") st.push(a === b ? 1n : 0n);
      else {
        if (b === 0n) { err = "ERR division by zero"; break; }
        st.push(op === "div" ? a / b : a % b);
      }
    } else if (op === "dup") {
      if (!need(1)) break;
      st.push(st[st.length - 1]);
    } else if (op === "swap") {
      if (!need(2)) break;
      const b = st.pop()!;
      const a = st.pop()!;
      st.push(b, a);
    } else if (op === "over") {
      if (!need(2)) break;
      st.push(st[st.length - 2]);
    } else if (op === "drop") {
      if (!need(1)) break;
      st.pop();
    } else if (op === "print") {
      if (!need(1)) break;
      out.push(st.pop()!.toString());
    } else if (op === "jmp") {
      pc = labels.get(args[0])!;
    } else if (op === "jz") {
      if (!need(1)) break;
      if (st.pop()! === 0n) pc = labels.get(args[0])!;
    } else if (op === "call") {
      if (calls.length >= 1000) { err = "ERR call depth"; break; }
      calls.push(pc);
      pc = labels.get(args[0])!;
    } else if (op === "ret") {
      if (calls.length === 0) { err = "ERR return without call"; break; }
      pc = calls.pop()!;
    } else if (op === "halt") break;
  }
  if (err !== null) out.push(err);
  if (out.length > 0) console.log(out.join("\n"));
}
