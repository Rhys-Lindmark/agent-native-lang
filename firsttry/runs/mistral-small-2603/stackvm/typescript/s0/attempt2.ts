/// <reference types="node" />

type LabelMap = Map<string, number>;
type Instruction =
    | { op: "push", value: bigint }
    | { op: "add" | "sub" | "mul" | "div" | "mod" | "lt" | "eq" | "dup" | "swap" | "over" | "drop" | "print" | "halt" }
    | { op: "jmp", label: string }
    | { op: "jz", label: string }
    | { op: "call", label: string }
    | { op: "ret" };

class StackMachine {
    private static readonly MAX_CALL_DEPTH = 1000;
    private static readonly MAX_STEPS = 100000;

    private instructions: Instruction[] = [];
    private labelMap: LabelMap = new Map();
    private stack: bigint[] = [];
    private callStack: number[] = [];
    private pc: number = 0;
    private steps: number = 0;

    validateAndRun(input: string): void {
        try {
            this.parseAndValidate(input);
            this.run();
        } catch (e) {
            if (e instanceof Error) {
                const output = this.getCurrentOutput();
                if (output.length > 0) {
                    console.log(output.join('\n'));
                }
                console.error(`ERR ${e.message}`);
            }
            process.exit(0);
        }
    }

    private getCurrentOutput(): string[] {
        return this.stack.map(v => v.toString());
    }

    private parseAndValidate(input: string): void {
        const lines = input.split('\n');
        let currentLabel: string | null = null;

        for (const line of lines) {
            const trimmed = line.trim();
            if (trimmed === '' || trimmed.startsWith('#')) continue;

            const labelMatch = trimmed.match(/^([a-zA-Z_][a-zA-Z0-9_]*):$/);
            if (labelMatch) {
                const label = labelMatch[1];
                if (this.labelMap.has(label)) {
                    throw new Error("duplicate label");
                }
                currentLabel = label;
                this.labelMap.set(label, this.instructions.length);
                continue;
            }

            const parts = trimmed.split(/\s+/).filter(p => p !== '');
            if (parts.length === 0) continue;

            const op = parts[0] as string;
            switch (op) {
                case "push": {
                    if (parts.length !== 2) throw new Error("bad instruction");
                    try {
                        const value = BigInt(parts[1]);
                        this.instructions.push({ op: "push", value });
                    } catch {
                        throw new Error("bad instruction");
                    }
                    break;
                }
                case "add":
                case "sub":
                case "mul":
                case "div":
                case "mod":
                case "lt":
                case "eq":
                case "dup":
                case "swap":
                case "over":
                case "drop":
                case "print":
                case "halt":
                    if (parts.length !== 1) throw new Error("bad instruction");
                    this.instructions.push({ op: op as any });
                    break;
                case "jmp":
                case "jz":
                case "call": {
                    if (parts.length !== 2) throw new Error("bad instruction");
                    const label = parts[1];
                    this.instructions.push({ op: op as any, label });
                    break;
                }
                case "ret":
                    if (parts.length !== 1) throw new Error("bad instruction");
                    this.instructions.push({ op: "ret" });
                    break;
                default:
                    throw new Error("bad instruction");
            }
        }

        // Validate labels in instructions
        for (const instr of this.instructions) {
            if (instr.op === "jmp" || instr.op === "jz" || instr.op === "call") {
                if (!this.labelMap.has(instr.label)) {
                    throw new Error("unknown label");
                }
            }
        }
    }

