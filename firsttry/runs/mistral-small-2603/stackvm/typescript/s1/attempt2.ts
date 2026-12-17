type Program = {
    labels: Map<string, number>;
    instructions: Instruction[];
};

type Instruction =
    | { op: 'push', value: bigint }
    | { op: 'add' }
    | { op: 'sub' }
    | { op: 'mul' }
    | { op: 'div' }
    | { op: 'mod' }
    | { op: 'lt' }
    | { op: 'eq' }
    | { op: 'dup' }
    | { op: 'swap' }
    | { op: 'over' }
    | { op: 'drop' }
    | { op: 'print' }
    | { op: 'jmp', label: string }
    | { op: 'jz', label: string }
    | { op: 'call', label: string }
    | { op: 'ret' }
    | { op: 'halt' };

function parseProgram(lines: string[]): Program {
    const labels = new Map<string, number>();
    const instructions: Instruction[] = [];
    let labelCount = 0;

    for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed === '' || trimmed.startsWith('#')) continue;

        const colonIdx = trimmed.indexOf(':');
        if (colonIdx !== -1) {
            const label = trimmed.substring(0, colonIdx).trim();
            if (!/^[a-zA-Z_][a-zA-Z0-9_]*$/.test(label)) {
                throw new Error('ERR bad instruction');
            }
            if (labels.has(label)) {
                throw new Error('ERR duplicate label');
            }
            labels.set(label, labelCount);
            continue;
        }

        const parts = trimmed.split(/\s+/).filter(p => p !== '');
        if (parts.length === 0) continue;

        const op = parts[0];
        let instruction: Instruction;

        switch (op) {
            case 'push': {
                if (parts.length !== 2) throw new Error('ERR bad instruction');
                const num = parts[1];
                if (!/^-?\d+$/.test(num)) throw new Error('ERR bad instruction');
                instruction = { op: 'push', value: BigInt(num) };
                break;
            }
            case 'add':
            case 'sub':
            case 'mul':
            case 'lt':
            case 'eq':
                if (parts.length !== 1) throw new Error('ERR bad instruction');
                instruction = { op: op as 'add' | 'sub' | 'mul' | 'lt' | 'eq' };
                break;
            case 'div':
            case 'mod':
            case 'dup':
            case 'swap':
            case 'over':
            case 'drop':
            case 'print':
                if (parts.length !== 1) throw new Error('ERR bad instruction');
                instruction = { op: op as 'div' | 'mod' | 'dup' | 'swap' | 'over' | 'drop' | 'print' };
                break;
            case 'jmp':
            case 'jz':
            case 'call': {
                if (parts.length !== 2) throw new Error('ERR bad instruction');
                const label = parts[1];
                if (!/^[a-zA-Z_][a-zA-Z0-9_]*$/.test(label)) throw new Error('ERR bad instruction');
                instruction = { op: op as 'jmp' | 'jz' | 'call', label };
                break;
            }
            case 'ret':
            case 'halt':
                if (parts.length !== 1) throw new Error('ERR bad instruction');
                instruction = { op: op as 'ret' | 'halt' };
                break;
            default:
                throw new Error('ERR bad instruction');
        }

        instructions.push(instruction);
        labelCount++;
    }

    // Check for unknown labels after collecting all instructions
    for (const instr of instructions) {
        if (instr.op === 'jmp' || instr.op === 'jz' || instr.op === 'call') {
            if (!labels.has(instr.label)) {
                throw new Error('ERR unknown label');
            }
        }
    }

    return { labels, instructions };
}

function runProgram(program: Program): void {
    const stack: bigint[] = [];
    const callStack: number[] = [];
    let ip = 0;
    let stepCount = 0;
    const maxSteps = 100000;

    while (ip < program.instructions.length) {
        if (stepCount++ >= maxSteps) {
            console.log('ERR step limit');
            process.exit(0);
        }

        const instr = program.instructions[ip++];
        const a: bigint | undefined = stack[stack.length - 2];
        const b: bigint | undefined = stack[stack.length - 1];

        try {
            switch (instr.op) {
                case 'push':
                    stack.push(instr.value);
                    break;
                case 'add':
                    if (stack.length < 2) throw new Error('stack underflow');
                    stack.push(a! + b!);
                    stack.pop(); stack.pop();
                    break;
                case 'sub':
                    if (stack.length < 2) throw new Error('stack underflow');
                    stack.push(a! - b!);
                    stack.pop(); stack.pop();
                    break;
                case 'mul':
                    if (stack.length < 2) throw new Error('stack underflow');
                    stack.push(a! * b!);
                    stack.pop(); stack.pop();
                    break;
                case 'div':
                    if (stack.length < 2) throw new Error('stack underflow');
                    if (b === 0n) throw new Error('division by zero');
                    stack.push(a! / b!);
                    stack.pop(); stack.pop();
                    break;
                case 'mod':
                    if (stack.length < 2) throw new Error('stack underflow');
                    if (b === 0n) throw new Error('division by zero');
                    stack.push(a! % b!);
                    stack.pop(); stack.pop();
                    break;
                case 'lt':
                    if (stack.length < 2) throw new Error('stack underflow');
                    stack.push(a! < b! ? 1n : 0n);
                    stack.pop(); stack.pop();
                    break;
                case 'eq':
                    if (stack.length < 2) throw new Error('stack underflow');
                    stack.push(a! === b! ? 1n : 0n);
                    stack.pop(); stack.pop();
                    break;
                case 'dup':
                    if (stack.length < 1) throw new Error('stack underflow');
                    stack.push(b!);
                    break;
                case 'swap':
                    if (stack.length < 2) throw new Error('stack underflow');
                    stack[stack.length - 2] = b!;
                    stack[stack.length - 1] = a!;
                    break;
                case 'over':
                    if (stack.length < 2) throw new Error('stack underflow');
                    stack.push(a!);
                    break;
                case 'drop':
                    if (stack.length < 1) throw new Error('stack underflow');
                    stack.pop();
                    break;
                case 'print':
                    if (stack.length < 1) throw new Error('stack underflow');
                    console.log(stack.pop()!.toString());
                    break;
                case 'jmp':
                    ip = program.labels.get(instr.label)!;
                    break;
                case 'jz': {
                    if (stack.length < 1) throw new Error('stack underflow');
                    const val = stack.pop()!;
                    if (val === 0n) {
                        ip = program.labels.get(instr.label)!;
                    }
                    break;
                }
                case 'call': {
                    if (callStack.length >= 1000) throw new Error('call depth');
                    callStack.push(ip);
                    ip = program.labels.get(instr.label)!;
                    break;
                }
                case 'ret':
                    if (callStack.length === 0) throw new Error('return without call');
                    ip = callStack.pop()!;
                    break;
                case 'halt':
                    return;
            }
        } catch (e) {
            if (typeof e === 'string') {
                console.log(`ERR ${e}`);
                process.exit(0);
            }
            throw e;
        }
    }
}

function main(): void {
    let input = '';
    process.stdin.setEncoding('utf8');
    process.stdin.on('data', chunk => input += chunk);
    process.stdin.on('end', () => {
        try {
            const lines = input.split('\n');
            const program = parseProgram(lines);
            runProgram(program);
        } catch (e) {
            if (e instanceof Error) {
                console.log(e.message);
            } else {
                console.log('ERR unknown error');
            }
            process.exit(0);
        }
    });
}

main();
