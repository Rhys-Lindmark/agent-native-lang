type Op =
  | { op: "push"; n: bigint }
  | { op: "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over" | "drop" | "print" | "ret" | "halt" }
  | { op: "jmp" | "jz" | "call"; label: string };

interface Program {
  instrs: Op[];
  labels: Map<string, number>;
}

function lexAndParse(src: string): Program {
  const lines = src.split("\n");
  const instrs: Op[] = [];
  const labels = new Map<string, number>();
  const labelDefs: { name: string; line: number }[] = [];

  // First pass: collect label definitions and raw instruction lines
  interface RawLine { text: string; lineNo: number }
  const rawInstrs: RawLine[] = [];

  for (let i = 0; i < lines.length; i++) {
    let line = lines[i];
    const hashIdx = line.indexOf("#");
    if (hashIdx >= 0) line = line.slice(0, hashIdx);
    line = line.trim();
    if (line === "") continue;

    // Check if it's a label definition: name:
    const labelMatch = /^([A-Za-z_][A-Za-z0-9_]*):$/.exec(line);
    if (labelMatch) {
      labelDefs.push({ name: labelMatch[1], line: i + 1 });
      continue;
    }
    // Could also be "name: instruction"? Task says "A line `name:`" defines label.
    // So only pure label lines. But what about "name: push 1"? Task says label line is `name:`.
    // We'll treat only exact `name:` as label.
    rawInstrs.push({ text: line, lineNo: i + 1 });
  }

  // Check duplicate labels
  const seen = new Set<string>();
  for (const ld of labelDefs) {
    if (seen.has(ld.name)) {
      throw new Error("ERR duplicate label");
    }
    seen.add(ld.name);
  }

  // Now we need to assign instruction indices. But labels point to "next instruction".
  // We need to process lines in order, tracking instruction count.
  // Re-scan original lines to build instrs with label positions.
  // Reset and do a single pass assigning indices.
  const instrsFinal: Op[] = [];
  const labelsFinal = new Map<string, number>();

  for (let i = 0; i < lines.length; i++) {
    let line = lines[i];
    const hashIdx = line.indexOf("#");
    if (hashIdx >= 0) line = line.slice(0, hashIdx);
    line = line.trim();
    if (line === "") continue;

    const labelMatch = /^([A-Za-z_][A-Za-z0-9_]*):$/.exec(line);
    if (labelMatch) {
      // Duplicate check already done
      labelsFinal.set(labelMatch[1], instrsFinal.length);
      continue;
    }

    // Parse instruction
    const parts = line.split(/\s+/);
    const opcode = parts[0];
    const operands = parts.slice(1);

    let op: Op;
    switch (opcode) {
      case "push": {
        if (operands.length !== 1) throw new Error("ERR bad instruction");
        const nStr = operands[0];
        if (!/^-?\d+$/.test(nStr)) throw new Error("ERR bad instruction");
        op = { op: "push", n: BigInt(nStr) };
        break;
      }
      case "add": case "sub": case "mul": case "div": case "mod":
      case "lt": case "eq": case "dup": case "swap": case "over":
      case "drop": case "print": case "ret": case "halt": {
        if (operands.length !== 0) throw new Error("ERR bad instruction");
        op = { op: opcode } as Op;
        break;
      }
      case "jmp": case "jz": case "call": {
        if (operands.length !== 1) throw new Error("ERR bad instruction");
        op = { op: opcode, label: operands[0] } as Op;
        break;
      }
      default:
        throw new Error("ERR bad instruction");
    }
    instrsFinal.push(op);
  }

  // Check unknown labels
  for (const ins of instrsFinal) {
    if (ins.op === "jmp" || ins.op === "jz" || ins.op === "call") {
      if (!labelsFinal.has(ins.label)) {
        throw new Error("ERR unknown label");
      }
    }
  }

  return { instrs: instrsFinal, labels: labelsFinal };
}

