"use strict";

const fs = require('fs');

function solve() {
    const input = fs.readFileSync(0, 'utf8');
    const lines = input.split(/\r?\n/);
    
    const program = [];
    const labels = new Map();
    const labelDefinitions = []; // To track order of labels for duplicate check

    // 1. Lexing and Pre-processing
    for (let line of lines) {
        line = line.split('#')[0].trim();
        if (!line) continue;

        if (line.endsWith(':')) {
            const labelName = line.slice(0, -1);
            if (!/^[a-zA-Z_][a-zA-Z0-9_]*$/.test(labelName)) {
                // This case isn't explicitly an error in the prompt, 
                // but we treat it as a label definition attempt.
            }
            if (labels.has(labelName)) {
                console.log("ERR duplicate label");
                process.exit(0);
            }
            labels.set(labelName, program.length);
        } else {
            const parts = line.split(/\s+/);
            program.push({
                op: parts[0],
                args: parts.slice(1),
                lineIdx: lines.indexOf(line) // Not strictly needed but helpful
            });
        }
    }

    // 2. Validation
    for (let i = 0; i < program.length; i++) {
        const { op, args } = program[i];
        
        // Opcode and Operand Count Validation
        let valid = true;
        if (op === 'push') {
            if (args.length !== 1 || !/^-?\d+$/.test(args[0])) valid = false;
        } else if (['add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq', 'dup', 'swap', 'over', 'drop', 'print', 'ret', 'halt'].includes(op)) {
            if (args.length !== 0) valid = false;
        } else if (['jmp', 'jz', 'call'].includes(op)) {
            if (args.length !== 1) valid = false;
        } else {
            valid = false;
        }

        if (!valid) {
            console.log("ERR bad instruction");
            process.exit(0);
        }
    }

    // Unknown Label Validation
    for (let i = 0; i < program.length; i++) {
        const { op, args } = program[i];
        if (['jmp', 'jz', 'call'].includes(op)) {
            if (!labels.has(args[0])) {
                console.log("ERR unknown label");
                process.exit(0);
            }
        }
    }

    // 3. Execution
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

        const { op, args } = program[pc];
        
        const checkStack = (n) => {
            if (stack.length < n) {
                console.log("ERR stack underflow");
                process.exit(0);
            }
        };

        if (op === 'push') {
            stack.push(BigInt(args[0]));
            pc++;
        } else if (op === 'add') {
            checkStack(2);
            const b = stack.pop();
            const a = stack.pop();
            stack.push(a + b);
            pc++;
        } else if (op === 'sub') {
            checkStack(2);
            const b = stack.pop();
            const a = stack.pop();
            stack.push(a - b);
            pc++;
        } else if (op === 'mul') {
            checkStack(2);
            const b = stack.pop();
            const a = stack.pop();
            stack.push(a * b);
            pc++;
        } else if (op === 'div') {
            checkStack(2);
            const b = stack.pop();
            const a = stack.pop();
            if (b === 0n) {
                console.log("ERR division by zero");
                process.exit(0);
            }
            stack.push(a / b);
            pc++;
        } else if (op === 'mod') {
            checkStack(2);
            const b = stack.pop();
            const a = stack.pop();
            if (b === 0n) {
                console.log("ERR division by zero");
                process.exit(0);
            }
            stack.push(a % b);
            pc++;
        } else if (op === 'lt') {
            checkStack(2);
            const b = stack.pop();
            const a = stack.pop();
            stack.push(a < b ? 1n : 0n);
            pc++;
        } else if (op === 'eq') {
            checkStack(2);
            const b = stack.pop();
            const a = stack.pop();
            stack.push(a === b ? 1n : 0n);
            pc++;
        } else if (op === 'dup') {
            checkStack(1);
            stack.push(stack[stack.length - 1]);
            pc++;
        } else if (op === 'swap') {
            checkStack(2);
            const b = stack.pop();
            const a = stack.pop();
            stack.push(b);
            stack.push(a);
            pc++;
        } else if (op === 'over') {
            checkStack(2);
            stack.push(stack[stack.length - 2]);
            pc++;
        } else if (op === 'drop') {
            checkStack(1);
            stack.pop();
            pc++;
        } else if (op === 'print') {
            checkStack(1);
            process.stdout.write(stack.pop().toString() + '\n');
            pc++;
        } else if (op === 'jmp') {
            pc = labels.get(args[0]);
        } else if (op === 'jz') {
            checkStack(1);
            const val = stack.pop();
            pc = (val === 0n) ? labels.get(args[0]) : pc + 1;
        } else if (op === 'call') {
            if (callStack.length >= 1000) {
                console.log("ERR call depth");
                process.exit(0);
            }
            callStack.push(pc + 1);
            pc = labels.get(args[0]);
        } else if (op === 'ret') {
            if (callStack.length === 0) {
                console.log("ERR return without call");
                process.exit(0);
            }
            pc = callStack.pop();
        } else if (op === 'halt') {
            process.exit(0);
        } else {
            pc++;
        }
    }
}

solve();
