// Stack machine interpreter for Deno 2, strict mode.

type Instr =
  | { op: "push"; n: bigint }
  | { op: "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over" | "drop" | "print" | "ret" | "halt" }
  | { op: "jmp" | "jz" | "call"; label: string };

interface Program {
  instrs: Instr[];
  labels: Map<string, number>;
}

class ProgramError extends Error {}

function fail(msg: string): never {
  throw new ProgramError(msg);
}

function parseProgram(source: string): Program {
  const rawLines = source.split("\n");
  const labelDefs: { name: string; line: number }[] = [];
  const instrLines: { text: string; line: number }[] = [];

  for (let i = 0; i < rawLines.length; i++) {
    let line = rawLines[i];
    const hash = line.indexOf("#");
    if (hash >= 0) line = line.slice(0, hash);
    line = line.trim();
    if (line === "") continue;

    // Check for label definition: name:
    const labelMatch = /^([A-Za-z_][A-Za-z0-9_]*):$/.exec(line);
    if (labelMatch) {
      labelDefs.push({ name: labelMatch[1], line: i });
      continue;
    }
    instrLines.push({ text: line, line: i });
  }

  // Check duplicate labels first
  const seen = new Set<string>();
  for (const { name } of labelDefs) {
    if (seen.has(name)) fail("ERR duplicate label");
    seen.add(name);
  }

  // Assign label -> instruction index
  // We need to know instruction index for each label. Labels point to "next instruction".
  // Reconstruct: process lines in order, tracking instruction index.
  const labels = new Map<string, number>();
  const instrs: Instr[] = [];

  // We'll re-walk raw lines to properly interleave labels and instructions.
  const labelAtInstr = new Map<number, string[]>(); // instr index -> labels defined there
  // Actually simpler: walk original lines, keep counter.
  let instrIdx = 0;
  // Map from original line number to instruction index (for labels)
  const lineToInstrIdx = new Map<number, number>();
  // First pass: compute instr index for each line that is an instruction
  {
    let idx = 0;
    for (let i = 0; i < rawLines.length; i++) {
      let line = rawLines[i];
      const hash = line.indexOf("#");
      if (hash >= 0) line = line.slice(0, hash);
      line = line.trim();
      if (line === "") continue;
      const labelMatch = /^([A-Za-z_][A-Za-z0-9_]*):$/.exec(line);
      if (labelMatch) {
        lineToInstrIdx.set(i, idx);
        continue;
      }
      lineToInstrIdx.set(i, idx);
      idx++;
    }
  }

  for (const { name, line } of labelDefs) {
    labels.set(name, lineToInstrIdx.get(line)!);
  }

  // Now parse instructions
  for (const { text } of instrLines) {
    const parts = text.split(/\s+/);
    const op = parts[0];
    const args = parts.slice(1);

    const needArgs = (n: number): void => {
      if (args.length !== n) fail("ERR bad instruction");
    };

    switch (op) {
      case "push": {
        needArgs(1);
        const s = args[0];
        if (!/^-?\d+$/.test(s)) fail("ERR bad instruction");
        instrs.push({ op: "push", n: BigInt(s) });
        break;
      }
      case "add": case "sub": case "mul": case "div": case "mod":
      case "lt": case "eq":
      case "dup": case "swap": case "over": case "drop":
      case "print": case "ret": case "halt": {
        needArgs(0);
        instrs.push({ op: op as Instr["op"] } as Instr);
        break;
      }
      case "jmp": case "jz": case "call": {
        needArgs(1);
        const label = args[0];
        if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(label)) fail("ERR bad instruction");
        instrs.push({ op: op as "jmp" | "jz" | "call", label });
        break;
      }
      default:
        fail("ERR bad instruction");
    }
  }

  // Check unknown labels
  for (const ins of instrs) {
    if (ins.op === "jmp" || ins.op === "jz" || ins.op === "call") {
      if (!labels.has(ins.label)) fail("ERR unknown label");
    }
  }

  return { instrs, labels };
}

function run(prog: Program, write: (s: string) => void): void {
  const stack: bigint[] = [];
  const callStack: number[] = [];
  let pc = 0;
  let steps = 0;
  const instrs = prog.instrs;
  const labels = prog.labels;

  const pop = (): bigint => {
    if (stack.length === 0) fail("ERR stack underflow");
    return stack.pop()!;
  };
  const peek = (depth: number): bigint => {
    if (stack.length <= depth) fail("ERR stack underflow");
    return stack[stack.length - 1 - depth];
  };

  while (true) {
    if (pc >= instrs.length) break;
    steps++;
    if (steps > 100000) fail("ERR step limit");

    const ins = instrs[pc];
    switch (ins.op) {
      case "push": stack.push(ins.n); pc++; break;
      case "add": { const b = pop(); const a = pop(); stack.push(a + b); pc++; break; }
      case "sub": { const b = pop(); const a = pop(); stack.push(a - b); pc++; break; }
      case "mul": { const b = pop(); const a = pop(); stack.push(a * b); pc++; break; }
      case "div": {
        const b = pop(); const a = pop();
        if (b === 0n) fail("ERR division by zero");
        stack.push(a / b); pc++; break;
      }
      case "mod": {
        const b = pop(); const a = pop();
        if (b === 0n) fail("ERR division by zero");
        stack.push(a % b); pc++; break;
      }
      case "lt": { const b = pop(); const a = pop(); stack.push(a < b ? 1n : 0n); pc++; break; }
      case "eq": { const b = pop(); const a = pop(); stack.push(a === b ? 1n : 0n); pc++; break; }
      case "dup": { const a = peek(0); stack.push(a); pc++; break; }
      case "swap": {
        const b = pop(); const a = pop();
        stack.push(b); stack.push(a); pc++; break;
      }
      case "over": { const a = peek(1); stack.push(a); pc++; break; }
      case "drop": { pop(); pc++; break; }
      case "print": { const v = pop(); write(v.toString() + "\n"); pc++; break; }
      case "jmp": pc = labels.get(ins.label)!; break;
      case "jz": { const v = pop(); if (v === 0n) pc = labels.get(ins.label)!; else pc++; break; }
      case "call": {
        if (callStack.length >= 1000) fail("ERR call depth");
        callStack.push(pc + 1);
        pc = labels.get(ins.label)!;
        break;
      }
      case "ret": {
        if (callStack.length === 0) fail("ERR return without call");
        pc = callStack.pop()!;
        break;
      }
      case "halt": return;
    }
  }
}

async function main(): Promise<void> {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = await Deno.stdin.read(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const all = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) { all.set(c, off); off += c.length; }
  const source = new TextDecoder().decode(all);

  const encoder = new TextEncoder();
  const write = (s: string): void => {
    Deno.stdout.writeSync(encoder.encode(s));
  };

  let prog: Program;
  try {
    prog = parseProgram(source);
  } catch (e) {
    if (e instanceof ProgramError) {
      write(e.message + "\n");
      return;
    }
    throw e;
  }

  try {
    run(prog, write);
  } catch (e) {
    if (e instanceof ProgramError) {
      write(e.message + "\n");
      return;
    }
    throw e;
  }
}

await main();
