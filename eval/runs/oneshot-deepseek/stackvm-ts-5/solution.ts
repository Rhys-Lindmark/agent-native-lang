type Instr =
  | { op: "push"; n: bigint }
  | { op: "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over" | "drop" | "print" | "ret" | "halt" }
  | { op: "jmp" | "jz" | "call"; label: string };

const labelRe = /^([A-Za-z_][A-Za-z0-9_]*):$/;
const intRe = /^-?\d+$/;

function main(): void {
  const decoder = new TextDecoder();
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = Deno.stdin.readSync(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let totalLen = 0;
  for (const c of chunks) totalLen += c.length;
  const all = new Uint8Array(totalLen);
  let off = 0;
  for (const c of chunks) { all.set(c, off); off += c.length; }
  const input = decoder.decode(all);

  const lines = input.split("\n");

  const labels = new Map<string, number>();
  const instrs: Instr[] = [];
  const rawInstrs: { line: string; idx: number }[] = [];

  // First pass: strip comments, parse labels and raw instructions
  for (const rawLine of lines) {
    let line = rawLine;
    const hashIdx = line.indexOf("#");
    if (hashIdx >= 0) line = line.slice(0, hashIdx);
    line = line.trim();
    if (line === "") continue;

    const lm = labelRe.exec(line);
    if (lm) {
      const name = lm[1];
      if (labels.has(name)) {
        console.log("ERR duplicate label");
        return;
      }
      labels.set(name, instrs.length);
      continue;
    }
    rawInstrs.push({ line, idx: instrs.length });
    instrs.push({ op: "halt" });
  }

  // Second pass: parse instructions
  for (const { line, idx } of rawInstrs) {
    const parts = line.split(/\s+/);
    const op = parts[0];
    const args = parts.slice(1);
    let instr: Instr | null = null;

    switch (op) {
      case "push": {
        if (args.length !== 1 || !intRe.test(args[0])) {
          console.log("ERR bad instruction");
          return;
        }
        instr = { op: "push", n: BigInt(args[0]) };
        break;
      }
      case "add": case "sub": case "mul": case "div": case "mod":
      case "lt": case "eq": case "dup": case "swap": case "over":
      case "drop": case "print": case "ret": case "halt": {
        if (args.length !== 0) {
          console.log("ERR bad instruction");
          return;
        }
        instr = { op } as Instr;
        break;
      }
      case "jmp": case "jz": case "call": {
        if (args.length !== 1) {
          console.log("ERR bad instruction");
          return;
        }
        instr = { op, label: args[0] } as Instr;
        break;
      }
      default:
        console.log("ERR bad instruction");
        return;
    }
    instrs[idx] = instr;
  }

  // Third pass: validate labels referenced
  for (const instr of instrs) {
    if (instr.op === "jmp" || instr.op === "jz" || instr.op === "call") {
      if (!labels.has(instr.label)) {
        console.log("ERR unknown label");
        return;
      }
    }
  }

  // Execution
  const stack: bigint[] = [];
  const callStack: number[] = [];
  let pc = 0;
  let steps = 0;
  const out: string[] = [];

  const fail = (msg: string): void => {
    if (out.length > 0) console.log(out.join("\n"));
    console.log(msg);
  };

  while (true) {
    if (pc < 0 || pc >= instrs.length) break;
    steps++;
    if (steps > 100000) {
      fail("ERR step limit");
      return;
    }
    const instr = instrs[pc];

    const need = (n: number): boolean => {
      if (stack.length < n) {
        fail("ERR stack underflow");
        return false;
      }
      return true;
    };

    switch (instr.op) {
      case "push":
        stack.push(instr.n);
        pc++;
        break;
      case "add": {
        if (!need(2)) return;
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a + b);
        pc++;
        break;
      }
      case "sub": {
        if (!need(2)) return;
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a - b);
        pc++;
        break;
      }
      case "mul": {
        if (!need(2)) return;
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a * b);
        pc++;
        break;
      }
      case "div": {
        if (!need(2)) return;
        const b = stack.pop()!;
        const a = stack.pop()!;
        if (b === 0n) { fail("ERR division by zero"); return; }
        stack.push(a / b);
        pc++;
        break;
      }
      case "mod": {
        if (!need(2)) return;
        const b = stack.pop()!;
        const a = stack.pop()!;
        if (b === 0n) { fail("ERR division by zero"); return; }
        stack.push(a % b);
        pc++;
        break;
      }
      case "lt": {
        if (!need(2)) return;
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a < b ? 1n : 0n);
        pc++;
        break;
      }
      case "eq": {
        if (!need(2)) return;
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a === b ? 1n : 0n);
        pc++;
        break;
      }
      case "dup": {
        if (!need(1)) return;
        stack.push(stack[stack.length - 1]);
        pc++;
        break;
      }
      case "swap": {
        if (!need(2)) return;
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(b);
        stack.push(a);
        pc++;
        break;
      }
      case "over": {
        if (!need(2)) return;
        stack.push(stack[stack.length - 2]);
        pc++;
        break;
      }
      case "drop": {
        if (!need(1)) return;
        stack.pop();
        pc++;
        break;
      }
      case "print": {
        if (!need(1)) return;
        out.push(stack.pop()!.toString());
        pc++;
        break;
      }
      case "jmp":
        pc = labels.get(instr.label)!;
        break;
      case "jz": {
        if (!need(1)) return;
        const v = stack.pop()!;
        if (v === 0n) pc = labels.get(instr.label)!;
        else pc++;
        break;
      }
      case "call": {
        if (callStack.length >= 1000) { fail("ERR call depth"); return; }
        callStack.push(pc + 1);
        pc = labels.get(instr.label)!;
        break;
      }
      case "ret": {
        if (callStack.length === 0) { fail("ERR return without call"); return; }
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

main();
