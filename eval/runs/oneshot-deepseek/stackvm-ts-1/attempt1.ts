// Stack machine interpreter
// Reads program from stdin, executes, writes stdout.

const raw = await new Response(Deno.stdin.readable).text();
const lines = raw.split("\n");

type Instr = { op: string; arg?: string; line: number };
type Label = { name: string; index: number };

// Strip comments and whitespace
type ParsedLine =
  | { kind: "label"; name: string; line: number }
  | { kind: "instr"; text: string; line: number };

const parsed: ParsedLine[] = [];
for (let i = 0; i < lines.length; i++) {
  let line = lines[i];
  const hashIdx = line.indexOf("#");
  if (hashIdx >= 0) line = line.slice(0, hashIdx);
  line = line.trim();
  if (line === "") continue;

  // Check if it's a label: name: (entire line)
  const labelMatch = /^([A-Za-z_][A-Za-z0-9_]*):$/.exec(line);
  if (labelMatch) {
    parsed.push({ kind: "label", name: labelMatch[1], line: i + 1 });
  } else {
    parsed.push({ kind: "instr", text: line, line: i + 1 });
  }
}

// Build label map and instruction list
const labels = new Map<string, number>();
const instrs: Instr[] = [];

for (const p of parsed) {
  if (p.kind === "label") {
    if (labels.has(p.name)) {
      console.log("ERR duplicate label");
      Deno.exit(0);
    }
    labels.set(p.name, instrs.length);
  } else {
    const parts = p.text.split(/\s+/);
    const op = parts[0];
    const arg = parts.length > 1 ? parts[1] : undefined;
    const extra = parts.length > 2;
    instrs.push({ op, arg: extra ? parts.slice(1).join(" ") : arg, line: p.line });
  }
}

// Validate instructions
function isInt(s: string): boolean {
  return /^-?[0-9]+$/.test(s);
}

const jumpOps = new Set(["jmp", "jz", "call"]);
const noArgOps = new Set(["add", "sub", "mul", "div", "mod", "lt", "eq", "dup", "swap", "over", "drop", "print", "ret", "halt"]);

for (const ins of instrs) {
  const op = ins.op;
  if (op === "push") {
    if (ins.arg === undefined || ins.arg.includes(" ") || !isInt(ins.arg)) {
      console.log("ERR bad instruction");
      Deno.exit(0);
    }
  } else if (jumpOps.has(op)) {
    if (ins.arg === undefined || ins.arg.includes(" ") || !/^[A-Za-z_][A-Za-z0-9_]*$/.test(ins.arg)) {
      console.log("ERR bad instruction");
      Deno.exit(0);
    }
  } else if (noArgOps.has(op)) {
    if (ins.arg !== undefined) {
      console.log("ERR bad instruction");
      Deno.exit(0);
    }
  } else {
    console.log("ERR bad instruction");
    Deno.exit(0);
  }
}

// Check unknown labels
for (const ins of instrs) {
  if (jumpOps.has(ins.op)) {
    if (!labels.has(ins.arg!)) {
      console.log("ERR unknown label");
      Deno.exit(0);
    }
  }
}

// Execute
const stack: bigint[] = [];
const callStack: number[] = [];
let pc = 0;
let steps = 0;
const out: string[] = [];

function pop(): bigint | null {
  if (stack.length === 0) return null;
  return stack.pop()!;
}

function fail(msg: string): never {
  if (out.length > 0) Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + "\n"));
  console.log(msg);
  Deno.exit(0);
}

while (pc < instrs.length) {
  if (steps >= 100000) {
    fail("ERR step limit");
  }
  steps++;
  const ins = instrs[pc];
  const op = ins.op;
  switch (op) {
    case "push": {
      stack.push(BigInt(ins.arg!));
      pc++;
      break;
    }
    case "add": {
      const b = pop(); const a = pop();
      if (b === null || a === null) fail("ERR stack underflow");
      stack.push(a + b);
      pc++;
      break;
    }
    case "sub": {
      const b = pop(); const a = pop();
      if (b === null || a === null) fail("ERR stack underflow");
      stack.push(a - b);
      pc++;
      break;
    }
    case "mul": {
      const b = pop(); const a = pop();
      if (b === null || a === null) fail("ERR stack underflow");
      stack.push(a * b);
      pc++;
      break;
    }
    case "div": {
      const b = pop(); const a = pop();
      if (b === null || a === null) fail("ERR stack underflow");
      if (b === 0n) fail("ERR division by zero");
      stack.push(a / b);
      pc++;
      break;
    }
    case "mod": {
      const b = pop(); const a = pop();
      if (b === null || a === null) fail("ERR stack underflow");
      if (b === 0n) fail("ERR division by zero");
      stack.push(a % b);
      pc++;
      break;
    }
    case "lt": {
      const b = pop(); const a = pop();
      if (b === null || a === null) fail("ERR stack underflow");
      stack.push(a < b ? 1n : 0n);
      pc++;
      break;
    }
    case "eq": {
      const b = pop(); const a = pop();
      if (b === null || a === null) fail("ERR stack underflow");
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
      const n = stack.length;
      const t = stack[n - 1];
      stack[n - 1] = stack[n - 2];
      stack[n - 2] = t;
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
      const v = pop();
      if (v === null) fail("ERR stack underflow");
      pc++;
      break;
    }
    case "print": {
      const v = pop();
      if (v === null) fail("ERR stack underflow");
      out.push(v.toString());
      pc++;
      break;
    }
    case "jmp": {
      pc = labels.get(ins.arg!)!;
      break;
    }
    case "jz": {
      const v = pop();
      if (v === null) fail("ERR stack underflow");
      if (v === 0n) {
        pc = labels.get(ins.arg!)!;
      } else {
        pc++;
      }
      break;
    }
    case "call": {
      if (callStack.length >= 1000) fail("ERR call depth");
      callStack.push(pc + 1);
      pc = labels.get(ins.arg!)!;
      break;
    }
    case "ret": {
      if (callStack.length === 0) fail("ERR return without call");
      pc = callStack.pop()!;
      break;
    }
    case "halt": {
      if (out.length > 0) Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + "\n"));
      Deno.exit(0);
    }
    default: {
      // Should not happen due to validation
      fail("ERR bad instruction");
    }
  }
}

if (out.length > 0) Deno.stdout.writeSync(new TextEncoder().encode(out.join("\n") + "\n"));
