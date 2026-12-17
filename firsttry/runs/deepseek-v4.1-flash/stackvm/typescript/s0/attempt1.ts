import * as fs from "fs";

type Instr =
  | { op: "push"; n: bigint }
  | { op: "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over" | "drop" | "print" | "ret" | "halt" }
  | { op: "jmp" | "jz" | "call"; label: string };

interface ParsedProgram {
  instrs: Instr[];
  labels: Map<string, number>;
}

function parseProgram(src: string): ParsedProgram | string {
  const lines = src.split(/\r?\n/);
  const labels = new Map<string, number>();
  const rawInstrs: { line: string; }[] = [];
  const labelRe = /^([A-Za-z_][A-Za-z0-9_]*):$/;

  // First pass: collect labels and instruction lines
  const instrLines: string[] = [];
  // We need to know instruction index for each label. Labels point at next instruction.
  // We'll build instrs array in order, and labels map to instrs.length at time of definition.
  // But we also need to detect duplicate labels first (before bad instruction checks).
  const dupCheck = new Set<string>();
  let duplicate = false;

  // Collect raw lines with label info
  type Raw = { kind: "label"; name: string } | { kind: "instr"; text: string };
  const raws: Raw[] = [];
  for (const rawLine of lines) {
    let line = rawLine;
    const hashIdx = line.indexOf("#");
    if (hashIdx >= 0) line = line.slice(0, hashIdx);
    line = line.trim();
    if (line === "") continue;
    const m = labelRe.exec(line);
    if (m) {
      const name = m[1];
      if (dupCheck.has(name)) duplicate = true;
      else dupCheck.add(name);
      raws.push({ kind: "label", name });
    } else {
      raws.push({ kind: "instr", text: line });
    }
  }

  if (duplicate) return "ERR duplicate label";

  // Second pass: assign instruction indices to labels
  const instrTexts: string[] = [];
  for (const r of raws) {
    if (r.kind === "label") {
      labels.set(r.name, instrTexts.length);
    } else {
      instrTexts.push(r.text);
    }
  }

  // Parse instructions
  const instrs: Instr[] = [];
  const intRe = /^-?\d+$/;

  for (const text of instrTexts) {
    const parts = text.split(/\s+/);
    const op = parts[0];
    const operands = parts.slice(1);
    switch (op) {
      case "push": {
        if (operands.length !== 1) return "ERR bad instruction";
        if (!intRe.test(operands[0])) return "ERR bad instruction";
        instrs.push({ op: "push", n: BigInt(operands[0]) });
        break;
      }
      case "add": case "sub": case "mul": case "div": case "mod":
      case "lt": case "eq": case "dup": case "swap": case "over":
      case "drop": case "print": case "ret": case "halt": {
        if (operands.length !== 0) return "ERR bad instruction";
        instrs.push({ op: op as any });
        break;
      }
      case "jmp": case "jz": case "call": {
        if (operands.length !== 1) return "ERR bad instruction";
        // label name must be valid? The spec doesn't say operand format must be label-shaped,
        // just that it refers to a label. We'll accept any non-space token.
        instrs.push({ op: op as any, label: operands[0] });
        break;
      }
      default:
        return "ERR bad instruction";
    }
  }

  // Check labels referenced exist
  for (const ins of instrs) {
    if (ins.op === "jmp" || ins.op === "jz" || ins.op === "call") {
      if (!labels.has(ins.label)) return "ERR unknown label";
    }
  }

  return { instrs, labels };
}

function run(prog: ParsedProgram): string {
  const out: string[] = [];
  const stack: bigint[] = [];
  const callStack: number[] = [];
  const { instrs, labels } = prog;

  let pc = 0;
  let steps = 0;
  const STEP_LIMIT = 100000;

  const underflow = () => { out.push("ERR stack underflow"); return true; };

  while (true) {
    if (pc >= instrs.length) break;
    if (steps >= STEP_LIMIT) {
      out.push("ERR step limit");
      return out.join("\n") + "\n";
    }
    steps++;

    const ins = instrs[pc];
    let nextPc = pc + 1;

    switch (ins.op) {
      case "push":
        stack.push(ins.n);
        break;
      case "add": {
        if (stack.length < 2) { underflow(); return out.join("\n") + "\n"; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a + b);
        break;
      }
      case "sub": {
        if (stack.length < 2) { underflow(); return out.join("\n") + "\n"; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a - b);
        break;
      }
      case "mul": {
        if (stack.length < 2) { underflow(); return out.join("\n") + "\n"; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a * b);
        break;
      }
      case "div": {
        if (stack.length < 2) { underflow(); return out.join("\n") + "\n"; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        if (b === 0n) { out.push("ERR division by zero"); return out.join("\n") + "\n"; }
        stack.push(a / b);
        break;
      }
      case "mod": {
        if (stack.length < 2) { underflow(); return out.join("\n") + "\n"; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        if (b === 0n) { out.push("ERR division by zero"); return out.join("\n") + "\n"; }
        stack.push(a % b);
        break;
      }
      case "lt": {
        if (stack.length < 2) { underflow(); return out.join("\n") + "\n"; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a < b ? 1n : 0n);
        break;
      }
      case "eq": {
        if (stack.length < 2) { underflow(); return out.join("\n") + "\n"; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a === b ? 1n : 0n);
        break;
      }
      case "dup": {
        if (stack.length < 1) { underflow(); return out.join("\n") + "\n"; }
        stack.push(stack[stack.length - 1]);
        break;
      }
      case "swap": {
        if (stack.length < 2) { underflow(); return out.join("\n") + "\n"; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(b);
        stack.push(a);
        break;
      }
      case "over": {
        if (stack.length < 2) { underflow(); return out.join("\n") + "\n"; }
        stack.push(stack[stack.length - 2]);
        break;
      }
      case "drop": {
        if (stack.length < 1) { underflow(); return out.join("\n") + "\n"; }
        stack.pop();
        break;
      }
      case "print": {
        if (stack.length < 1) { underflow(); return out.join("\n") + "\n"; }
        out.push(stack.pop()!.toString());
        break;
      }
      case "jmp":
        nextPc = labels.get(ins.label)!;
        break;
      case "jz": {
        if (stack.length < 1) { underflow(); return out.join("\n") + "\n"; }
        const v = stack.pop()!;
        if (v === 0n) nextPc = labels.get(ins.label)!;
        break;
      }
      case "call": {
        if (callStack.length >= 1000) {
          out.push("ERR call depth");
          return out.join("\n") + "\n";
        }
        callStack.push(pc + 1);
        nextPc = labels.get(ins.label)!;
        break;
      }
      case "ret": {
        if (callStack.length === 0) {
          out.push("ERR return without call");
          return out.join("\n") + "\n";
        }
        nextPc = callStack.pop()!;
        break;
      }
      case "halt":
        return out.join("\n") + (out.length ? "\n" : "");
    }
    pc = nextPc;
  }

  return out.join("\n") + (out.length ? "\n" : "");
}

function main(): void {
  const src = fs.readFileSync(0, "utf8");
  const parsed = parseProgram(src);
  if (typeof parsed === "string") {
    process.stdout.write(parsed + "\n");
    return;
  }
  const result = run(parsed);
  process.stdout.write(result);
}

main();
