const readline = require('readline');

class StackMachine {
    constructor() {
        this.labels = new Map();
        this.instructions = [];
        this.callStack = [];
        this.dataStack = [];
        this.currentLine = 0;
    }

    parseProgram(lines) {
        let i = 0;
        while (i < lines.length) {
            const line = lines[i].trim();
            if (line === '' || line.startsWith('#')) {
                i++;
                continue;
            }

            // Check for label
            const labelMatch = line.match(/^([a-zA-Z_][a-zA-Z0-9_]*):$/);
            if (labelMatch) {
                const label = labelMatch[1];
                if (this.labels.has(label)) {
                    console.error('ERR duplicate label');
                    process.exit(0);
                }
                this.labels.set(label, this.instructions.length);
                i++;
                continue;
            }

            // Parse instruction
            const parts = line.split(/\s+/).filter(p => p !== '');
            if (parts.length === 0) {
                i++;
                continue;
            }

            const opcode = parts[0];
            const operands = parts.slice(1);

            this.instructions.push({ opcode, operands });
            i++;
        }
    }

    validateProgram() {
        for (const instr of this.instructions) {
            switch (instr.opcode) {
                case 'push':
                    if (instr.operands.length !== 1) {
                        console.error('ERR bad instruction');
                        process.exit(0);
                    }
                    if (!/^-?\d+$/.test(instr.operands[0])) {
                        console.error('ERR bad instruction');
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
                    if (instr.operands.length !== 0) {
                        console.error('ERR bad instruction');
                        process.exit(0);
                    }
                    break;
                case 'jmp':
                case 'jz':
                case 'call':
                    if (instr.operands.length !== 1) {
                        console.error('ERR bad instruction');
                        process.exit(0);
                    }
                    if (!this.labels.has(instr.operands[0])) {
                        console.error('ERR unknown label');
                        process.exit(0);
                    }
                    break;
                case 'ret':
                    if (instr.operands.length !== 0) {
                        console.error('ERR bad instruction');
                        process.exit(0);
                    }
                    break;
                case 'halt':
                    if (instr.operands.length !== 0) {
                        console.error('ERR bad instruction');
                        process.exit(0);
                    }
                    break;
                default:
                    console.error('ERR bad instruction');
                    process.exit(0);
            }
        }
    }

    run() {
        let pc = 0;
        const maxSteps = 100000;

        while (pc < this.instructions.length) {
            if (this.instructions.length - pc > maxSteps) {
                console.error('ERR step limit');
                process.exit(0);
            }

            const instr = this.instructions[pc];
            let a, b;

            try {
                switch (instr.opcode) {
                    case 'push':
                        this.dataStack.push(BigInt(instr.operands[0]));
                        break;
                    case 'add':
                        if (this.dataStack.length < 2) throw new Error('stack underflow');
                        b = this.dataStack.pop();
                        a = this.dataStack.pop();
                        this.dataStack.push(a + b);
                        break;
                    case 'sub':
                        if (this.dataStack.length < 2) throw new Error('stack underflow');
                        b = this.dataStack.pop();
                        a = this.dataStack.pop();
                        this.dataStack.push(a - b);
                        break;
                    case 'mul':
                        if (this.dataStack.length < 2) throw new Error('stack underflow');
                        b = this.dataStack.pop();
                        a = this.dataStack.pop();
                        this.dataStack.push(a * b);
                        break;
                    case 'div':
                        if (this.dataStack.length < 2) throw new Error('stack underflow');
                        b = this.dataStack.pop();
                        a = this.dataStack.pop();
                        if (b === 0n) throw new Error('division by zero');
                        this.dataStack.push(a / b);
                        break;
                    case 'mod':
                        if (this.dataStack.length < 2) throw new Error('stack underflow');
                        b = this.dataStack.pop();
                        a = this.dataStack.pop();
                        if (b === 0n) throw new Error('division by zero');
                        this.dataStack.push(a % b);
                        break;
                    case 'lt':
                        if (this.dataStack.length < 2) throw new Error('stack underflow');
                        b = this.dataStack.pop();
                        a = this.dataStack.pop();
                        this.dataStack.push(a < b ? 1n : 0n);
                        break;
                    case 'eq':
                        if (this.dataStack.length < 2) throw new Error('stack underflow');
                        b = this.dataStack.pop();
                        a = this.dataStack.pop();
                        this.dataStack.push(a === b ? 1n : 0n);
                        break;
                    case 'dup':
                        if (this.dataStack.length < 1) throw new Error('stack underflow');
                        this.dataStack.push(this.dataStack[this.dataStack.length - 1]);
                        break;
                    case 'swap':
                        if (this.dataStack.length < 2) throw new Error('stack underflow');
                        [this.dataStack[this.dataStack.length - 1], this.dataStack[this.dataStack.length - 2]] =
                        [this.dataStack[this.dataStack.length - 2], this.dataStack[this.dataStack.length - 1]];
                        break;
                    case 'over':
                        if (this.dataStack.length < 2) throw new Error('stack underflow');
                        this.dataStack.push(this.dataStack[this.dataStack.length - 2]);
                        break;
                    case 'drop':
                        if (this.dataStack.length < 1) throw new Error('stack underflow');
                        this.dataStack.pop();
                        break;
                    case 'print':
                        if (this.dataStack.length < 1) throw new Error('stack underflow');
                        console.log(this.dataStack.pop().toString());
                        break;
                    case 'jmp':
                        pc = this.labels.get(instr.operands[0]) - 1;
                        break;
                    case 'jz':
                        if (this.dataStack.length < 1) throw new Error('stack underflow');
                        if (this.dataStack.pop() === 0n) {
                            pc = this.labels.get(instr.operands[0]) - 1;
                        }
                        break;
                    case 'call':
                        if (this.callStack.length >= 1000) throw new Error('call depth');
                        this.callStack.push(pc);
                        pc = this.labels.get(instr.operands[0]) - 1;
                        break;
                    case 'ret':
                        if (this.callStack.length === 0) throw new Error('return without call');
                        pc = this.callStack.pop() - 1;
                        break;
                    case 'halt':
                        return;
                }
            } catch (e) {
                console.error(`ERR ${e.message}`);
                process.exit(0);
            }

            pc++;
        }
    }
}

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
    terminal: false
});

const lines = [];
rl.on('line', (line) => {
    lines.push(line);
});

rl.on('close', () => {
    const machine = new StackMachine();

    machine.parseProgram(lines);
    machine.validateProgram();
    machine.run();
});
