'use strict';

const fs = require('fs');
const input = fs.readFileSync(0, 'utf8');

// Parse lines
const rawLines = input.split('\n');
const labels = new Map(); // name -> instruction index
const instructions = []; // { op, args, line }

let duplicateLabel = false;

// First pass: collect labels and instructions
// We need to know instruction index for each label. Labels point to next instruction.
// So we process lines in order, tracking instruction count.

const parsed = []; // { type: 'label', name } or { type: 'instr', op, args }

for (const rawLine of rawLines) {
  // strip comment
  let line = rawLine;
  const hashIdx = line.indexOf('#');
  if (hashIdx !== -1) line = line.slice(0, hashIdx);
  line = line.trim();
  if (line === '') continue;

  // Check if label: name:  (name = letter or underscore, then letters/digits/underscores)
  const labelMatch = line.match(/^([A-Za-z_][A-Za-z0-9_]*):$/);
  if (labelMatch) {
    parsed.push({ type: 'label', name: labelMatch[1] });
    continue;
  }

  // Instruction: split by whitespace
  const parts = line.split(/\s+/);
  const op = parts[0];
  const args = parts.slice(1);
  parsed.push({ type: 'instr', op, args });
}

// Assign instruction indices, resolve labels
let instrIndex = 0;
for (const p of parsed) {
  if (p.type === 'label') {
    if (labels.has(p.name)) {
      duplicateLabel = true;
    } else {
      labels.set(p.name, instrIndex);
    }
  } else {
    instructions.push({ op: p.op, args: p.args });
    instrIndex++;
  }
}

// Validate
function fail(msg) {
  process.stdout.write(msg + '\n');
  process.exit(0);
}

if (duplicateLabel) fail('ERR duplicate label');

const OPS = {
  push: 1,
  add: 0, sub: 0, mul: 0,
  div: 0, mod: 0,
  lt: 0, eq: 0,
  dup: 0, swap: 0,
  over: 0, drop: 0,
  print: 0,
  jmp: 1, jz: 1, call: 1,
  ret: 0,
  halt: 0,
};

const JUMP_OPS = new Set(['jmp', 'jz', 'call']);

for (let i = 0; i < instructions.length; i++) {
  const { op, args } = instructions[i];
  if (!(op in OPS)) fail('ERR bad instruction');
  const expected = OPS[op];
  if (args.length !== expected) fail('ERR bad instruction');
  if (op === 'push') {
    if (!/^-?\d+$/.test(args[0])) fail('ERR bad instruction');
  }
  if (JUMP_OPS.has(op)) {
    if (!labels.has(args[0])) fail('ERR unknown label');
  }
}

// Execution
const stack = [];
const callStack = [];
let pc = 0;
let steps = 0;
const MAX_STEPS = 100000;
const MAX_CALL_DEPTH = 1000;

function pop() {
  if (stack.length === 0) {
    runtimeError('ERR stack underflow');
  }
  return stack.pop();
}

let output = [];

function runtimeError(msg) {
  process.stdout.write(output.join('\n') + (output.length ? '\n' : '') + msg + '\n');
  process.exit(0);
}

function push(v) {
  stack.push(v);
}

while (true) {
  if (pc >= instructions.length) break;
  steps++;
  if (steps > MAX_STEPS) {
    runtimeError('ERR step limit');
  }
  const { op, args } = instructions[pc];
  let nextPc = pc + 1;
  switch (op) {
    case 'push':
      push(BigInt(args[0]));
      break;
    case 'add': {
      const b = pop(), a = pop();
      push(a + b);
      break;
    }
    case 'sub': {
      const b = pop(), a = pop();
      push(a - b);
      break;
    }
    case 'mul': {
      const b = pop(), a = pop();
      push(a * b);
      break;
    }
    case 'div': {
      const b = pop(), a = pop();
      if (b === 0n) runtimeError('ERR division by zero');
      push(a / b); // BigInt division truncates toward zero
      break;
    }
    case 'mod': {
      const b = pop(), a = pop();
      if (b === 0n) runtimeError('ERR division by zero');
      push(a % b); // BigInt remainder has sign of dividend (a)
      break;
    }
    case 'lt': {
      const b = pop(), a = pop();
      push(a < b ? 1n : 0n);
      break;
    }
    case 'eq': {
      const b = pop(), a = pop();
      push(a === b ? 1n : 0n);
      break;
    }
    case 'dup': {
      if (stack.length === 0) runtimeError('ERR stack underflow');
      push(stack[stack.length - 1]);
      break;
    }
    case 'swap': {
      if (stack.length < 2) runtimeError('ERR stack underflow');
      const b = stack.pop(), a = stack.pop();
      stack.push(b, a);
      break;
    }
    case 'over': {
      if (stack.length < 2) runtimeError('ERR stack underflow');
      push(stack[stack.length - 2]);
      break;
    }
    case 'drop': {
      pop();
      break;
    }
    case 'print': {
      const v = pop();
      output.push(v.toString());
      break;
    }
    case 'jmp':
      nextPc = labels.get(args[0]);
      break;
    case 'jz': {
      const v = pop();
      if (v === 0n) nextPc = labels.get(args[0]);
      break;
    }
    case 'call': {
      if (callStack.length >= MAX_CALL_DEPTH) {
        runtimeError('ERR call depth');
      }
      callStack.push(pc + 1);
      nextPc = labels.get(args[0]);
      break;
    }
    case 'ret': {
      if (callStack.length === 0) runtimeError('ERR return without call');
      nextPc = callStack.pop();
      break;
    }
    case 'halt':
      pc = instructions.length;
      nextPc = instructions.length;
      break;
  }
  pc = nextPc;
}

if (output.length > 0) process.stdout.write(output.join('\n') + '\n');
