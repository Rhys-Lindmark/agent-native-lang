type Instr = {
  op: string;
  args: string[];
  line: number;
};

type Label = {
  name: string;
  pos: number;
};

function isLabelLine(line: string): { name: string } | null {
  const m = /^([A-Za-z_][A-Za-z0-9_]*):$/.exec(line);
  if (m) return { name: m[1] };
  return null;
}

function isInteger(s: string): boolean {
  return /^-?\d+$/.test(s);
}

const validOps: Record<string, number> = {
  push: 1,
  add: 0,
  sub: 0,
  mul: 0,
  div: 0,
  mod: 0,
  lt: 0,
  eq: 0,
  dup: 0,
  swap: 0,
  over: 0,
  drop: 0,
  print: 0,
  jmp: 1,
  jz: 1,
  call: 1,
  ret: 0,
  halt: 0,
};

const jumpOps = new Set(["jmp", "jz", "call"]);

async function readAllStdin(): Promise<string> {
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
  for (const c of chunks) {
    all.set(c, off);
    off += c.length;
  }
  return new TextDecoder().decode(all);
}

async function main() {
  const input = await readAllStdin();
  const rawLines = input.split("\n");

  const lines: string[] = [];
  for (const raw of rawLines) {
    let line = raw;
    const hashIdx = line.indexOf("#");
    if (hashIdx >= 0) line = line.slice(0, hashIdx);
    line = line.trim();
    if (line.length === 0) continue;
    lines.push(line);
  }

  const labels: Label[] = [];
  const instrs: Instr[] = [];
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    const lbl = isLabelLine(line);
    if (lbl) {
      labels.push({ name: lbl.name, pos: instrs.length });
      continue;
    }
    const parts = line.split(/\s+/);
    instrs.push({ op: parts[0], args: parts.slice(1), line: i });
  }

  const labelMap = new Map<string, number>();
  for (const l of labels) {
    if (labelMap.has(l.name)) {
      console.log("ERR duplicate label");
      return;
    }
    labelMap.set(l.name, l.pos);
  }

  for (const instr of instrs) {
    const expected = validOps[instr.op];
    if (expected === undefined || instr.args.length !== expected) {
      console.log("ERR bad instruction");
      return;
    }
    if (instr.op === "push" && !isInteger(instr.args[0])) {
      console.log("ERR bad instruction");
      return;
    }
  }
  for (const instr of instrs) {
    if (jumpOps.has(instr.op)) {
      if (!labelMap.has(instr.args[0])) {
        console.log("ERR unknown label");
        return;
      }
    }
  }

  const stack: bigint[] = [];
  const callStack: number[] = [];
  let pc = 0;
  let steps = 0;
  const out: string[] = [];

  function pop(): bigint | null {
    if (stack.length === 0) return null;
    return stack.pop()!;
  }

  while (true) {
    if (pc >= instrs.length) break;
    steps++;
    if (steps > 100000) {
      out.push("ERR step limit");
      break;
    }
    const instr = instrs[pc];
    const op = instr.op;
    let jumped = false;

    switch (op) {
      case "push":
        stack.push(BigInt(instr.args[0]));
        break;
      case "add": {
        const b = pop();
        if (b === null) { out.push("ERR stack underflow"); pc = -1; break; }
        const a = pop();
        if (a === null) { out.push("ERR stack underflow"); pc = -1; break; }
        stack.push(a + b);
        break;
      }
      case "sub": {
        const b = pop();
        if (b === null) { out.push("ERR stack underflow"); pc = -1; break; }
        const a = pop();
        if (a === null) { out.push("ERR stack underflow"); pc = -1; break; }
        stack.push(a - b);
        break;
      }
      case "mul": {
        const b = pop();
        if (b === null) { out.push("ERR stack underflow"); pc = -1; break; }
        const a = pop();
        if (a === null) { out.push("ERR stack underflow"); pc = -1; break; }
        stack.push(a * b);
        break;
      }
      case "div": {
        const b = pop();
        if (b === null) { out.push("ERR stack underflow"); pc = -1; break; }
        const a = pop();
        if (a === null) { out.push("ERR stack underflow"); pc = -1; break; }
        if (b === 0n) { out.push("ERR division by zero"); pc = -1; break; }
        stack.push(a / b);
        break;
      }
      case "mod": {
        const b = pop();
        if (b === null) { out.push("ERR stack underflow"); pc = -1; break; }
        const a = pop();
        if (a === null) { out.push("ERR stack underflow"); pc = -1; break; }
        if (b === 0n) { out.push("ERR division by zero"); pc = -1; break; }
        stack.push(a % b);
        break;
      }
      case "lt": {
        const b = pop();
        if (b === null) { out.push("ERR stack underflow"); pc = -1; break; }
        const a = pop();
        if (a === null) { out.push("ERR stack underflow"); pc = -1; break; }
        stack.push(a < b ? 1n : 0n);
        break;
      }
      case "eq": {
        const b = pop();
        if (b === null) { out.push("ERR stack underflow"); pc = -1; break; }
        const a = pop();
        if (a === null) { out.push("ERR stack underflow"); pc = -1; break; }
        stack.push(a === b ? 1n : 0n);
        break;
      }
      case "dup": {
        if (stack.length === 0) { out.push("ERR stack underflow"); pc = -1; break; }
        stack.push(stack[stack.length - 1]);
        break;
      }
      case "swap": {
        if (stack.length < 2) { out.push("ERR stack underflow"); pc = -1; break; }
        const n = stack.length;
        const tmp = stack[n - 1];
        stack[n - 1] = stack[n - 2];
        stack[n - 2] = tmp;
        break;
      }
      case "over": {
        if (stack.length < 2) { out.push("ERR stack underflow"); pc = -1; break; }
        stack.push(stack[stack.length - 2]);
        break;
      }
      case "drop": {
        if (stack.length === 0) { out.push("ERR stack underflow"); pc = -1; break; }
        stack.pop();
        break;
      }
      case "print": {
        const v = pop();
        if (v === null) { out.push("ERR stack underflow"); pc = -1; break; }
        out.push(v.toString());
        break;
      }
      case "jmp": {
        pc = labelMap.get(instr.args[0])!;
        jumped = true;
        break;
      }
      case "jz": {
        const v = pop();
        if (v === null) { out.push("ERR stack underflow"); pc = -1; break; }
        if (v === 0n) {
          pc = labelMap.get(instr.args[0])!;
          jumped = true;
        }
        break;
      }
      case "call": {
        if (callStack.length >= 1000) { out.push("ERR call depth"); pc = -1; break; }
        callStack.push(pc + 1);
        pc = labelMap.get(instr.args[0])!;
        jumped = true;
        break;
      }
      case "ret": {
        if (callStack.length === 0) { out.push("ERR return without call"); pc = -1; break; }
        pc = callStack.pop()!;
        jumped = true;
        break;
      }
      case "halt": {
        pc = -1;
        break;
      }
    }

    if (pc === -1) break;
    if (!jumped) pc++;
  }

  if (out.length > 0) {
    console.log(out.join("\n"));
  }
}

await main();