function run(prog: Program): void {
  const stack: bigint[] = [];
  const callStack: number[] = [];
  const out: string[] = [];
  let pc = 0;
  let steps = 0;
  const STEP_LIMIT = 100000;

  const fail = (msg: string): never => {
    if (out.length > 0) {
      // Output already accumulated; we'll print at end
    }
    // Print output so far then error
    // We'll throw a special object to signal
    throw { runtime: msg, out };
  };

  const need = (n: number) => {
    if (stack.length < n) throw { runtime: "ERR stack underflow", out };
  };

  try {
    while (pc < prog.instrs.length) {
      if (steps >= STEP_LIMIT) {
        throw { runtime: "ERR step limit", out };
      }
      steps++;
      const ins = prog.instrs[pc];
      switch (ins.op) {
        case "push":
          stack.push(ins.n);
          pc++;
          break;
        case "add": {
          need(2);
          const b = stack.pop()!;
          const a = stack.pop()!;
          stack.push(a + b);
          pc++;
          break;
        }
        case "sub": {
          need(2);
          const b = stack.pop()!;
          const a = stack.pop()!;
          stack.push(a - b);
          pc++;
          break;
        }
        case "mul": {
          need(2);
          const b = stack.pop()!;
          const a = stack.pop()!;
          stack.push(a * b);
          pc++;
          break;
        }
        case "div": {
          need(2);
          const b = stack.pop()!;
          const a = stack.pop()!;
          if (b === 0n) throw { runtime: "ERR division by zero", out };
          stack.push(a / b);
          pc++;
          break;
        }
        case "mod": {
          need(2);
          const b = stack.pop()!;
          const a = stack.pop()!;
          if (b === 0n) throw { runtime: "ERR division by zero", out };
          stack.push(a % b);
          pc++;
          break;
        }
        case "lt": {
          need(2);
          const b = stack.pop()!;
          const a = stack.pop()!;
          stack.push(a < b ? 1n : 0n);
          pc++;
          break;
        }
        case "eq": {
          need(2);
          const b = stack.pop()!;
          const a = stack.pop()!;
          stack.push(a === b ? 1n : 0n);
          pc++;
          break;
        }
        case "dup": {
          need(1);
          stack.push(stack[stack.length - 1]);
          pc++;
          break;
        }
        case "swap": {
          need(2);
          const b = stack.pop()!;
          const a = stack.pop()!;
          stack.push(b);
          stack.push(a);
          pc++;
          break;
        }
        case "over": {
          need(2);
          stack.push(stack[stack.length - 2]);
          pc++;
          break;
        }
        case "drop": {
          need(1);
          stack.pop();
          pc++;
          break;
        }
        case "print": {
          need(1);
          out.push(stack.pop()!.toString());
          pc++;
          break;
        }
        case "jmp": {
          pc = prog.labels.get(ins.label)!;
          break;
        }
        case "jz": {
          need(1);
          const v = stack.pop()!;
          if (v === 0n) {
            pc = prog.labels.get(ins.label)!;
          } else {
            pc++;
          }
          break;
        }
        case "call": {
          if (callStack.length >= 1000) {
            throw { runtime: "ERR call depth", out };
          }
          callStack.push(pc + 1);
          pc = prog.labels.get(ins.label)!;
          break;
        }
        case "ret": {
          if (callStack.length === 0) {
            throw { runtime: "ERR return without call", out };
          }
          pc = callStack.pop()!;
          break;
        }
        case "halt": {
          pc = prog.instrs.length;
          break;
        }
      }
    }
    // Normal end
    if (out.length > 0) {
      Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + "\n"));
    }
  } catch (e) {
    if (e && typeof e === "object" && "runtime" in e) {
      const err = e as { runtime: string; out: string[] };
      const parts: string[] = [];
      if (err.out.length > 0) parts.push(err.out.join("\n"));
      parts.push(err.runtime);
      Deno.stdout.writeSync(new TextEncoder().encode(parts.join("\n") + "\n"));
    } else {
      throw e;
    }
  }
}

function main(): void {
  const src = new TextDecoder().decode(Deno.readAllSync(Deno.stdin));
  let prog: Program;
  try {
    prog = lexAndParse(src);
  } catch (e) {
    if (e instanceof Error) {
      Deno.stdout.writeSync(new TextEncoder().encode(e.message + "\n"));
      return;
    }
    throw e;
  }
  run(prog);
}

main();
