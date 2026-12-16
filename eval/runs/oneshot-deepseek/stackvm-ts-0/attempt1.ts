type Instr =
  | { op: "push"; n: bigint }
  | { op: "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over" | "drop" | "print" | "ret" | "halt" }
  | { op: "jmp" | "jz" | "call"; label: string };

class Underflow extends Error { constructor() { super("stack underflow"); } }
class DivZero extends Error { constructor() { super("division by zero"); } }
class RetNoCall extends Error { constructor() { super("return without call"); } }
class CallDepth extends Error { constructor() { super("call depth"); } }
class StepLimit extends Error { constructor() { super("step limit"); } }

function isLabelDef(line: string): string | null {
  const m = /^([A-Za-z_][A-Za-z0-9_]*):$/.exec(line);
  return m ? m[1] : null;
}

function parseIntStrict(s: string): bigint | null {
  if (!/^-?[0-9]+$/.test(s)) return null;
  return BigInt(s);
}

function main() {
  const raw = Deno.readTextFileSync ? "" : "";
  // read all stdin
  let input = "";
  const buf = new Uint8Array(65536);
  while (true) {
    const n = Deno.stdin.readSync(buf);
    if (n === null) break;
    input += new TextDecoder().decode(buf.subarray(0, n));
  }

  const lines = input.split("\n");
  const labelSet = new Set<string>();
  const duplicateLabel = (() => {
    for (const rawLine of lines) {
      let line = rawLine;
      const hash = line.indexOf("#");
      if (hash >= 0) line = line.slice(0, hash);
      line = line.trim();
      if (line === "") continue;
      const lbl = isLabelDef(line);
      if (lbl !== null) {
        if (labelSet.has(lbl)) return true;
        labelSet.add(lbl);
      }
    }
    return false;
  })();

  if (duplicateLabel) {
    Deno.stdout.writeSync(new TextEncoder().encode("ERR duplicate label\n"));
    return;
  }

  // Second pass: build instructions with labels
  const instructions: Instr[] = [];
  const labels = new Map<string, number>();
  const pendingRefs: { instrIdx: number; label: string }[] = [];

  for (const rawLine of lines) {
    let line = rawLine;
    const hash = line.indexOf("#");
    if (hash >= 0) line = line.slice(0, hash);
    line = line.trim();
    if (line === "") continue;
    const lbl = isLabelDef(line);
    if (lbl !== null) {
      labels.set(lbl, instructions.length);
      continue;
    }
    const parts = line.split(/\s+/);
    const op = parts[0];
    const args = parts.slice(1);
    const idx = instructions.length;
    switch (op) {
      case "push": {
        if (args.length !== 1) { badInstr(); return; }
        const n = parseIntStrict(args[0]);
        if (n === null) { badInstr(); return; }
        instructions.push({ op: "push", n });
        break;
      }
      case "add": case "sub": case "mul": case "div": case "mod":
      case "lt": case "eq": case "dup": case "swap": case "over":
      case "drop": case "print": case "ret": case "halt": {
        if (args.length !== 0) { badInstr(); return; }
        instructions.push({ op: op as any });
        break;
      }
      case "jmp": case "jz": case "call": {
        if (args.length !== 1) { badInstr(); return; }
        instructions.push({ op: op as any, label: args[0] });
        pendingRefs.push({ instrIdx: idx, label: args[0] });
        break;
      }
      default:
        badInstr(); return;
    }
  }

  for (const ref of pendingRefs) {
    if (!labels.has(ref.label)) {
      Deno.stdout.writeSync(new TextEncoder().encode("ERR unknown label\n"));
      return;
    }
  }

  // Resolve labels
  const resolved: { op: string; arg?: bigint; target?: number }[] = instructions.map((ins) => {
    if (ins.op === "push") return { op: "push", arg: ins.n };
    if (ins.op === "jmp" || ins.op === "jz" || ins.op === "call") {
      return { op: ins.op, target: labels.get(ins.label)! };
    }
    return { op: ins.op };
  });

  // Execute
  const out: string[] = [];
  const stack: bigint[] = [];
  const callStack: number[] = [];
  let pc = 0;
  let steps = 0;

  const writeOut = () => {
    if (out.length > 0) Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + "\n"));
  };

  const fail = (msg: string) => {
    writeOut();
    Deno.stdout.writeSync(new TextEncoder().encode("ERR " + msg + "\n"));
  };

  while (true) {
    if (pc >= resolved.length) break;
    steps++;
    if (steps > 100000) { fail("step limit"); return; }
    const ins = resolved[pc];
    try {
      switch (ins.op) {
        case "push":
          stack.push(ins.arg!);
          pc++;
          break;
        case "add": {
          if (stack.length < 2) throw new Underflow();
          const b = stack.pop()!; const a = stack.pop()!;
          stack.push(a + b); pc++;
          break;
        }
        case "sub": {
          if (stack.length < 2) throw new Underflow();
          const b = stack.pop()!; const a = stack.pop()!;
          stack.push(a - b); pc++;
          break;
        }
        case "mul": {
          if (stack.length < 2) throw new Underflow();
          const b = stack.pop()!; const a = stack.pop()!;
          stack.push(a * b); pc++;
          break;
        }
        case "div": {
          if (stack.length < 2) throw new Underflow();
          const b = stack.pop()!; const a = stack.pop()!;
          if (b === 0n) throw new DivZero();
          stack.push(a / b); pc++;
          break;
        }
        case "mod": {
          if (stack.length < 2) throw new Underflow();
          const b = stack.pop()!; const a = stack.pop()!;
          if (b === 0n) throw new DivZero();
          stack.push(a % b); pc++;
          break;
        }
        case "lt": {
          if (stack.length < 2) throw new Underflow();
          const b = stack.pop()!; const a = stack.pop()!;
          stack.push(a < b ? 1n : 0n); pc++;
          break;
        }
        case "eq": {
          if (stack.length < 2) throw new Underflow();
          const b = stack.pop()!; const a = stack.pop()!;
          stack.push(a === b ? 1n : 0n); pc++;
          break;
        }
        case "dup": {
          if (stack.length < 1) throw new Underflow();
          stack.push(stack[stack.length - 1]); pc++;
          break;
        }
        case "swap": {
          if (stack.length < 2) throw new Underflow();
          const b = stack.pop()!; const a = stack.pop()!;
          stack.push(b); stack.push(a); pc++;
          break;
        }
        case "over": {
          if (stack.length < 2) throw new Underflow();
          stack.push(stack[stack.length - 2]); pc++;
          break;
        }
        case "drop": {
          if (stack.length < 1) throw new Underflow();
          stack.pop(); pc++;
          break;
        }
        case "print": {
          if (stack.length < 1) throw new Underflow();
          out.push(stack.pop()!.toString());
          pc++;
          break;
        }
        case "jmp":
          pc = ins.target!;
          break;
        case "jz": {
          if (stack.length < 1) throw new Underflow();
          const v = stack.pop()!;
          if (v === 0n) pc = ins.target!;
          else pc++;
          break;
        }
        case "call": {
          if (callStack.length >= 1000) throw new CallDepth();
          callStack.push(pc + 1);
          pc = ins.target!;
          break;
        }
        case "ret": {
          if (callStack.length === 0) throw new RetNoCall();
          pc = callStack.pop()!;
          break;
        }
        case "halt":
          writeOut();
          return;
      }
    } catch (e) {
      if (e instanceof Underflow) { fail("stack underflow"); return; }
      if (e instanceof DivZero) { fail("division by zero"); return; }
      if (e instanceof RetNoCall) { fail("return without call"); return; }
      if (e instanceof CallDepth) { fail("call depth"); return; }
      if (e instanceof StepLimit) { fail("step limit"); return; }
      throw e;
    }
  }
  writeOut();
}

function badInstr() {
  Deno.stdout.writeSync(new TextEncoder().encode("ERR bad instruction\n"));
}

main();
