#!/usr/bin/env node
'use strict';

const fs = require('fs');

const MAX_CALL_DEPTH = 1000;
const MAX_STEPS = 100000;

function main() {
    const input = fs.readFileSync(0, 'utf-8');
    const { program, labels, errors } = parseProgram(input);
    if (errors.length > 0) {
        console.error(errors[0]);
        process.exit(0);
    }

    const { output, runtimeError } = runProgram(program, labels);
    if (runtimeError) {
        console.error(runtimeError);
        process.exit(0);
    }
    console.log(output.join('\n'));
}

function parseProgram(input) {
    const lines = input.split('\n');
    const program = [];
    const labels = {};
    const errors = [];

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].replace(/#.*$/, '').trim();
        if (line === '') continue;

        if (line.endsWith(':')) {
            const labelName = line.slice(0, -1).trim();
            if (!/^[a-zA-Z_][a-zA-Z0-9_]*$/.test(labelName)) {
                errors.push('ERR bad instruction');
                continue;
            }
            if (labels[labelName] !== undefined) {
                errors.push('ERR duplicate label');
            } else {
                labels[labelName] = program.length;
            }
            continue;
        }

        const parts = line.split(/\s+/);
        if (parts.length === 0) continue;

        const opcode = parts[0];
        const operands = parts.slice(1);

        if (opcode === 'push') {
            if (operands.length !== 1 || !/^-?\d+$/.test(operands[0])) {
                errors.push('ERR bad instruction');
                continue;
            }
            program.push({ opcode, operands: [operands[0]] });
        } else if (['add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq', 'dup', 'swap', 'over', 'drop', 'print', 'halt'].includes(opcode)) {
            if (operands.length !== 0) {
                errors.push('ERR bad instruction');
                continue;
            }
            program.push({ opcode });
        } else if (opcode === 'jmp' || opcode === 'jz' || opcode === 'call') {
            if (operands.length !== 1) {
                errors.push('ERR bad instruction');
                continue;
            }
            program.push({ opcode, operands });
        } else if (opcode === 'ret') {
            if (operands.length !== 0) {
                errors.push('ERR bad instruction');
                continue;
            }
            program.push({ opcode });
        } else {
            errors.push('ERR bad instruction');
        }
    }

    // Check for unknown labels
    for (let i = 0; i < program.length; i++) {
        const { opcode, operands } = program[i];
        if (opcode === 'jmp' || opcode === 'jz' || opcode === 'call') {
            const labelName = operands[0];
            if (labels[labelName] === undefined) {
                errors.push('ERR unknown label');
                break;
            }
        }
    }

    return { program, labels, errors };
}

function runProgram(program, labels) {
    const stack = [];
    const callStack = [];
    let pc = 0;
    let steps = 0;
    const output = [];

    while (pc < program.length) {
        steps++;
        if (steps > MAX_STEPS) {
            return { output, runtimeError: 'ERR step limit' };
        }

        const { opcode, operands } = program[pc];
        try {
            switch (opcode) {
                case 'push':
                    stack.push(BigInt(operands[0]));
                    break;
                case 'add':
                    ensureStackSize(stack, 2, 'ERR stack underflow');
                    stack.push(stack.pop() + stack.pop());
                    break;
                case 'sub':
                    ensureStackSize(stack, 2, 'ERR stack underflow');
                    const b = stack.pop();
                    const a = stack.pop();
                    stack.push(a - b);
                    break;
                case 'mul':
                    ensureStackSize(stack, 2, 'ERR stack underflow');
                    stack.push(stack.pop() * stack.pop());
                    break;
                case 'div':
                    ensureStackSize(stack, 2, 'ERR stack underflow');
                    const divisor = stack.pop();
                    if (divisor === 0n) return { output, runtimeError: 'ERR division by zero' };
                    const dividend = stack.pop();
                    stack.push(dividend / divisor);
                    break;
                case 'mod':
                    ensureStackSize(stack, 2, 'ERR stack underflow');
                    const modDivisor = stack.pop();
                    if (modDivisor === 0n) return { output, runtimeError: 'ERR division by zero' };
                    const modDividend = stack.pop();
                    stack.push(modDividend % modDivisor);
                    break;
                case 'lt':
                    ensureStackSize(stack, 2, 'ERR stack underflow');
                    stack.push(stack.pop() < stack.pop() ? 1n : 0n);
                    break;
                case 'eq':
                    ensureStackSize(stack, 2, 'ERR stack underflow');
                    stack.push(stack.pop() === stack.pop() ? 1n : 0n);
                    break;
                case 'dup':
                    ensureStackSize(stack, 1, 'ERR stack underflow');
                    stack.push(stack[stack.length - 1]);
                    break;
                case 'swap':
                    ensureStackSize(stack, 2, 'ERR stack underflow');
                    const top = stack.pop();
                    const second = stack.pop();
                    stack.push(top);
                    stack.push(second);
                    break;
                case 'over':
                    ensureStackSize(stack, 2, 'ERR stack underflow');
                    stack.push(stack[stack.length - 2]);
                    break;
                case 'drop':
                    ensureStackSize(stack, 1, 'ERR stack underflow');
                    stack.pop();
                    break;
                case 'print':
                    ensureStackSize(stack, 1, 'ERR stack underflow');
                    output.push(stack.pop().toString());
                    break;
                case 'jmp':
                    pc = labels[operands[0]];
                    if (pc === undefined) return { output, runtimeError: 'ERR unknown label' };
                    continue;
                case 'jz':
                    ensureStackSize(stack, 1, 'ERR stack underflow');
                    const cond = stack.pop();
                    if (cond === 0n) {
                        pc = labels[operands[0]];
                        if (pc === undefined) return { output, runtimeError: 'ERR unknown label' };
                        continue;
                    }
                    break;
                case 'call':
                    ensureStackSize(stack, 0, 'ERR call depth');
                    if (callStack.length >= MAX_CALL_DEPTH) {
                        return { output, runtimeError: 'ERR call depth' };
                    }
                    callStack.push(pc + 1);
                    pc = labels[operands[0]];
                    if (pc === undefined) return { output, runtimeError: 'ERR unknown label' };
                    continue;
                case 'ret':
                    if (callStack.length === 0) {
                        return { output, runtimeError: 'ERR return without call' };
                    }
                    pc = callStack.pop() - 1; // -1 because of the loop increment
                    break;
                case 'halt':
                    return { output, runtimeError: null };
                default:
                    return { output, runtimeError: 'ERR bad instruction' };
            }
        } catch (e) {
            if (e.message === 'ERR stack underflow') {
                return { output, runtimeError: e.message };
            }
            return { output, runtimeError: 'ERR stack underflow' };
        }
        pc++;
    }

    return { output, runtimeError: null };
}

function ensureStackSize(stack, required, error) {
    if (stack.length < required) {
        throw new Error(error);
    }
}

main();
