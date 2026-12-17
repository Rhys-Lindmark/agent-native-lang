import * as fs from "node:fs";

type Op =
  | "push" | "add" | "sub" | "mul" | "div" | "mod"
  | "lt" | "eq" | "dup" | "swap" | "over" | "drop"
  | "print" | "jmp" | "jz" | "call" | "ret" | "halt";

interface Instr {
  op: Op;
  arg?: string | number;
}

interface Parsed {
  instrs: Instr[];
  labels: Map<string, number>;
}

interface RawLabel {
  kind: "label";
  name: string;
}

interface RawInstr {
  kind: "instr";
  tokens: string[];
}

type RawItem = RawLabel | RawInstr;

function tokenize(line: string): string[] {
  return line.split(/\s+/).filter((s) => s.length > 0);
}

function isLabelDef(tokens: string[]): string | null {
  if (tokens.length !== 1) return null;
  const t = tokens[0];
  if (!t.endsWith(":")) return null;
  const name = t.slice(0, -1);
  if (!/^[A-Za-z_][A-Za-z0-9_]*$/.test(name)) return null;
  return name;
}

function parseIntStrict(s: string): number | null {
  if (!/^-?[0-9]+$/.test(s)) return null;
  return Number(s);
}

interface OpInfo {
  arity: number;
  hasLabel: boolean;
  isPush: boolean;
}

const OPCODES: Record<string, OpInfo> = {
  push: { arity: 1, hasLabel: false, isPush: true },
  add: { arity: 0, hasLabel: false, isPush: false },
  sub: { arity: 0, hasLabel: false, isPush: false },
  mul: { arity: 0, hasLabel: false, isPush: false },
  div: { arity: 0, hasLabel: false, isPush: false },
  mod: { arity: 0, hasLabel: false, isPush: false },
  lt: { arity: 0, hasLabel: false, isPush: false },
  eq: { arity: 0, hasLabel: false, isPush: false },
  dup: { arity: 0, hasLabel: false, isPush: false },
  swap: { arity: 0, hasLabel: false, isPush: false },
  over: { arity: 0, hasLabel: false, isPush: false },
  drop: { arity: 0, hasLabel: false, isPush: false },
  print: { arity: 0, hasLabel: false, isPush: false },
  jmp: { arity: 1, hasLabel: true, isPush: false },
  jz: { arity: 1, hasLabel: true, isPush: false },
  call: { arity: 1, hasLabel: true, isPush: false },
  ret: { arity: 0, hasLabel: false, isPush: false },
  halt: { arity: 0, hasLabel: false, isPush: false },
};

function parseProgram(src: string): { ok: true; parsed: Parsed } | { ok: false; err: string } {
  const lines = src.split(/\r?\n/);
  const items: RawItem[] = [];
  for (const rawLine of lines) {
    let line = rawLine;
    const hashIdx = line.indexOf("#");
    if (hashIdx >= 0) line = line.slice(0, hashIdx);
    line = line.trim();
    if (line.length === 0) continue;
    const tokens = tokenize(line);
    const label = isLabelDef(tokens);
    if (label !== null) {
      items.push({ kind: "label", name: label });
    } else {
      items.push({ kind: "instr", tokens });
    }
  }

  const instrs: Instr[] = [];
  const labels = new Map<string, number>();
  const labelDefs: { name: string; idx: number }[] = [];
  for (const item of items) {
    if (item.kind === "label") {
      labelDefs.push({ name: item.name, idx: instrs.length });
    } else {
      const tokens = item.tokens;
      const op = tokens[0];
      const info = OPCODES[op];
      if (!info) {
        instrs.push({ op: op as Op });
        continue;
      }
      if (tokens.length - 1 !== info.arity) {
        instrs.push({ op: op as Op });
        continue;
      }
      if (info.isPush) {
        const n = parseIntStrict(tokens[1]);
        if (n === null) {
          instrs.push({ op: op as Op });
          continue;
        }
        instrs.push({ op: "push", arg: n });
      } else if (info.hasLabel) {
        instrs.push({ op: op as Op, arg: tokens[1] });
      } else {
        instrs.push({ op: op as Op });
      }
    }
  }

  const seen = new Set<string>();
  for (const { name } of labelDefs) {
    if (seen.has(name)) {
      return { ok: false, err: "ERR duplicate label" };
    }
    seen.add(name);
  }
  for (const { name, idx } of labelDefs) {
    labels.set(name, idx);
  }

  for (const ins of instrs) {
    const info = OPCODES[ins.op];
    if (!info) {
      return { ok: false, err: "ERR bad instruction" };
    }
    if (info.isPush) {
      if (typeof ins.arg !== "number") {
        return { ok: false, err: "ERR bad instruction" };
      }
    } else if (info.hasLabel) {
      if (typeof ins.arg !== "string") {
        return { ok: false, err: "ERR bad instruction" };
      }
    } else {
      if (ins.arg !== undefined) {
        return { ok: false, err: "ERR bad instruction" };
      }
    }
  }

  for (const ins of instrs) {
    const info = OPCODES[ins.op];
    if (info.hasLabel) {
      const target = ins.arg as string;
      if (!labels.has(target)) {
        return { ok: false, err: "ERR unknown label" };
      }
    }
  }

  return { ok: true, parsed: { instrs, labels } };
}

