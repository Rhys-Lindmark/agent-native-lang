'use strict';

const fs = require('fs');

function main() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    // Lexing and parsing
    const instructions = [];
    const labels = {};
    let hasDuplicateLabel = false;
    let duplicateLabelName = null;

    for (let i = 0; i < lines.length; i++) {
        let line = lines[i];
        // Strip comments
        const commentIdx = line.indexOf('#');
        if (commentIdx !== -1) {
            line = line.substring(0, commentIdx);
        }
        line = line.trim();
        if (line === '') continue;

        // Check for label definition: name:
        const labelMatch = line.match(/^([a-zA-Z_][a-zA-Z0-9_]*)\s*:$/);
        if (labelMatch) {
            const name = labelMatch[1];
            if (labels.hasOwnProperty(name)) {
                if (!hasDuplicateLabel) {
                    hasDuplicateLabel = true;
                    duplicateLabelName = name;
                }
            } else {
                labels[name] = instructions.length;
            }
            continue;
        }

        // It's an instruction
        const tokens = line.split(/\s+/);
        const opcode = tokens[0];
        const operands = tokens.slice(1);

        instructions.push({
            opcode: opcode,
            operands: operands,
            lineIndex: i // not really needed but good for debugging
        });
    }

    // Validation phase
    // First check: duplicate label
    if (hasDuplicateLabel) {
        console.log('ERR duplicate label');
        process.exit(0);
    }

    // Second check: bad instruction or unknown label, scanning in order
    const validOpcodes = new Set([
        'push', 'add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq',
        'dup', 'swap', 'over', 'drop', 'print',
        'jmp', 'jz', 'call', 'ret', 'halt'
    ]);

    for (let idx = 0; idx < instructions.length; idx++) {
        const instr = instructions[idx];
        const op = instr.opcode;
        const ops = instr.operands;

        if (!validOpcodes.has(op)) {
            console.log('ERR bad instruction');
            process.exit(0);
        }

        let operandCount = 0;
        switch (op) {
            case 'push':
                operandCount = 1;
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
                operandCount = 0;
                break;
            case 'jmp':
            case 'jz':
            case 'call':
                operandCount = 1;
                break;
        }

        if (ops.length !== operandCount) {
            console.log('ERR bad instruction');
            process.exit(0);
        }

        if (op === 'push') {
            const valStr = ops[0];
            // Validate integer format: optional leading -, then digits
            if (!/^-?\d+$/.test(valStr)) {
                console.log('ERR bad instruction');
                process.exit(0);
            }
        }

        if (op === 'jmp' || op === 'jz' || op === 'call') {
            const labelName = ops[0];
            if (!labels.hasOwnProperty(labelName)) {
                console.log('ERR unknown label');
                process.exit(0);
            }
        }
    }

    // Execution phase
    const stack = [];
    const callStack = [];
    let pc = 0;
    let stepCount = 0;
    const MAX_STEPS = 100000;
    const MAX_CALL_DEPTH = 1000;

    function popStack() {
        if (stack.length === 0) {
            throw new Error('stack underflow');
        }
        return stack.pop();
    }

    function peekStack(n) {
        // n=0 is top, n=1 is second from top, etc.
        if (stack.length <= n) {
            throw new Error('stack underflow');
        }
        return stack[stack.length - 1 - n];
    }

    try {
        while (true) {
            if (pc >= instructions.length) {
                break;
            }

            if (stepCount >= MAX_STEPS) {
                throw new Error('step limit');
            }
            stepCount++;

            const instr = instructions[pc];
            const op = instr.opcode;
            const ops = instr.operands;

            switch (op) {
                case 'push': {
                    const val = BigInt(ops[0]);
                    stack.push(val);
                    pc++;
                    break;
                }
                case 'add': {
                    const b = popStack();
                    const a = popStack();
                    stack.push(a + b);
                    pc++;
                    break;
                }
                case 'sub': {
                    const b = popStack();
                    const a = popStack();
                    stack.push(a - b);
                    pc++;
                    break;
                }
                case 'mul': {
                    const b = popStack();
                    const a = popStack();
                    stack.push(a * b);
                    pc++;
                    break;
                }
                case 'div': {
                    const b = popStack();
                    const a = popStack();
                    if (b === 0n) {
                        throw new Error('division by zero');
                    }
                    // Truncated toward zero
                    // In JavaScript BigInt division truncates toward negative infinity? 
                    // No, BigInt / operator truncates toward zero. Let's verify.
                    // Actually, standard JS number division truncates toward zero for positive/negative mix?
                    // For BigInt: The specification says that the result of x / y is truncated towards zero.
                    stack.push(a / b);
                    pc++;
                    break;
                }
                case 'mod': {
                    const b = popStack();
                    const a = popStack();
                    if (b === 0n) {
                        throw new Error('division by zero');
                    }
                    // Remainder with sign of a
                    // (a div b)*b + (a mod b) = a
                    // If we use % operator on BigInt, it returns remainder with sign of dividend (a).
                    // Let's check: (-7) % 3 = -1 in JS numbers. In BigInt: -7n % 3n = -1n.
                    // This matches "sign of a".
                    stack.push(a % b);
                    pc++;
                    break;
                }
                case 'lt': {
                    const b = popStack();
                    const a = popStack();
                    stack.push(a < b ? 1n : 0n);
                    pc++;
                    break;
                }
                case 'eq': {
                    const b = popStack();
                    const a = popStack();
                    stack.push(a === b ? 1n : 0n);
                    pc++;
                    break;
                }
                case 'dup': {
                    const a = popStack();
                    stack.push(a);
                    stack.push(a);
                    pc++;
                    break;
                }
                case 'swap': {
                    const b = popStack();
                    const a = popStack();
                    stack.push(b);
                    stack.push(a);
                    pc++;
                    break;
                }
                case 'over': {
                    // push copy of second from top
                    // Stack before: [..., x, y] where y is top, x is second
                    // After: [..., x, y, x]
                    if (stack.length < 2) {
                        throw new Error('stack underflow');
                    }
                    const x = stack[stack.length - 2];
                    stack.push(x);
                    pc++;
                    break;
                }
                case 'drop': {
                    popStack();
                    pc++;
                    break;
                }
                case 'print': {
                    const val = popStack();
                    console.log(val.toString());
                    pc++;
                    break;
                }
                case 'jmp': {
                    const labelName = ops[0];
                    pc = labels[labelName];
                    break;
                }
                case 'jz': {
                    const val = popStack();
                    const labelName = ops[0];
                    if (val === 0n) {
                        pc = labels[labelName];
                    } else {
                        pc++;
                    }
                    break;
                }
                case 'call': {
                    if (callStack.length >= MAX_CALL_DEPTH) {
                        throw new Error('call depth');
                    }
                    const labelName = ops[0];
                    callStack.push(pc + 1);
                    pc = labels[labelName];
                    break;
                }
                case 'ret': {
                    if (callStack.length === 0) {
                        throw new Error('return without call');
                    }
                    pc = callStack.pop();
                    break;
                }
                case 'halt': {
                    return;
                }
                default:
                    // Should have been caught in validation
                    throw new Error('bad instruction');
            }
        }
    } catch (e) {
        if (e.message === 'stack underflow') {
            console.log('ERR stack underflow');
        } else if (e.message === 'division by zero') {
            console.log('ERR division by zero');
        } else if (e.message === 'return without call') {
            console.log('ERR return without call');
        } else if (e.message === 'call depth') {
            console.log('ERR call depth');
        } else if (e.message === 'step limit') {
            console.log('ERR step limit');
        } else {
            // Unexpected error
            console.log('ERR unexpected');
        }
        process.exit(0);
    }

    process.exit(0);
}

main();
