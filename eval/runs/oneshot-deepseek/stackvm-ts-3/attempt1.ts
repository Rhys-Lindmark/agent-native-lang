// Stack machine interpreter for Deno 2, strict TypeScript.

type Instr =
  | { op: "push"; n: bigint }
  | { op: "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over" | "drop" | "print" | "ret" | "halt" }
  | { op: "jmp" | "jz" | "call"; label: string };

interface ParsedProgram {
  instrs: Instr[];
  labels: Map<string, number>;
}

const input = await new Response(Deno.stdin.readable).text();

function parse(input: string): ParsedProgram | string {
  const lines = input.split(/\r?\n/);
  const instrs: Instr[] = [];
  const labels = new Map<string, number>();
  const labelDefs: string[] = [];

  for (const rawLine of lines) {
    const hashIdx = rawLine.indexOf("#");
    const line = (hashIdx >= 0 ? rawLine.slice(0, hashIdx) : rawLine).trim();
    if (line === "") continue;

    // Check label definition: name:
    const labelMatch = /^([A-Za-z_][A-Za-z0-9_]*):$/.exec(line);
    if (labelMatch) {
      labelDefs.push(labelMatch[1]);
      labels.set(labelMatch[1], instrs.length);
      continue;
    }

    const parts = line.split(/\s+/);
    const op = parts[0];
    const args = parts.slice(1);

    const need = (n: number): boolean => args.length === n;
    const bad = (): string => "ERR bad instruction";

    switch (op) {
      case "push": {
        if (!need(1)) return bad();
        const s = args[0];
        if (!/^-?\d+$/.test(s)) return bad();
        instrs.push({ op: "push", n: BigInt(s) });
        break;
      }
      case "add": case "sub": case "mul": case "div": case "mod":
      case "lt": case "eq": case "dup": case "swap": case "over":
      case "drop": case "print": case "ret": case "halt": {
        if (!need(0)) return bad();
        instrs.push({ op } as Instr);
        break;
      }
      case "jmp": case "jz": case "call": {
        if (!need(1)) return bad();
        const label = args[0];
        if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(label)) return bad();
        instrs.push({ op, label } as Instr);
        break;
      }
      default:
        return bad();
    }
  }

  // duplicate label check
  const seen = new Set<string>();
  for (const l of labelDefs) {
    if (seen.has(l)) return "ERR duplicate label";
    seen.add(l);
  }

  // unknown label check
  for (const ins of instrs) {
    if (ins.op === "jmp" || ins.op === "jz" || ins.op === "call") {
      if (!labels.has(ins.label)) return "ERR unknown label";
    }
  }

  return { instrs, labels };
}

const parsed = parse(input);
if (typeof parsed === "string") {
  console.log(parsed);
} else {
  run(parsed);
}

function run(prog: ParsedProgram): void {
  const stack: bigint[] = [];
  const callStack: number[] = [];
  const out: string[] = [];
  let pc = 0;
  let steps = 0;

  const fail = (msg: string): never => {
    if (out.length > 0) console.log(out.join("\n"));
    console.log(msg);
    Deno.exit(0);
  };

  const pop = (): bigint => {
    if (stack.length === 0) fail("ERR stack underflow");
    return stack.pop()!;
  };

  while (true) {
    if (pc < 0 || pc >= prog.instrs.length) break;
    if (steps >= 100000) fail("ERR step limit");
    steps++;

    const ins = prog.instrs[pc];
    switch (ins.op) {
      case "push":
        stack.push(ins.n);
        pc++;
        break;
      case "add": {
        const b = pop(); const a = pop();
        stack.push(a + b);
        pc++;
        break;
      }
      case "sub": {
        const b = pop(); const a = pop();
        stack.push(a - b);
        pc++;
        break;
      }
      case "mul": {
        const b = pop(); const a = pop();
        stack.push(a * b);
        pc++;
        break;
      }
      case "div": {
        const b = pop(); const a = pop();
        if (b === 0n) fail("ERR division by zero");
        stack.push(a / b); // BigInt division truncates toward zero
        pc++;
        break;
      }
      case "mod": {
        const b = pop(); const a = pop();
        if (b === 0n) fail("ERR division by zero");
        // remainder with sign of a
        let r = a % b;
        if (r !== 0n && ((r < 0n) !== (a < 0n))) r = -r;
        stack.push(r);
        pc++;
        break;
      }
      case "lt": {
        const b = pop(); const a = pop();
        stack.push(a < b ? 1n : 0n);
        pc++;
        break;
      }
      case "eq": {
        const b = pop(); const a = pop();
        stack.push(a === b ? 1n : 0n);
        pc++;
        break;
      }
      case "dup": {
        if (stack.length < 1) fail("ERR stack underflow");
        stack.push(stack[stack.length - 1]);
        pc++;
        break;
      }
      case "swap": {
        if (stack.length < 2) fail("ERR stack underflow");
        const b = stack.pop()!; const a = stack.pop()!;
        stack.push(b); stack.push(a);
        pc++;
        break;
      }
      case "over": {
        if (stack.length < 2) fail("ERR stack underflow");
        stack.push(stack[stack.length - 2]);
        pc++;
        break;
      }
      case "drop": {
        pop();
        pc++;
        break;
      }
      case "print": {
        const v = pop();
        out.push(v.toString());
        pc++;
        break;
      }
      case "jmp": {
        pc = prog.labels.get(ins.label)!;
        break;
      }
      case "jz": {
        const v = pop();
        if (v === 0n) pc = prog.labels.get(ins.label)!;
        else pc++;
        break;
      }
      case "call": {
        if (callStack.length >= 1000) fail("ERR call depth");
        callStack.push(pc + 1);
        pc = prog.labels.get(ins.label)!;
        break;
      }
      case "ret": {
        if (callStack.length === 0) fail("ERR return without call");
        pc = callStack.pop()!;
        break;
      }
      case "halt":
        if (out.length > 0) console.log(out.join("\n"));
        return;
    }
  }

  if (out.length > 0) console.log(out.join("\n"));
}