function run(parsed: Parsed, out: string[]): string | null {
  const { instrs, labels } = parsed;
  const stack: bigint[] = [];
  const callStack: number[] = [];
  let pc = 0;
  let steps = 0;

  while (true) {
    if (pc < 0 || pc >= instrs.length) {
      return null;
    }
    steps++;
    if (steps > 100000) {
      return "ERR step limit";
    }
    const ins = instrs[pc];
    switch (ins.op) {
      case "push":
        stack.push(BigInt(ins.arg as number));
        pc++;
        break;
      case "add":
      case "sub":
      case "mul":
      case "div":
      case "mod":
      case "lt":
      case "eq": {
        if (stack.length < 2) return "ERR stack underflow";
        const b = stack.pop()!;
        const a = stack.pop()!;
        let r: bigint;
        switch (ins.op) {
          case "add": r = a + b; break;
          case "sub": r = a - b; break;
          case "mul": r = a * b; break;
          case "div":
          case "mod": {
            if (b === 0n) return "ERR division by zero";
            r = ins.op === "div" ? a / b : a % b;
            break;
          }
          case "lt": r = a < b ? 1n : 0n; break;
          case "eq": r = a === b ? 1n : 0n; break;
          default: throw new Error("unreachable");
        }
        stack.push(r);
        pc++;
        break;
      }
      case "dup":
        if (stack.length < 1) return "ERR stack underflow";
        stack.push(stack[stack.length - 1]);
        pc++;
        break;
      case "swap":
        if (stack.length < 2) return "ERR stack underflow";
        {
          const t = stack[stack.length - 1];
          stack[stack.length - 1] = stack[stack.length - 2];
          stack[stack.length - 2] = t;
        }
        pc++;
        break;
      case "over":
        if (stack.length < 2) return "ERR stack underflow";
        stack.push(stack[stack.length - 2]);
        pc++;
        break;
      case "drop":
        if (stack.length < 1) return "ERR stack underflow";
        stack.pop();
        pc++;
        break;
      case "print":
        if (stack.length < 1) return "ERR stack underflow";
        out.push(stack.pop()!.toString());
        pc++;
        break;
      case "jmp":
        pc = labels.get(ins.arg as string)!;
        break;
      case "jz": {
        if (stack.length < 1) return "ERR stack underflow";
        const v = stack.pop()!;
        if (v === 0n) {
          pc = labels.get(ins.arg as string)!;
        } else {
          pc++;
        }
        break;
      }
      case "call":
        if (callStack.length >= 1000) return "ERR call depth";
        callStack.push(pc + 1);
        pc = labels.get(ins.arg as string)!;
        break;
      case "ret":
        if (callStack.length === 0) return "ERR return without call";
        pc = callStack.pop()!;
        break;
      case "halt":
        return null;
      default:
        throw new Error("unreachable");
    }
  }
}

function main(): void {
  const src = fs.readFileSync(0, "utf8");
  const parsed = parseProgram(src);
  if (!parsed.ok) {
    process.stdout.write(parsed.err + "\n");
    process.exit(0);
  }
  const out: string[] = [];
  const err = run(parsed.parsed, out);
  for (const line of out) {
    process.stdout.write(line + "\n");
  }
  if (err !== null) {
    process.stdout.write(err + "\n");
  }
  process.exit(0);
}

main();
