'use strict';

const fs = require('fs');

function main() {
  let input;
  try {
    input = fs.readFileSync(0, 'utf8');
  } catch (e) {
    input = '';
  }

  const rawLines = input.split('\n');

  // Lex: strip comments, trim, skip empty
  const lines = [];
  for (let raw of rawLines) {
    let idx = raw.indexOf('#');
    if (idx !== -1) raw = raw.substring(0, idx);
    raw = raw.trim();
    if (raw === '') continue;
    lines.push(raw);
  }

  // Parse into labels and instructions
  const labels = new Map();
  const instrs = []; // {op, args, line}
  const labelRe = /^([A-Za-z_][A-Za-z0-9_]*):$/;

  // First pass: collect labels and instructions
  // We need to detect duplicate labels first (whole program), then validate instructions in order.
  const labelDefs = []; // {name, index}
  for (const line of lines) {
    const m = labelRe.exec(line);
    if (m) {
      labelDefs.push(m[1]);
    } else {
      instrs.push(line);
    }
  }

  // Check duplicate labels first
  const seen = new Set();
  for (const name of labelDefs) {
    if (seen.has(name)) {
      process.stdout.write('ERR duplicate label\n');
      return;
    }
    seen.add(name);
  }

  // Now build the instruction list with label positions.
  // We need to map labels to instruction indices. Re-walk lines.
  const labelPos = new Map();
  const parsed = []; // {op, args}
  for (const line of lines) {
    const m = labelRe.exec(line);
    if (m) {
      labelPos.set(m[1], parsed.length);
    } else {
      const parts = line.split(/\s+/);
      parsed.push({ op: parts[0], args: parts.slice(1) });
    }
  }

  // Validate instructions in order
  const validOps = {
    push: 1, add: 0, sub: 0, mul: 0, div: 0, mod: 0, lt: 0, eq: 0,
    dup: 0, swap: 0, over: 0, drop: 0, print: 0,
    jmp: 1, jz: 1, call: 1, ret: 0, halt: 0
  };

  const isInt = (s) => /^-?\d+$/.test(s);

  for (let i = 0; i < parsed.length; i++) {
    const { op, args } = parsed[i];
    if (!Object.prototype.hasOwnProperty.call(validOps, op)) {
      process.stdout.write('ERR bad instruction\n');
      return;
    }
    if (args.length !== validOps[op]) {
      process.stdout.write('ERR bad instruction\n');
      return;
    }
    if (op === 'push' && !isInt(args[0])) {
      process.stdout.write('ERR bad instruction\n');
      return;
    }
    if ((op === 'jmp' || op === 'jz' || op === 'call') && !labelPos.has(args[0])) {
      process.stdout.write('ERR unknown label\n');
      return;
    }
  }

  // Execute
  const out = [];
  const stack = [];
  const callStack = [];
  let pc = 0;
  let steps = 0;

  const fail = (msg) => {
    if (out.length > 0) process.stdout.write(out.join('\n') + '\n');
    process.stdout.write(msg + '\n');
    return true;
  };

  // BigInt arithmetic
  const toBig = (n) => BigInt(n);

  while (true) {
    if (pc < 0 || pc >= parsed.length) {
      // Stops after last instruction
      if (out.length > 0) process.stdout.write(out.join('\n') + '\n');
      return;
    }
    if (steps >= 100000) {
      // About to execute the 100001st instruction
      fail('ERR step limit');
      return;
    }
    steps++;

    const { op, args } = parsed[pc];

    switch (op) {
      case 'push':
        stack.push(toBig(args[0]));
        pc++;
        break;
      case 'add': {
        if (stack.length < 2) { fail('ERR stack underflow'); return; }
        const b = stack.pop();
        const a = stack.pop();
        stack.push(a + b);
        pc++;
        break;
      }
      case 'sub': {
        if (stack.length < 2) { fail('ERR stack underflow'); return; }
        const b = stack.pop();
        const a = stack.pop();
        stack.push(a - b);
        pc++;
        break;
      }
      case 'mul': {
        if (stack.length < 2) { fail('ERR stack underflow'); return; }
        const b = stack.pop();
        const a = stack.pop();
        stack.push(a * b);
        pc++;
        break;
      }
      case 'div': {
        if (stack.length < 2) { fail('ERR stack underflow'); return; }
        const b = stack.pop();
        const a = stack.pop();
        if (b === 0n) { fail('ERR division by zero'); return; }
        stack.push(a / b); // BigInt division truncates toward zero
        pc++;
        break;
      }
      case 'mod': {
        if (stack.length < 2) { fail('ERR stack underflow'); return; }
        const b = stack.pop();
        const a = stack.pop();
        if (b === 0n) { fail('ERR division by zero'); return; }
        stack.push(a % b); // BigInt % has sign of dividend (a)
        pc++;
        break;
      }
      case 'lt': {
        if (stack.length < 2) { fail('ERR stack underflow'); return; }
        const b = stack.pop();
        const a = stack.pop();
        stack.push(a < b ? 1n : 0n);
        pc++;
        break;
      }
      case 'eq': {
        if (stack.length < 2) { fail('ERR stack underflow'); return; }
        const b = stack.pop();
        const a = stack.pop();
        stack.push(a === b ? 1n : 0n);
        pc++;
        break;
      }
      case 'dup': {
        if (stack.length < 1) { fail('ERR stack underflow'); return; }
        stack.push(stack[stack.length - 1]);
        pc++;
        break;
      }
      case 'swap': {
        if (stack.length < 2) { fail('ERR stack underflow'); return; }
        const b = stack.pop();
        const a = stack.pop();
        stack.push(b);
        stack.push(a);
        pc++;
        break;
      }
      case 'over': {
        if (stack.length < 2) { fail('ERR stack underflow'); return; }
        stack.push(stack[stack.length - 2]);
        pc++;
        break;
      }
      case 'drop': {
        if (stack.length < 1) { fail('ERR stack underflow'); return; }
        stack.pop();
        pc++;
        break;
      }
      case 'print': {
        if (stack.length < 1) { fail('ERR stack underflow'); return; }
        const v = stack.pop();
        out.push(v.toString());
        pc++;
        break;
      }
      case 'jmp':
        pc = labelPos.get(args[0]);
        break;
      case 'jz': {
        if (stack.length < 1) { fail('ERR stack underflow'); return; }
        const v = stack.pop();
        if (v === 0n) pc = labelPos.get(args[0]);
        else pc++;
        break;
      }
      case 'call': {
        if (callStack.length >= 1000) { fail('ERR call depth'); return; }
        callStack.push(pc + 1);
        pc = labelPos.get(args[0]);
        break;
      }
      case 'ret': {
        if (callStack.length === 0) { fail('ERR return without call'); return; }
        pc = callStack.pop();
        break;
      }
      case 'halt': {
        if (out.length > 0) process.stdout.write(out.join('\n') + '\n');
        return;
      }
      default:
        // Should not happen after validation
        fail('ERR bad instruction');
        return;
    }
  }
}

main();