    private run(): void {
        while (this.pc < this.instructions.length) {
            if (this.steps++ >= StackMachine.MAX_STEPS) {
                throw new Error("step limit");
            }

            const instr = this.instructions[this.pc];
            switch (instr.op) {
                case "push":
                    this.stack.push(instr.value);
                    this.pc++;
                    break;
                case "add": {
                    if (this.stack.length < 2) throw new Error("stack underflow");
                    const b = this.stack.pop()!;
                    const a = this.stack.pop()!;
                    this.stack.push(a + b);
                    this.pc++;
                    break;
                }
                case "sub": {
                    if (this.stack.length < 2) throw new Error("stack underflow");
                    const b = this.stack.pop()!;
                    const a = this.stack.pop()!;
                    this.stack.push(a - b);
                    this.pc++;
                    break;
                }
                case "mul": {
                    if (this.stack.length < 2) throw new Error("stack underflow");
                    const b = this.stack.pop()!;
                    const a = this.stack.pop()!;
                    this.stack.push(a * b);
                    this.pc++;
                    break;
                }
                case "div": {
                    if (this.stack.length < 2) throw new Error("stack underflow");
                    const b = this.stack.pop()!;
                    const a = this.stack.pop()!;
                    if (b === 0n) throw new Error("division by zero");
                    this.stack.push(a / b);
                    this.pc++;
                    break;
                }
                case "mod": {
                    if (this.stack.length < 2) throw new Error("stack underflow");
                    const b = this.stack.pop()!;
                    const a = this.stack.pop()!;
                    if (b === 0n) throw new Error("division by zero");
                    this.stack.push(a % b);
                    this.pc++;
                    break;
                }
                case "lt": {
                    if (this.stack.length < 2) throw new Error("stack underflow");
                    const b = this.stack.pop()!;
                    const a = this.stack.pop()!;
                    this.stack.push(a < b ? 1n : 0n);
                    this.pc++;
                    break;
                }
                case "eq": {
                    if (this.stack.length < 2) throw new Error("stack underflow");
                    const b = this.stack.pop()!;
                    const a = this.stack.pop()!;
                    this.stack.push(a === b ? 1n : 0n);
                    this.pc++;
                    break;
                }
                case "dup": {
                    if (this.stack.length < 1) throw new Error("stack underflow");
                    this.stack.push(this.stack[this.stack.length - 1]);
                    this.pc++;
                    break;
                }
                case "swap": {
                    if (this.stack.length < 2) throw new Error("stack underflow");
                    const a = this.stack.pop()!;
                    const b = this.stack.pop()!;
                    this.stack.push(a);
                    this.stack.push(b);
                    this.pc++;
                    break;
                }
                case "over": {
                    if (this.stack.length < 2) throw new Error("stack underflow");
                    this.stack.push(this.stack[this.stack.length - 2]);
                    this.pc++;
                    break;
                }
                case "drop": {
                    if (this.stack.length < 1) throw new Error("stack underflow");
                    this.stack.pop();
                    this.pc++;
                    break;
                }
                case "print": {
                    if (this.stack.length < 1) throw new Error("stack underflow");
                    const value = this.stack.pop()!;
                    console.log(value.toString());
                    this.pc++;
                    break;
                }
                case "jmp": {
                    const target = this.labelMap.get(instr.label)!;
                    this.pc = target;
                    break;
                }
                case "jz": {
                    if (this.stack.length < 1) throw new Error("stack underflow");
                    const value = this.stack.pop()!;
                    if (value === 0n) {
                        const target = this.labelMap.get(instr.label)!;
                        this.pc = target;
                    } else {
                        this.pc++;
                    }
                    break;
                }
                case "call": {
                    if (this.callStack.length >= StackMachine.MAX_CALL_DEPTH) {
                        throw new Error("call depth");
                    }
                    const target = this.labelMap.get(instr.label)!;
                    this.callStack.push(this.pc + 1);
                    this.pc = target;
                    break;
                }
                case "ret": {
                    if (this.callStack.length === 0) {
                        throw new Error("return without call");
                    }
                    const target = this.callStack.pop()!;
                    this.pc = target;
                    break;
                }
                case "halt":
                    return;
            }
        }
    }
}

const input = require('fs').readFileSync(0, 'utf-8');
new StackMachine().validateAndRun(input);
