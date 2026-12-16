type Instr = {
  op: string;
  arg?: string;
  num?: bigint;
  line: number;
};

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

async function main(): Promise<void> {
  const raw = await readAllStdin();
  const lines = raw.split("\n");

  // Lexing
  type Item = { kind: "label"; name: string } | { kind: "instr"; text: string };
  const items: Item[] = [];
  for (const rawLine of lines) {
    let line = rawLine;
    const hash = line.indexOf("#");
    if (hash >= 0) line = line.slice(0, hash);
    line = line.trim();
    if (line === "") continue;
    const labelMatch = /^([A-Za-z_][A-Za-z0-9_]*):$/.exec(line);
    if (labelMatch) {
      items.push({ kind: "label", name: labelMatch[1] });
    } else {
      items.push({ kind: "instr", text: line });
    }
  }

  // Parse instructions & collect labels
  const instrs: Instr[] = [];
  const labelIndex = new Map<string, number>();
  let dupLabel = false;
  for (const item of items) {
    if (item.kind === "label") {
      if (labelIndex.has(item.name)) {
        dupLabel = true;
      } else {
        labelIndex.set(item.name, instrs.length);
      }
    } else {
      const parts = item.text.split(/\s+/);
      const op = parts[0];
      const args = parts.slice(1);
      const instr: Instr = { op, line: 0 };
      if (op === "push") {
        if (args.length === 1 && /^-?\d+$/.test(args[0])) {
          instr.num = BigInt(args[0]);
        } else {
          instr.arg = args.length === 1 ? args[0] : "__bad__";
        }
      } else if (args.length > 0) {
        instr.arg = args.join(" ");
      }
      instrs.push(instr);
    }
  }

  const zeroArg = new Set([
    "add", "sub", "mul", "div", "mod", "lt", "eq",
    "dup", "swap", "over", "drop", "print", "ret", "halt",
  ]);
  const labelArg = new Set(["jmp", "jz", "call"]);

  // Validate
  if (dupLabel) {
    console.log("ERR duplicate label");
    return;
  }

  let bad = false;
  let unknown = false;
  for (const instr of instrs) {
    const op = instr.op;
    if (op === "push") {
      if (instr.num === undefined) {
        bad = true;
        break;
      }
    } else if (zeroArg.has(op)) {
      if (instr.arg !== undefined) {
        bad = true;
        break;
      }
    } else if (labelArg.has(op)) {
      if (instr.arg === undefined || instr.arg === "__bad__" || instr.arg.includes(" ")) {
        bad = true;
        break;
      }
      if (!labelIndex.has(instr.arg)) {
        unknown = true;
        break;
      }
    } else {
      bad = true;
      break;
    }
  }

  if (bad) {
    console.log("ERR bad instruction");
    return;
  }
  if (unknown) {
    console.log("ERR unknown label");
    return;
  }

  // Execution
  const stack: bigint[] = [];
  const callStack: number[] = [];
  let pc = 0;
  let steps = 0;
  const out: string[] = [];
  let runtimeError: string | null = null;

  const need = (n: number): boolean => stack.length >= n;

  while (true) {
    if (pc >= instrs.length) break;
    if (steps >= 100000) {
      runtimeError = "ERR step limit";
      break;
    }
    steps++;
    const instr = instrs[pc];
    const op = instr.op;
    switch (op) {
      case "push":
        stack.push(instr.num!);
        pc++;
        break;
      case "add": {
        if (!need(2)) { runtimeError = "ERR stack underflow"; break; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a + b);
        pc++;
        break;
      }
      case "sub": {
        if (!need(2)) { runtimeError = "ERR stack underflow"; break; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a - b);
        pc++;
        break;
      }
      case "mul": {
        if (!need(2)) { runtimeError = "ERR stack underflow"; break; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a * b);
        pc++;
        break;
      }
      case "div": {
        if (!need(2)) { runtimeError = "ERR stack underflow"; break; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        if (b === 0n) { runtimeError = "ERR division by zero"; break; }
        stack.push(a / b);
        pc++;
        break;
      }
      case "mod": {
        if (!need(2)) { runtimeError = "ERR stack underflow"; break; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        if (b === 0n) { runtimeError = "ERR division by zero"; break; }
        stack.push(a % b);
        pc++;
        break;
      }
      case "lt": {
        if (!need(2)) { runtimeError = "ERR stack underflow"; break; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a < b ? 1n : 0n);
        pc++;
        break;
      }
      case "eq": {
        if (!need(2)) { runtimeError = "ERR stack underflow"; break; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(a === b ? 1n : 0n);
        pc++;
        break;
      }
      case "dup": {
        if (!need(1)) { runtimeError = "ERR stack underflow"; break; }
        stack.push(stack[stack.length - 1]);
        pc++;
        break;
      }
      case "swap": {
        if (!need(2)) { runtimeError = "ERR stack underflow"; break; }
        const b = stack.pop()!;
        const a = stack.pop()!;
        stack.push(b);
        stack.push(a);
        pc++;
        break;
      }
      case "over": {
        if (!need(2)) { runtimeError = "ERR stack underflow"; break; }
        stack.push(stack[stack.length - 2]);
        pc++;
        break;
      }
      case "drop": {
        if (!need(1)) { runtimeError = "ERR stack underflow"; break; }
        stack.pop();
        pc++;
        break;
      }
      case "print": {
        if (!need(1)) { runtimeError = "ERR stack underflow"; break; }
        out.push(stack.pop()!.toString());
        pc++;
        break;
      }
      case "jmp":
        pc = labelIndex.get(instr.arg!)!;
        break;
      case "jz": {
        if (!need(1)) { runtimeError = "ERR stack underflow"; break; }
        const v = stack.pop()!;
        if (v === 0n) pc = labelIndex.get(instr.arg!)!;
        else pc++;
        break;
      }
      case "call": {
        if (callStack.length >= 1000) { runtimeError = "ERR call depth"; break; }
        callStack.push(pc + 1);
        pc = labelIndex.get(instr.arg!)!;
        break;
      }
      case "ret": {
        if (callStack.length === 0) { runtimeError = "ERR return without call"; break; }
        pc = callStack.pop()!;
        break;
      }
      case "halt":
        pc = instrs.length;
        break;
      default:
        // shouldn't happen after validation
        runtimeError = "ERR bad instruction";
        break;
    }
    if (runtimeError !== null) break;
  }

  for (const line of out) console.log(line);
  if (runtimeError !== null) console.log(runtimeError);
}

await main();
