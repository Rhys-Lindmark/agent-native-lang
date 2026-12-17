"use strict";

const fs = require('fs');

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    const program = [];
    const labels = new Map();
    
    // Lexing and Parsing
    for (let line of lines) {
        // Remove comments
        line = line.split('#')[0].trim();
        if (!line) continue;

        if (line.endsWith(':')) {
            const labelName = line.slice(0, -1);
            if (!/^[a-zA-Z_][a-zA-Z0-9_]*$/.test(labelName)) {
                // This case isn't explicitly an error in the prompt, 
                // but the prompt says name = letter/underscore...
                // We treat it as a label if it ends with :
            }
            if (labels.has(labelName)) {
                console.log("ERR duplicate label");
                process.exit(0);
            }
            labels.set(labelName, program.length);
        } else {
            const parts = line.split(/\s+/);
            const opcode = parts[0];
            const args = parts.slice(1);
            program.push({ opcode, args });
        }
    }

    // Static Validation: Bad Instructions
    for (let i = 0; i < program.length; i++) {
        const { opcode, args } = program[i];
        let valid = true;
        let argCount = args.length;

        switch (opcode) {
            case 'push':
                if (argCount !== 1 || !/^-?\d+$/.test(args[0])) valid = false;
                break;
            case 'add': case 'sub': case 'mul': case 'div': case 'mod':
            case 'lt': case 'eq': case 'dup': case 'swap': case 'over':
            case 'drop': case 'print': case 'ret': case 'halt':
                if (argCount !== 0) valid = false;
                break;
            case 'jmp': case 'jz': case 'call':
                if (argCount !== 1) valid = false;
                break;
            default:
                valid = false;
        }
        if (!valid) {
            console.log("ERR bad instruction");
            process.exit(0);
        }
    }

    // Static Validation: Unknown Labels
    for (let i = 0; i < program.length; i++) {
        const { opcode, args } = program[i];
        if ((opcode === 'jmp' || opcode === 'jz' || opcode === 'call') && !labels.has(args[0])) {
            console.log("ERR unknown label");
            process.exit(0);
        }
    }

    // Execution
    const stack = [];
    const callStack = [];
    let pc = 0;
    let steps = 0;

    while (pc < program.length) {
        if (steps >= 100000) {
            console.log("ERR step limit");
            process.exit(0);
        }
        steps++;

        const { opcode, args } = program[pc];

        try {
            if (opcode === 'push') {
                stack.push(BigInt(args[0]));
                pc++;
            } else if (opcode === 'add') {
                if (stack.length < 2) throw new Error("stack underflow");
                const b = stack.pop();
                const a = stack.pop();
                stack.push(a + b);
                pc++;
            } else if (opcode === 'sub') {
                if (stack.length < 2) throw new Error("stack underflow");
                const b = stack.pop();
                const a = stack.pop();
                stack.push(a - b);
                pc++;
            } else if (opcode === 'mul') {
                if (stack.length < 2) throw new Error("stack underflow");
                const b = stack.pop();
                const a = stack.pop();
                stack.push(a * b);
                pc++;
            } else if (opcode === 'div') {
                if (stack.length < 2) throw new Error("stack underflow");
                const b = stack.pop();
                const a = stack.pop();
                if (b === 0n) { console.log("ERR division by zero"); process.exit(0); }
                stack.push(a / b);
                pc++;
            } else if (opcode === 'mod') {
                if (stack.length < 2) throw new Error("stack underflow");
                const b = stack.pop();
                const a = stack.pop();
                if (b === 0n) { console.log("ERR division by zero"); process.exit(0); }
                stack.push(a % b);
                pc++;
            } else if (opcode === 'lt') {
                if (stack.length < 2) throw new Error("stack underflow");
                const b = stack.pop();
                const a = stack.pop();
                stack.push(a < b ? 1n : 0n);
                pc++;
            } else if (opcode === 'eq') {
                if (stack.length < 2) throw new Error("stack underflow");
                const b = stack.pop();
                const a = stack.pop();
                stack.push(a === b ? 1n : 0n);
                pc++;
            } else if (opcode === 'dup') {
                if (stack.length < 1) throw new Error("stack underflow");
                stack.push(stack[stack.length - 1]);
                pc++;
            } else if (opcode === 'swap') {
                if (stack.length < 2) throw new Error("stack underflow");
                const b = stack.pop();
                const a = stack.pop();
                stack.push(b);
                stack.push(a);
                pc++;
            } else if (opcode === 'over') {
                if (stack.length < 2) throw new Error("stack underflow");
                stack.push(stack[stack.length - 2]);
                pc++;
            } else if (opcode === 'drop') {
                if (stack.length < 1) throw new Error("stack underflow");
                stack.pop();
                pc++;
            } else if (opcode === 'print') {
                if (stack.length < 1) throw new Error("stack underflow");
                console.log(stack.pop().toString());
                pc++;
            } else if (opcode === 'jmp') {
                pc = labels.get(args[0]);
            } else if (opcode === 'jz') {
                if (stack.length < 1) throw new Error("stack underflow");
                const val = stack.pop();
                pc = (val === 0n) ? labels.get(args[0]) : pc + 1;
            } else if (opcode === 'call') {
                if (callStack.length >= 1000) { console.log("ERR call depth"); process.exit(0); }
                callStack.push(pc + 1);
                pc = labels.get(args[0]);
            } else if (opcode === 'ret') {
                if (callStack.length === 0) { console.log("ERR return without call"); process.exit(0); }
                pc = callStack.pop();
            } else if (opcode === 'halt') {
                process.exit(0);
            }
        } catch (e) {
            if (e.message === "stack underflow") {
                console.log("ERR stack underflow");
            } else {
                console.log(e.message);
            }
            process.exit(0);
        }
    }
}

solve();

