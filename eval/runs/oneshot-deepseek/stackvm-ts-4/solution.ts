type Op =
  | { kind: "push"; n: bigint }
  | { kind: "add" } | { kind: "sub" } | { kind: "mul" }
  | { kind: "div" } | { kind: "mod" }
  | { kind: "lt" } | { kind: "eq" }
  | { kind: "dup" } | { kind: "swap" } | { kind: "over" } | { kind: "drop" }
  | { kind: "print" }
  | { kind: "jmp"; label: string }
  | { kind: "jz"; label: string }
  | { kind: "call"; label: string }
  | { kind: "ret" }
  | { kind: "halt" };

function isLabelLine(line: string): string | null {
  const m = /^([A-Za-z_][A-Za-z0-9_]*):$/.exec(line);
  return m ? m[1] : null;
}

function isValidInt(s: string): boolean {
  return /^-?\d+$/.test(s);
}

function readStdinSync(): string {
  const chunks: Uint8Array[] = [];
  const buf = new Uint8Array(65536);
  while (true) {
    const n = Deno.stdin.readSync(buf);
    if (n === null) break;
    chunks.push(buf.slice(0, n));
  }
  let total = 0;
  for (const c of chunks) total += c.length;
  const all = new Uint8Array(total);
  let off = 0;
  for (const c of chunks) { all.set(c, off); off += c.length; }
  return new TextDecoder().decode(all);
}

function main() {
  const text = readStdinSync();
  const rawLines = text.split("\n");

  type ParsedLine = { type: "label"; name: string } | { type: "instr"; text: string };
  const parsed: ParsedLine[] = [];
  for (const raw of rawLines) {
    let line = raw;
    const hashIdx = line.indexOf("#");
    if (hashIdx >= 0) line = line.slice(0, hashIdx);
    line = line.trim();
    if (line === "") continue;
    const lbl = isLabelLine(line);
    if (lbl !== null) {
      parsed.push({ type: "label", name: lbl });
    } else {
      parsed.push({ type: "instr", text: line });
    }
  }

  const labels = new Map<string, number>();
  const instrs: string[] = [];
  for (const p of parsed) {
    if (p.type === "label") {
      if (labels.has(p.name)) {
        Deno.stdout.writeSync(new TextEncoder().encode("ERR duplicate label\n"));
        return;
      }
      labels.set(p.name, instrs.length);
    } else {
      instrs.push(p.text);
    }
  }

  const ops: Op[] = [];
  for (const text of instrs) {
    const parts = text.split(/\s+/);
    const opcode = parts[0];
    const args = parts.slice(1);
    let op: Op | null = null;
    switch (opcode) {
      case "push":
        if (args.length !== 1 || !isValidInt(args[0])) {
          Deno.stdout.writeSync(new TextEncoder().encode("ERR bad instruction\n"));
          return;
        }
        op = { kind: "push", n: BigInt(args[0]) };
        break;
      case "add": case "sub": case "mul": case "div": case "mod":
      case "lt": case "eq": case "dup": case "swap": case "over":
      case "drop": case "print": case "ret": case "halt":
        if (args.length !== 0) {
          Deno.stdout.writeSync(new TextEncoder().encode("ERR bad instruction\n"));
          return;
        }
        op = { kind: opcode } as Op;
        break;
      case "jmp": case "jz": case "call":
        if (args.length !== 1) {
          Deno.stdout.writeSync(new TextEncoder().encode("ERR bad instruction\n"));
          return;
        }
        op = { kind: opcode, label: args[0] } as Op;
        break;
      default:
        Deno.stdout.writeSync(new TextEncoder().encode("ERR bad instruction\n"));
        return;
    }
    ops.push(op);
  }

  for (const op of ops) {
    if (op.kind === "jmp" || op.kind === "jz" || op.kind === "call") {
      if (!labels.has(op.label)) {
        Deno.stdout.writeSync(new TextEncoder().encode("ERR unknown label\n"));
        return;
      }
    }
  }

  const stack: bigint[] = [];
  const callStack: number[] = [];
  let pc = 0;
  let steps = 0;
  const out: string[] = [];
  const flush = () => {
    if (out.length > 0) {
      Deno.stdout.writeSync(new TextEncoder().encode(out.join("")));
      out.length = 0;
    }
  };
  const fail = (msg: string) => {
    out.push(msg + "\n");
    flush();
  };

  const need = (n: number): boolean => {
    if (stack.length < n) {
      fail("ERR stack underflow");
      return false;
    }
    return true;
  };

  while (true) {
    if (pc < 0 || pc >= ops.length) break;
    steps++;
    if (steps > 100000) {
      fail("ERR step limit");
      return;
    }
    const op = ops[pc];
    pc++;
    switch (op.kind) {
      case "push": stack.push(op.n); break;
      case "add": {
        if (!need(2)) return;
        const b = stack.pop()!; const a = stack.pop()!;
        stack.push(a + b); break;
      }
      case "sub": {
        if (!need(2)) return;
        const b = stack.pop()!; const a = stack.pop()!;
        stack.push(a - b); break;
      }
      case "mul": {
        if (!need(2)) return;
        const b = stack.pop()!; const a = stack.pop()!;
        stack.push(a * b); break;
      }
      case "div": {
        if (!need(2)) return;
        const b = stack.pop()!; const a = stack.pop()!;
        if (b === 0n) { fail("ERR division by zero"); return; }
        stack.push(a / b); break;
      }
      case "mod": {
        if (!need(2)) return;
        const b = stack.pop()!; const a = stack.pop()!;
        if (b === 0n) { fail("ERR division by zero"); return; }
        stack.push(a % b); break;
      }
      case "lt": {
        if (!need(2)) return;
        const b = stack.pop()!; const a = stack.pop()!;
        stack.push(a < b ? 1n : 0n); break;
      }
      case "eq": {
        if (!need(2)) return;
        const b = stack.pop()!; const a = stack.pop()!;
        stack.push(a === b ? 1n : 0n); break;
      }
      case "dup": {
        if (!need(1)) return;
        stack.push(stack[stack.length - 1]); break;
      }
      case "swap": {
        if (!need(2)) return;
        const n = stack.length;
        const t = stack[n - 1]; stack[n - 1] = stack[n - 2]; stack[n - 2] = t;
        break;
      }
      case "over": {
        if (!need(2)) return;
        stack.push(stack[stack.length - 2]); break;
      }
      case "drop": {
        if (!need(1)) return;
        stack.pop(); break;
      }
      case "print": {
        if (!need(1)) return;
        out.push(stack.pop()!.toString() + "\n");
        flush();
        break;
      }
      case "jmp": pc = labels.get(op.label)!; break;
      case "jz": {
        if (!need(1)) return;
        const v = stack.pop()!;
        if (v === 0n) pc = labels.get(op.label)!;
        break;
      }
      case "call": {
        if (callStack.length >= 1000) { fail("ERR call depth"); return; }
        callStack.push(pc);
        pc = labels.get(op.label)!;
        break;
      }
      case "ret": {
        if (callStack.length === 0) { fail("ERR return without call"); return; }
        pc = callStack.pop()!;
        break;
      }
      case "halt":
        flush();
        return;
    }
  }
  flush();
}

main();
