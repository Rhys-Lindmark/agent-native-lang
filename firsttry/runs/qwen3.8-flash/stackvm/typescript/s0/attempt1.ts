import * as readline from 'readline';

interface Instruction {
    opcode: string;
    operands: string[];
}

class BigIntStack {
    private items: bigint[] = [];

    push(value: bigint): void {
        this.items.push(value);
    }

    pop(): bigint {
        if (this.items.length === 0) {
            throw new Error('ERR stack underflow');
        }
        return this.items.pop()!;
    }

    peek(n: number): bigint {
        const idx = this.items.length - n;
        if (idx < 0) {
            throw new Error('ERR stack underflow');
        }
        return this.items[idx];
    }

    size(): number {
        return this.items.length;
    }
}

function parseBigInt(s: string): bigint | null {
    try {
        // Check for valid integer format: optional leading -, then digits
        if (!/^-?\d+$/.test(s)) {
            return null;
        }
        return BigInt(s);
    } catch {
        return null;
    }
}

function validateProgram(lines: string[]): { instructions: Instruction[]; labels: Map<string, number>; error?: string } {
    const instructions: Instruction[] = [];
    const labels = new Map<string, number>();
    const labelNames = new Set<string>();

    for (const line of lines) {
        // Strip comment
        let content = line.split('#')[0];
        // Trim whitespace
        content = content.trim();
        if (content === '') {
            continue;
        }

        // Check if it's a label definition
        const labelMatch = content.match(/^([a-zA-Z_][a-zA-Z0-9_]*)\s*:$/);
        if (labelMatch) {
            const name = labelMatch[1];
            if (labels.has(name)) {
                return { instructions, labels, error: 'ERR duplicate label' };
            }
            labels.set(name, instructions.length);
            continue;
        }

        // It's an instruction
        const parts = content.split(/\s+/);
        const opcode = parts[0];
        const operands = parts.slice(1);

        // Validate opcode and operand count
        let validOp = true;
        switch (opcode) {
            case 'push':
                if (operands.length !== 1) validOp = false;
                else if (parseBigInt(operands[0]) === null) validOp = false;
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
                if (operands.length !== 0) validOp = false;
                break;
            case 'jmp':
            case 'jz':
            case 'call':
                if (operands.length !== 1) validOp = false;
                break;
            default:
                validOp = false;
        }

        if (!validOp) {
            return { instructions, labels, error: 'ERR bad instruction' };
        }

        instructions.push({ opcode, operands });
    }

    // Now check unknown labels in order
    for (const instr of instructions) {
        if (instr.opcode === 'jmp' || instr.opcode === 'jz' || instr.opcode === 'call') {
            const labelName = instr.operands[0];
            if (!labels.has(labelName)) {
                return { instructions, labels, error: 'ERR unknown label' };
            }
        }
    }

    return { instructions, labels };
}

function runProgram(instructions: Instruction[], labels: Map<string, number>): void {
    const stack = new BigIntStack();
    const callStack: number[] = [];
    let pc = 0;
    let stepCount = 0;
    const maxSteps = 100000;

    while (pc < instructions.length) {
        // Step limit check: about to execute the 100001st instruction
        if (stepCount >= maxSteps) {
            console.log('ERR step limit');
            process.exit(0);
        }
        stepCount++;

        const instr = instructions[pc];
        const opcode = instr.opcode;
        const operands = instr.operands;

        try {
            switch (opcode) {
                case 'push': {
                    const val = parseBigInt(operands[0]);
                    if (val === null) {
                        // Should have been caught in validation, but just in case
                        console.log('ERR bad instruction');
                        process.exit(0);
                    }
                    stack.push(val);
                    pc++;
                    break;
                }
                case 'add': {
                    const b = stack.pop();
                    const a = stack.pop();
                    stack.push(a + b);
                    pc++;
                    break;
                }
                case 'sub': {
                    const b = stack.pop();
                    const a = stack.pop();
                    stack.push(a - b);
                    pc++;
                    break;
                }
                case 'mul': {
                    const b = stack.pop();
                    const a = stack.pop();
                    stack.push(a * b);
                    pc++;
                    break;
                }
                case 'div': {
                    const b = stack.pop();
                    const a = stack.pop();
                    if (b === 0n) {
                        console.log('ERR division by zero');
                        process.exit(0);
                    }
                    // Truncate toward zero
                    let q = a / b;
                    // JavaScript BigInt division truncates toward negative infinity? No, it truncates toward zero.
                    // Actually, BigInt division in JS truncates toward zero. Let me verify.
                    // According to spec, BigInt division truncates toward zero.
                    stack.push(q);
                    pc++;
                    break;
                }
                case 'mod': {
                    const b = stack.pop();
                    const a = stack.pop();
                    if (b === 0n) {
                        console.log('ERR division by zero');
                        process.exit(0);
                    }
                    // Remainder with sign of a
                    // In JS, % operator on BigInt returns remainder with same sign as dividend
                    stack.push(a % b);
                    pc++;
                    break;
                }
                case 'lt': {
                    const b = stack.pop();
                    const a = stack.pop();
                    stack.push(a < b ? 1n : 0n);
                    pc++;
                    break;
                }
                case 'eq': {
                    const b = stack.pop();
                    const a = stack.pop();
                    stack.push(a === b ? 1n : 0n);
                    pc++;
                    break;
                }
                case 'dup': {
                    const a = stack.peek(1);
                    stack.push(a);
                    pc++;
                    break;
                }
                case 'swap': {
                    const b = stack.pop();
                    const a = stack.pop();
                    stack.push(b);
                    stack.push(a);
                    pc++;
                    break;
                }
                case 'over': {
                    const b = stack.peek(2);
                    stack.push(b);
                    pc++;
                    break;
                }
                case 'drop': {
                    stack.pop();
                    pc++;
                    break;
                }
                case 'print': {
                    const val = stack.pop();
                    console.log(val.toString());
                    pc++;
                    break;
                }
                case 'jmp': {
                    const labelName = operands[0];
                    const target = labels.get(labelName);
                    if (target === undefined) {
                        // Should have been caught in validation
                        console.log('ERR unknown label');
                        process.exit(0);
                    }
                    pc = target;
                    break;
                }
                case 'jz': {
                    const val = stack.pop();
                    const labelName = operands[0];
                    const target = labels.get(labelName);
                    if (target === undefined) {
                        console.log('ERR unknown label');
                        process.exit(0);
                    }
                    if (val === 0n) {
                        pc = target;
                    } else {
                        pc++;
                    }
                    break;
                }
                case 'call': {
                    if (callStack.length >= 1000) {
                        console.log('ERR call depth');
                        process.exit(0);
                    }
                    const labelName = operands[0];
                    const target = labels.get(labelName);
                    if (target === undefined) {
                        console.log('ERR unknown label');
                        process.exit(0);
                    }
                    callStack.push(pc + 1);
                    pc = target;
                    break;
                }
                case 'ret': {
                    if (callStack.length === 0) {
                        console.log('ERR return without call');
                        process.exit(0);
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
                    console.log('ERR bad instruction');
                    process.exit(0);
                }
            }
        } catch (e) {
            if (e instanceof Error && e.message.startsWith('ERR')) {
                console.log(e.message);
                process.exit(0);
            }
            throw e;
        }
    }

    // Execution stops after last instruction naturally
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

    const result = validateProgram(lines);
    if (result.error) {
        console.log(result.error);
        process.exit(0);
    }

    runProgram(result.instructions, result.labels);
}

main().catch((err) => {
    console.error(err);
    process.exit(0);
});
