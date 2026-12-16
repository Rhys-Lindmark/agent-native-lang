type Instr =
  | { op: "push"; n: bigint }
  | { op: "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over" | "drop" | "print" | "ret" | "halt" }
  | { op: "jmp" | "jz" | "call"; label: string };

interface ParsedInstr {
  instr: Instr;
  line: number;
}

function isLabelLine(line: string): { name: string } | null {
  const m = /^([A-Za-z_][A-Za-z0-9_]*):$/.exec(line);
  if (m) return { name: m[1] };
  return null;
}

function main() {
  const text = new TextDecoder().decode(Deno.readAllSync(Deno.stdin));
  const lines = text.split("\n");

  // Strip comments and whitespace
  const stripped: string[] = [];
  for (const raw of lines) {
    let line = raw;
    const hashIdx = line.indexOf("#");
    if (hashIdx >= 0) line = line.slice(0, hashIdx);
    line = line.trim();
    stripped.push(line);
  }

  // First pass: collect labels and instructions
  interface RawInstr {
    op: string;
    args: string[];
    line: number;
  }
  const rawInstrs: RawInstr[] = [];
  const labels = new Map<string, number>();
  let duplicateLabel = false;

  for (let i = 0; i < stripped.length; i++) {
    const line = stripped[i];
    if (line === "") continue;
    const lab = isLabelLine(line);
    if (lab) {
      if (labels.has(lab.name)) {
        duplicateLabel = true;
      } else {
        labels.set(lab.name, rawInstrs.length);
      }
      continue;
    }
    const parts = line.split(/\s+/);
    const op = parts[0];
    const args = parts.slice(1);
    rawInstrs.push({ op, args, line: i + 1 });
  }

  if (duplicateLabel) {
    Deno.stdout.writeSync(new TextEncoder().encode("ERR duplicate label\n"));
    return;
  }

  // Second pass: validate instructions
  const instrs: Instr[] = [];
  const validOps = new Set([
    "push", "add", "sub", "mul", "div", "mod", "lt", "eq",
    "dup", "swap", "over", "drop", "print",
    "jmp", "jz", "call", "ret", "halt",
  ]);

  const checkInt = (s: string): bigint | null => {
    if (!/^-?\d+$/.test(s)) return null;
    try {
      return BigInt(s);
    } catch {
      return null;
    }
  };

  for (const ri of rawInstrs) {
    const { op, args } = ri;
    if (!validOps.has(op)) {
      Deno.stdout.writeSync(new TextEncoder().encode("ERR bad instruction\n"));
      return;
    }
    switch (op) {
      case "push": {
        if (args.length !== 1) {
          Deno.stdout.writeSync(new TextEncoder().encode("ERR bad instruction\n"));
          return;
        }
        const n = checkInt(args[0]);
        if (n === null) {
          Deno.stdout.writeSync(new TextEncoder().encode("ERR bad instruction\n"));
          return;
        }
        instrs.push({ op: "push", n });
        break;
      }
      case "add": case "sub": case "mul": case "div": case "mod":
      case "lt": case "eq": case "dup": case "swap": case "over":
      case "drop": case "print": case "ret": case "halt":
        if (args.length !== 0) {
          Deno.stdout.writeSync(new TextEncoder().encode("ERR bad instruction\n"));
          return;
        }
        instrs.push({ op } as Instr);
        break;
      case "jmp": case "jz": case "call":
        if (args.length !== 1) {
          Deno.stdout.writeSync(new TextEncoder().encode("ERR bad instruction\n"));
          return;
        }
        instrs.push({ op, label: args[0] } as Instr);
        break;
    }
  }

  // Check labels
  for (const ins of instrs) {
    if (ins.op === "jmp" || ins.op === "jz" || ins.op === "call") {
      if (!labels.has(ins.label)) {
        Deno.stdout.writeSync(new TextEncoder().encode("ERR unknown label\n"));
        return;
      }
    }
  }

  // Execute
  const out: string[] = [];
  const flush = () => {
    if (out.length > 0) {
      Deno.stdout.writeSync(new TextEncoder().encode(out.join("")));
      out.length = 0;
    }
  };

  const stack: bigint[] = [];
  const callStack: number[] = [];
  let pc = 0;
  let steps = 0;
  const STEP_LIMIT = 100000;

  const err = (msg: string) => {
    flush();
    Deno.stdout.writeSync(new TextEncoder().encode(msg + "\n"));
  };

  const underflow = () => {
    err("ERR stack underflow");
    return true;
  };

  while (true) {
    if (pc < 0 || pc >= instrs.length) {
      flush();
      return;
    }
    if (steps >= STEP_LIMIT) {
      err("ERR step limit");
      return;
    }
    steps++;
    const ins = instrs[pc];
    switch (ins.op) {
      case "push":
        stack.push(ins.n);
        pc++;
        break;
      case "add": case "sub": case "mul": case "div": case "mod": case "lt": case "eq": {
        if (stack.length < 2) { if (underflow()) return; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        let r: bigint;
        switch (ins.op) {
          case "add": r = a + b; break;
          case "sub": r = a - b; break;
          case "mul": r = a * b; break;
          case "div": {
            if (b === 0n) { err("ERR division by zero"); return; }
            r = a / b; // BigInt division truncates toward zero
            break;
          }
          case "mod": {
            if (b === 0n) { err("ERR division by zero"); return; }
            r = a % b; // BigInt remainder has sign of dividend
            break;
          }
          case "lt": r = a < b ? 1n : 0n; break;
          case "eq": r = a === b ? 1n : 0n; break;
          default: throw new Error("unreachable");
        }
        stack.push(r);
        pc++;
        break;
      }
      case "dup": {
        if (stack.length < 1) { if (underflow()) return; }
        stack.push(stack[stack.length - 1]);
        pc++;
        break;
      }
      case "swap": {
        if (stack.length < 2) { if (underflow()) return; }
        const n = stack.length;
        const tmp = stack[n - 1];
        stack[n - 1] = stack[n - 2];
        stack[n - 2] = tmp;
        pc++;
        break;
      }
      case "over": {
        if (stack.length < 2) { if (underflow()) return; }
        stack.push(stack[stack.length - 2]);
        pc++;
        break;
      }
      case "drop": {
        if (stack.length < 1) { if (underflow()) return; }
        stack.pop();
        pc++;
        break;
      }
      case "print": {
        if (stack.length < 1) { if (underflow()) return; }
        out.push(stack.pop()!.toString() + "\n");
        pc++;
        break;
      }
      case "jmp":
        pc = labels.get(ins.label)!;
        break;
      case "jz": {
        if (stack.length < 1) { if (underflow()) return; }
        const v = stack.pop()!;
        if (v === 0n) {
          pc = labels.get(ins.label)!;
        } else {
          pc++;
        }
        break;
      }
      case "call": {
        if (callStack.length >= 1000) {
          err("ERR call depth");
          return;
        }
        callStack.push(pc + 1);
        pc = labels.get(ins.label)!;
        break;
      }
      case "ret": {
        if (callStack.length === 0) {
          err("ERR return without call");
          return;
        }
        pc = callStack.pop()!;
        break;
      }
      case "halt":
        flush();
        return;
    }
  }
}

main();
