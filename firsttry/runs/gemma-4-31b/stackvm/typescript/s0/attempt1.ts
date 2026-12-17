import * as fs from 'node:fs';

/**
 * The task requires unbounded integers. 
 * JavaScript BigInt handles this perfectly.
 */

type Instruction = {
    op: string;
    arg?: string;
    lineIndex: number;
};

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);

    const program: Instruction[] = [];
    const labels: Map<string, number> = new Map();
    const labelDefinitions: Map<string, number> = new Map();

    // Lexing and Label Collection
    for (let i = 0; i < lines.length; i++) {
        let line = lines[i].split('#')[0].trim();
        if (!line) continue;

        if (line.endsWith(':')) {
            const labelName = line.slice(0, -1);
            if (!/^[a-zA-Z_][a-zA-Z0-9_]*$/.test(labelName)) {
                // Technically the prompt implies labels follow this pattern.
                // If it doesn't match, we treat it as a bad instruction or ignore.
                // But based on "name:", we assume valid label syntax.
            }
            if (labelDefinitions.has(labelName)) {
                console.log('ERR duplicate label');
                process.exit(0);
            }
            labelDefinitions.set(labelName, program.length);
        } else {
            const parts = line.split(/\s+/);
            const op = parts[0];
            const arg = parts[1];
            program.push({ op, arg, lineIndex: i });
        }
    }

    // Map labels to program indices
    for (const [name, index] of labelDefinitions) {
        labels.set(name, index);
    }

    // Validation: Bad Instructions and Unknown Labels
    for (const inst of program) {
        const { op, arg } = inst;
        const validOps = ['push', 'add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq', 'dup', 'swap', 'over', 'drop', 'print', 'jmp', 'jz', 'call', 'ret', 'halt'];
        
        if (!validOps.includes(op)) {
            console.log('ERR bad instruction');
            process.exit(0);
        }

        if (op === 'push') {
            if (arg === undefined || isNaN(Number(arg)) && !/^-?\d+$/.test(arg)) {
                console.log('ERR bad instruction');
                process.exit(0);
            }
        } else if (['jmp', 'jz', 'call'].includes(op)) {
            if (arg === undefined) {
                console.log('ERR bad instruction');
                process.exit(0);
            }
        } else {
            if (arg !== undefined) {
                console.log('ERR bad instruction');
                process.exit(0);
            }
        }
    }

    for (const inst of program) {
        if (['jmp', 'jz', 'call'].includes(inst.op)) {
            if (!labels.has(inst.arg!)) {
                console.log('ERR unknown label');
                process.exit(0);
            }
        }
    }

    // Execution
    const stack: bigint[] = [];
    const callStack: number[] = [];
    let pc = 0;
    let steps = 0;

    while (pc < program.length) {
        if (steps >= 100000) {
            console.log('ERR step limit');
            process.exit(0);
        }
        steps++;

        const { op, arg } = program[pc];

        if (op === 'push') {
            stack.push(BigInt(arg!));
            pc++;
        } else if (op === 'add' || op === 'sub' || op === 'mul' || op === 'div' || op === 'mod' || op === 'lt' || op === 'eq') {
            if (stack.length < 2) {
                console.log('ERR stack underflow');
                process.exit(0);
            }
            const b = stack.pop()!;
            const a = stack.pop()!;
            if (op === 'add') stack.push(a + b);
            else if (op === 'sub') stack.push(a - b);
            else if (op === 'mul') stack.push(a * b);
            else if (op === 'div') {
                if (b === 0n) { console.log('ERR division by zero'); process.exit(0); }
                stack.push(a / b);
            } else if (op === 'mod') {
                if (b === 0n) { console.log('ERR division by zero'); process.exit(0); }
                stack.push(a % b);
            } else if (op === 'lt') stack.push(a < b ? 1n : 0n);
            else if (op === 'eq') stack.push(a === b ? 1n : 0n);
            pc++;
        } else if (op === 'dup') {
            if (stack.length < 1) { console.log('ERR stack underflow'); process.exit(0); }
            stack.push(stack[stack.length - 1]);
            pc++;
        } else if (op === 'swap') {
            if (stack.length < 2) { console.log('ERR stack underflow'); process.exit(0); }
            const top = stack.pop()!;
            const second = stack.pop()!;
            stack.push(top);
            stack.push(second);
            pc++;
        } else if (op === 'over') {
            if (stack.length < 2) { console.log('ERR stack underflow'); process.exit(0); }
            stack.push(stack[stack.length - 2]);
            pc++;
        } else if (op === 'drop') {
            if (stack.length < 1) { console.log('ERR stack underflow'); process.exit(0); }
            stack.pop();
            pc++;
        } else if (op === 'print') {
            if (stack.length < 1) { console.log('ERR stack underflow'); process.exit(0); }
            console.log(stack.pop()!.toString());
            pc++;
        } else if (op === 'jmp') {
            pc = labels.get(arg!)!;
        } else if (op === 'jz') {
            if (stack.length < 1) { console.log('ERR stack underflow'); process.exit(0); }
            const val = stack.pop()!;
            pc = (val === 0n) ? labels.get(arg!)! : pc + 1;
        } else if (op === 'call') {
            if (callStack.length >= 1000) {
                console.log('ERR call depth');
                process.exit(0);
            }
            callStack.push(pc + 1);
            pc = labels.get(arg!)!;
        } else if (op === 'ret') {
            if (callStack.length === 0) {
                console.log('ERR return without call');
                process.exit(0);
            }
            pc = callStack.pop()!;
        } else if (op === 'halt') {
            process.exit(0);
        } else {
            pc++;
        }
    }
}

solve();
