import * as readline from 'readline';

// Types for the stack machine program
interface Instruction {
  opcode: string;
  operands: (string | number)[]; // For push, operand is number. For jmp/jz/call, it's a label string (resolved to index later).
  lineNum: number;
}

type Program = Instruction[];

class StackMachineError extends Error {}

function parseProgram(lines: string[]): { program: Program; labels: Map<string, number>; errors: string[] } {
  const program: Program[] = [];
  const labels = new Map<string, number>();
  const errors: string[] = [];
  
  let currentLabelName: string | null = null;
  let pendingLabelLine: number = -1;

  for (let i = 0; i < lines.length; i++) {
    const rawLine = lines[i];
    
    // Strip comment
    const hashIndex = rawLine.indexOf('#');
    let line = rawLine;
    if (hashIndex !== -1) {
      line = rawLine.substring(0, hashIndex);
    }
    
    // Trim whitespace
    line = line.trim();
    
    // Skip empty lines
    if (line === '') continue;
    
    // Check for label definition: name:
    const labelMatch = line.match(/^([a-zA-Z_][a-zA-Z0-9_]*)\s*:\s*$/);
    if (labelMatch) {
      const name = labelMatch[1];
      if (labels.has(name)) {
        errors.push('ERR duplicate label');
        return { program, labels, errors };
      }
      // Labels point to the next instruction. We store the index where the next instruction will be added.
      labels.set(name, program.length);
      currentLabelName = name;
      pendingLabelLine = i + 1;
      continue;
    }
    
    // It's an instruction
    const parts = line.split(/\s+/);
    if (parts.length === 0 || parts[0] === '') continue; // Shouldn't happen due to trim/skip
    
    const opcode = parts[0];
    const args = parts.slice(1);
    
    // Validate opcode and arguments statically
    let valid = true;
    let numArgsExpected = 0;
    
    switch (opcode) {
      case 'push':
        numArgsExpected = 1;
        break;
      case 'add':
      case 'sub':
      case 'mul':
      case 'div':
      case 'mod':
      case 'lt':
      case 'eq':
      case 'dup':
      case 'swap':
      case 'over':
      case 'drop':
      case 'print':
      case 'ret':
      case 'halt':
        numArgsExpected = 0;
        break;
      case 'jmp':
      case 'jz':
      case 'call':
        numArgsExpected = 1;
        break;
      default:
        errors.push('ERR bad instruction');
        return { program, labels, errors };
    }
    
    if (args.length !== numArgsExpected) {
      errors.push('ERR bad instruction');
      return { program, labels, errors };
    }
    
    let operands: (string | number)[] = [];
    
    if (numArgsExpected === 1) {
      if (opcode === 'push') {
        const valStr = args[0];
        // Validate integer format: optional leading '-', digits
        if (!/^-?\d+$/.test(valStr)) {
          errors.push('ERR bad instruction');
          return { program, labels, errors };
        }
        try {
          // Use BigInt for unbounded integers
          const val = BigInt(valStr);
          operands.push(val);
        } catch (e) {
          errors.push('ERR bad instruction');
          return { program, labels, errors };
        }
      } else {
        // jmp, jz, call take a label name
        const labelName = args[0];
        if (!/^[a-zA-Z_][a-zA-Z0-9_]*$/.test(labelName)) {
          errors.push('ERR bad instruction');
          return { program, labels, errors };
        }
        operands.push(labelName);
      }
    }
    
    program.push({
      opcode,
      operands,
      lineNum: i + 1
    });
  }
  
  // Second pass: validate labels for jumps/calls
  for (const instr of program) {
    if (instr.opcode === 'jmp' || instr.opcode === 'jz' || instr.opcode === 'call') {
      const labelName = instr.operands[0] as string;
      if (!labels.has(labelName)) {
        errors.push('ERR unknown label');
        return { program, labels, errors };
      }
    }
  }
  
  return { program, labels, errors };
}

