const fs = require('fs');

function readStdin() {
    return new Promise((resolve) => {
        let data = '';
        process.stdin.on('data', (chunk) => {
            data += chunk;
        });
        process.stdin.on('end', () => {
            resolve(data);
        });
    });
}

async function main() {
    const input = await readStdin();
    const lines = input.split('\n');

    // Lexing and parsing
    const instructions = [];
    const labels = {};
    const labelDefs = []; // To check for duplicates

    for (let line of lines) {
        // Strip comment
        const hashIdx = line.indexOf('#');
        if (hashIdx !== -1) {
            line = line.substring(0, hashIdx);
        }
        // Trim whitespace
        line = line.trim();
        if (line === '') continue;

        // Check for label definition: name:
        const labelMatch = line.match(/^([a-zA-Z_][a-zA-Z0-9_]*)\s*:$/);
        if (labelMatch) {
            const name = labelMatch[1];
            if (labels[name] !== undefined) {
                console.log('ERR duplicate label');
                process.exit(0);
            }
            labels[name] = instructions.length;
            continue;
        }

        // It's an instruction
        const tokens = line.split(/\s+/).filter(t => t.length > 0);
        if (tokens.length === 0) continue;

        const opcode = tokens[0];
        const operands = tokens.slice(1);

        instructions.push({ opcode, operands, raw: line });
    }

    // Validate instructions in order
    const validOpcodes = new Set(['push', 'add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq', 'dup', 'swap', 'over', 'drop', 'print', 'jmp', 'jz', 'call', 'ret', 'halt']);

    for (let i = 0; i < instructions.length; i++) {
        const inst = instructions[i];
        const op = inst.opcode;
        const ops = inst.operands;

        if (!validOpcodes.has(op)) {
            console.log('ERR bad instruction');
            process.exit(0);
        }

        // Check operand counts
        switch (op) {
            case 'push':
                if (ops.length !== 1) {
                    console.log('ERR bad instruction');
                    process.exit(0);
                }
                // Check if it's a valid integer
                if (!/^-?\d+$/.test(ops[0])) {
                    console.log('ERR bad instruction');
                    process.exit(0);
                }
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
                if (ops.length !== 0) {
                    console.log('ERR bad instruction');
                    process.exit(0);
                }
                break;
            case 'jmp':
            case 'jz':
            case 'call':
                if (ops.length !== 1) {
                    console.log('ERR bad instruction');
                    process.exit(0);
                }
                // Check if label exists
                if (labels[ops[0]] === undefined) {
                    console.log('ERR unknown label');
                    process.exit(0);
                }
                break;
        }
    }

    // Execution
    let pc = 0;
    const stack = [];
    const callStack = [];
    let stepCount = 0;
    const maxSteps = 100000;
    const maxCallDepth = 1000;

    while (true) {
        stepCount++;
        if (stepCount > maxSteps) {
            console.log('ERR step limit');
            process.exit(0);
        }

        if (pc >= instructions.length) {
            // Reached end of program
            break;
        }

        const inst = instructions[pc];
        const op = inst.opcode;
        const ops = inst.operands;

        try {
            switch (op) {
                case 'push': {
                    const val = BigInt(ops[0]);
                    stack.push(val);
                    pc++;
                    break;
                }
                case 'add': {
                    if (stack.length < 2) throw new Error('underflow');
                    const b = stack.pop();
                    const a = stack.pop();
                    stack.push(a + b);
                    pc++;
                    break;
                }
                case 'sub': {
                    if (stack.length < 2) throw new Error('underflow');
                    const b = stack.pop();
                    const a = stack.pop();
                    stack.push(a - b);
                    pc++;
                    break;
                }
                case 'mul': {
                    if (stack.length < 2) throw new Error('underflow');
                    const b = stack.pop();
                    const a = stack.pop();
                    stack.push(a * b);
                    pc++;
                    break;
                }
                case 'div': {
                    if (stack.length < 2) throw new Error('underflow');
                    const b = stack.pop();
                    const a = stack.pop();
                    if (b === 0n) throw new Error('division by zero');
                    // Truncate toward zero
                    let q = a / b;
                    // JavaScript BigInt division truncates toward zero already
                    stack.push(q);
                    pc++;
                    break;
                }
                case 'mod': {
                    if (stack.length < 2) throw new Error('underflow');
                    const b = stack.pop();
                    const a = stack.pop();
                    if (b === 0n) throw new Error('division by zero');
                    // Remainder with sign of a
                    let r = a % b;
                    // In JS BigInt, % gives remainder with same sign as dividend, which is what we want
                    stack.push(r);
                    pc++;
                    break;
                }
                case 'lt': {
                    if (stack.length < 2) throw new Error('underflow');
                    const b = stack.pop();
                    const a = stack.pop();
                    stack.push(a < b ? 1n : 0n);
                    pc++;
                    break;
                }
                case 'eq': {
                    if (stack.length < 2) throw new Error('underflow');
                    const b = stack.pop();
                    const a = stack.pop();
                    stack.push(a === b ? 1n : 0n);
                    pc++;
                    break;
                }
                case 'dup': {
                    if (stack.length < 1) throw new Error('underflow');
                    const top = stack[stack.length - 1];
                    stack.push(top);
                    pc++;
                    break;
                }
                case 'swap': {
                    if (stack.length < 2) throw new Error('underflow');
                    const len = stack.length;
                    [stack[len - 1], stack[len - 2]] = [stack[len - 2], stack[len - 1]];
                    pc++;
                    break;
                }
                case 'over': {
                    if (stack.length < 2) throw new Error('underflow');
                    const second = stack[stack.length - 2];
                    stack.push(second);
                    pc++;
                    break;
                }
                case 'drop': {
                    if (stack.length < 1) throw new Error('underflow');
                    stack.pop();
                    pc++;
                    break;
                }
                case 'print': {
                    if (stack.length < 1) throw new Error('underflow');
                    const val = stack.pop();
                    console.log(val.toString());
                    pc++;
                    break;
                }
                case 'jmp': {
                    const target = labels[ops[0]];
                    pc = target;
                    break;
                }
                case 'jz': {
                    if (stack.length < 1) throw new Error('underflow');
                    const val = stack.pop();
                    if (val === 0n) {
                        pc = labels[ops[0]];
                    } else {
                        pc++;
                    }
                    break;
                }
                case 'call': {
                    if (callStack.length >= maxCallDepth) {
                        throw new Error('call depth');
                    }
                    callStack.push(pc + 1);
                    pc = labels[ops[0]];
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
                    process.exit(0);
                }
            }
        } catch (e) {
            if (e.message === 'underflow') {
                console.log('ERR stack underflow');
                process.exit(0);
            } else if (e.message === 'division by zero') {
                console.log('ERR division by zero');
                process.exit(0);
            } else if (e.message === 'call depth') {
                console.log('ERR call depth');
                process.exit(0);
            } else if (e.message === 'return without call') {
                console.log('ERR return without call');
                process.exit(0);
            } else {
                throw e;
            }
        }
    }

    process.exit(0);
}

main().catch(() => {
    process.exit(0);
});
