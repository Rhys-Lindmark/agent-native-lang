// Stack-machine interpreter: reads a program from stdin, writes output to stdout.

type Instr = { op: string; args: string[] };

type Parsed =
  | { ok: false; error: string }
  | { ok: true; instrs: Instr[]; labels: Map<string, number> };

class RunError extends Error {}

const LABEL_RE = /^([A-Za-z_][A-Za-z0-9_]*):$/;
const INT_RE = /^-?[0-9]+$/;
const MAX_CALL_DEPTH = 1000;
const MAX_STEPS = 100000;

const NO_ARG_OPS = new Set([
  "add", "sub", "mul", "div", "mod", "lt", "eq",
  "dup", "swap", "over", "drop", "print",
  "ret", "halt",
]);
const LABEL_OPS = new Set(["jmp", "jz", "call"]);

function parseProgram(text: string): Parsed {
  const labels = new Map<string, number>();
  const instrs: Instr[] = [];

  for (const raw of text.split("\n")) {
    const hash = raw.indexOf("#");
    const line = (hash >= 0 ? raw.slice(0, hash) : raw).trim();
    if (line === "") continue;

    const lm = LABEL_RE.exec(line);
    if (lm) {
      const name = lm[1] ?? "";
      if (labels.has(name)) {
        return { ok: false, error: "ERR duplicate label" };
      }
      labels.set(name, instrs.length);
      continue;
    }

    const tokens = line.split(/\s+/);
    instrs.push({ op: tokens[0] ?? "", args: tokens.slice(1) });
  }

  for (const ins of instrs) {
    const { op, args } = ins;
    if (NO_ARG_OPS.has(op)) {
      if (args.length !== 0) return { ok: false, error: "ERR bad instruction" };
    } else if (op === "push") {
      if (args.length !== 1 || !INT_RE.test(args[0] ?? "")) {
        return { ok: false, error: "ERR bad instruction" };
      }
    } else if (LABEL_OPS.has(op)) {
      if (args.length !== 1) return { ok: false, error: "ERR bad instruction" };
      if (!labels.has(args[0] ?? "")) return { ok: false, error: "ERR unknown label" };
    } else {
      return { ok: false, error: "ERR bad instruction" };
    }
  }

  return { ok: true, instrs, labels };
}

function pop(stack: bigint[]): bigint {
  const v = stack.pop();
  if (v === undefined) throw new RunError("stack underflow");
  return v;
}

function need(stack: bigint[], n: number): void {
  if (stack.length < n) throw new RunError("stack underflow");
}

function run(instrs: Instr[], labels: Map<string, number>): string {
  const out: string[] = [];
  const stack: bigint[] = [];
  const calls: number[] = [];
  let pc = 0;
  let steps = 0;

  const target = (ins: Instr): number => labels.get(ins.args[0] ?? "") ?? 0;

  try {
    while (pc < instrs.length) {
      if (steps >= MAX_STEPS) throw new RunError("step limit");
      steps++;
      const ins = instrs[pc];
      if (ins === undefined) break;
      pc++;

      switch (ins.op) {
        case "push":
          stack.push(BigInt(ins.args[0] ?? "0"));
          break;
        case "add": {
          const b = pop(stack);
          const a = pop(stack);
          stack.push(a + b);
          break;
        }
        case "sub": {
          const b = pop(stack);
          const a = pop(stack);
          stack.push(a - b);
          break;
        }
        case "mul": {
          const b = pop(stack);
          const a = pop(stack);
          stack.push(a * b);
          break;
        }
        case "div": {
          const b = pop(stack);
          const a = pop(stack);
          if (b === 0n) throw new RunError("division by zero");
          stack.push(a / b); // BigInt division truncates toward zero
          break;
        }
        case "mod": {
          const b = pop(stack);
          const a = pop(stack);
          if (b === 0n) throw new RunError("division by zero");
          stack.push(a % b); // BigInt remainder takes the sign of the dividend
          break;
        }
        case "lt": {
          const b = pop(stack);
          const a = pop(stack);
          stack.push(a < b ? 1n : 0n);
          break;
        }
        case "eq": {
          const b = pop(stack);
          const a = pop(stack);
          stack.push(a === b ? 1n : 0n);
          break;
        }
        case "dup": {
          need(stack, 1);
          const top = stack[stack.length - 1];
          if (top === undefined) throw new RunError("stack underflow");
          stack.push(top);
          break;
        }
        case "swap": {
          const b = pop(stack);
          const a = pop(stack);
          stack.push(b);
          stack.push(a);
          break;
        }
        case "over": {
          need(stack, 2);
          const second = stack[stack.length - 2];
          if (second === undefined) throw new RunError("stack underflow");
          stack.push(second);
          break;
        }
        case "drop":
          pop(stack);
          break;
        case "print":
          out.push(`${pop(stack).toString()}\n`);
          break;
        case "jmp":
          pc = target(ins);
          break;
        case "jz": {
          const v = pop(stack);
          if (v === 0n) pc = target(ins);
          break;
        }
        case "call":
          if (calls.length >= MAX_CALL_DEPTH) throw new RunError("call depth");
          calls.push(pc);
          pc = target(ins);
          break;
        case "ret": {
          const back = calls.pop();
          if (back === undefined) throw new RunError("return without call");
          pc = back;
          break;
        }
        case "halt":
          return out.join("");
        default:
          throw new RunError("bad instruction");
      }
    }
  } catch (e) {
    if (e instanceof RunError) {
      return `${out.join("")}ERR ${e.message}\n`;
    }
    throw e;
  }

  return out.join("");
}

async function main(): Promise<void> {
  const text = await new Response(Deno.stdin.readable).text();
  const parsed = parseProgram(text);

  let output: string;
  if (!parsed.ok) {
    output = `${parsed.error}\n`;
  } else {
    output = run(parsed.instrs, parsed.labels);
  }

  const bytes = new TextEncoder().encode(output);
  let off = 0;
  while (off < bytes.length) {
    off += await Deno.stdout.write(bytes.subarray(off));
  }
}

await main();