function runMachine(program: Program, labels: Map<string, number>): void {
  const stack: bigint[] = [];
  const callStack: number[] = []; // Stores indices to jump back to (next instruction after call)
  
  let pc = 0;
  let stepCount = 0;
  const MAX_STEPS = 100000;
  const MAX_CALL_DEPTH = 1000;
  
  while (pc >= 0 && pc < program.length) {
    stepCount++;
    if (stepCount > MAX_STEPS) {
      console.log('ERR step limit');
      process.exit(0);
    }
    
    const instr = program[pc];
    const op = instr.opcode;
    
    try {
      switch (op) {
        case 'push': {
          const val = instr.operands[0] as bigint;
          stack.push(val);
          pc++;
          break;
        }
        
        case 'add': {
          if (stack.length < 2) throw new StackMachineError('ERR stack underflow');
          const b = stack.pop()!;
          const a = stack.pop()!;
          stack.push(a + b);
          pc++;
          break;
        }
        
        case 'sub': {
          if (stack.length < 2) throw new StackMachineError('ERR stack underflow');
          const b = stack.pop()!;
          const a = stack.pop()!;
          stack.push(a - b);
          pc++;
          break;
        }
        
        case 'mul': {
          if (stack.length < 2) throw new StackMachineError('ERR stack underflow');
          const b = stack.pop()!;
          const a = stack.pop()!;
          stack.push(a * b);
          pc++;
          break;
        }
        
        case 'div': {
          if (stack.length < 2) throw new StackMachineError('ERR stack underflow');
          const b = stack.pop()!;
          const a = stack.pop()!;
          if (b === 0n) throw new StackMachineError('ERR division by zero');
          // Truncated toward zero
          const q = a / b;
          stack.push(q);
          pc++;
          break;
        }
        
        case 'mod': {
          if (stack.length < 2) throw new StackMachineError('ERR stack underflow');
          const b = stack.pop()!;
          const a = stack.pop()!;
          if (b === 0n) throw new StackMachineError('ERR division by zero');
          // Remainder with sign of a
          // In JS/TS BigInt, % operator gives remainder with sign of dividend (a), which matches "sign of a".
          // Let's verify: (-7) % 3 in BigInt is -1. Sign of a (-7) is negative. Correct.
          // 7 % (-3) in BigInt is 1. Sign of a (7) is positive. Correct.
          const r = a % b;
          stack.push(r);
          pc++;
          break;
        }
        
        case 'lt': {
          if (stack.length < 2) throw new StackMachineError('ERR stack underflow');
          const b = stack.pop()!;
          const a = stack.pop()!;
          stack.push(a < b ? 1n : 0n);
          pc++;
          break;
        }
        
        case 'eq': {
          if (stack.length < 2) throw new StackMachineError('ERR stack underflow');
          const b = stack.pop()!;
          const a = stack.pop()!;
          stack.push(a === b ? 1n : 0n);
          pc++;
          break;
        }
        
        case 'dup': {
          if (stack.length < 1) throw new StackMachineError('ERR stack underflow');
          const a = stack[stack.length - 1];
          stack.push(a);
          pc++;
          break;
        }
        
        case 'swap': {
          if (stack.length < 2) throw new StackMachineError('ERR stack underflow');
          const temp = stack[stack.length - 1];
          stack[stack.length - 1] = stack[stack.length - 2];
          stack[stack.length - 2] = temp;
          pc++;
          break;
        }
        
        case 'over': {
          if (stack.length < 2) throw new StackMachineError('ERR stack underflow');
          const secondFromTop = stack[stack.length - 2];
          stack.push(secondFromTop);
          pc++;
          break;
        }
        
        case 'drop': {
          if (stack.length < 1) throw new StackMachineError('ERR stack underflow');
          stack.pop();
          pc++;
          break;
        }
        
        case 'print': {
          if (stack.length < 1) throw new StackMachineError('ERR stack underflow');
          const val = stack.pop()!;
          console.log(val.toString());
          pc++;
          break;
        }
        
        case 'jmp': {
          const labelName = instr.operands[0] as string;
          const targetPc = labels.get(labelName)!;
          pc = targetPc;
          break;
        }
        
        case 'jz': {
          if (stack.length < 1) throw new StackMachineError('ERR stack underflow');
          const val = stack.pop()!;
          if (val === 0n) {
            const labelName = instr.operands[0] as string;
            const targetPc = labels.get(labelName)!;
            pc = targetPc;
          } else {
            pc++;
          }
          break;
        }
        
        case 'call': {
          if (callStack.length >= MAX_CALL_DEPTH) {
            throw new StackMachineError('ERR call depth');
          }
          const labelName = instr.operands[0] as string;
          const targetPc = labels.get(labelName)!;
          callStack.push(pc + 1); // Return position is next instruction
          pc = targetPc;
          break;
        }
        
        case 'ret': {
          if (callStack.length === 0) {
            throw new StackMachineError('ERR return without call');
          }
          const retPc = callStack.pop()!;
          pc = retPc;
          break;
        }
        
        case 'halt': {
          process.exit(0);
          break;
        }
        
        default: {
          // Should have been caught in validation
          throw new StackMachineError('ERR bad instruction');
        }
      }
    } catch (e) {
      if (e instanceof StackMachineError) {
        console.log(e.message);
        process.exit(0);
      } else {
        throw e;
      }
    }
  }
  
  // If we fall out of the loop (pc >= program.length), execution stops naturally.
  process.exit(0);
}

async function main(): Promise<void> {
  const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
  });
  
  const lines: string[] = [];
  
  for await (const line of rl) {
    lines.push(line);
  }
  
  const { program, labels, errors } = parseProgram(lines);
  
  if (errors.length > 0) {
    console.log(errors[0]);
    process.exit(0);
  }
  
  runMachine(program, labels);
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
