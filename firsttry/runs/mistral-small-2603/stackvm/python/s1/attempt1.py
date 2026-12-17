import sys
from collections import deque

def main():
    program_lines = [line.rstrip('\n') for line in sys.stdin]
    lines = []
    for line in program_lines:
        # Strip surrounding whitespace
        stripped = line.strip()
        if not stripped:
            continue
        # Check for comments
        if '#' in stripped:
            stripped = stripped[:stripped.index('#')].strip()
        if not stripped:
            continue
        lines.append(stripped)

    # First pass: collect labels and validate program structure
    labels = {}
    instructions = []
    label_defs = set()
    for idx, line in enumerate(lines):
        if ':' in line:
            parts = line.split(':')
            if len(parts) != 2 or not parts[1]:
                # This is an invalid label definition
                print("ERR bad instruction")
                return
            label_name = parts[0].strip()
            if not label_name or not (label_name[0].isalpha() or label_name[0] == '_') or not all(c.isalnum() or c == '_' for c in label_name[1:]):
                print("ERR bad instruction")
                return
            if label_name in label_defs:
                print("ERR duplicate label")
                return
            label_defs.add(label_name)
            labels[label_name] = idx
            instructions.append(('label', label_name))
        else:
            instructions.append(('instruction', line))

    # Second pass: validate instructions
    opcodes = {
        'push': 1,
        'add': 0, 'sub': 0, 'mul': 0,
        'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0,
        'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0,
        'jmp': 1, 'jz': 1,
        'call': 1,
        'ret': 0,
        'halt': 0,
    }

    # Validate each instruction
    for idx, (itype, content) in enumerate(instructions):
        if itype == 'label':
            continue
        parts = content.split()
        if not parts:
            print("ERR bad instruction")
            return
        opcode = parts[0]
        if opcode not in opcodes:
            print("ERR bad instruction")
            return
        expected_operands = opcodes[opcode]
        if len(parts) - 1 != expected_operands:
            print("ERR bad instruction")
            return
        if opcode == 'push':
            try:
                int(parts[1])
            except ValueError:
                print("ERR bad instruction")
                return

    # Third pass: validate operands for jmp/jz/call
    for idx, (itype, content) in enumerate(instructions):
        if itype == 'label':
            continue
        parts = content.split()
        opcode = parts[0]
        if opcode in ('jmp', 'jz', 'call'):
            label_name = parts[1]
            if label_name not in labels:
                print("ERR unknown label")
                return

    # Now execute the program
    stack = []
    call_stack = []
    pc = 0
    step_count = 0
    max_steps = 100000
    max_call_depth = 1000

    while pc < len(instructions):
        step_count += 1
        if step_count > max_steps:
            print("ERR step limit")
            return

        itype, content = instructions[pc]
        if itype == 'label':
            pc += 1
            continue

        parts = content.split()
        opcode = parts[0]

        try:
            if opcode == 'push':
                val = int(parts[1])
                stack.append(val)
                pc += 1
            elif opcode == 'add':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                stack.append(a + b)
                pc += 1
            elif opcode == 'sub':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                stack.append(a - b)
                pc += 1
            elif opcode == 'mul':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                stack.append(a * b)
                pc += 1
            elif opcode == 'div':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                if b == 0:
                    raise RuntimeError("division by zero")
                # Quotient truncated toward zero
                if (a < 0) ^ (b < 0):
                    stack.append(-(abs(a) // abs(b)))
                else:
                    stack.append(a // b)
                pc += 1
            elif opcode == 'mod':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                if b == 0:
                    raise RuntimeError("division by zero")
                r = a % b
                # Ensure remainder has the sign of a (dividend)
                if a < 0 and r > 0:
                    r -= abs(b)
                elif a >= 0 and r < 0:
                    r += abs(b)
                stack.append(r)
                pc += 1
            elif opcode == 'lt':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                stack.append(1 if a < b else 0)
                pc += 1
            elif opcode == 'eq':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                stack.append(1 if a == b else 0)
                pc += 1
            elif opcode == 'dup':
                if len(stack) < 1:
                    raise RuntimeError("stack underflow")
                stack.append(stack[-1])
                pc += 1
            elif opcode == 'swap':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                stack[-1], stack[-2] = stack[-2], stack[-1]
                pc += 1
            elif opcode == 'over':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                stack.append(stack[-2])
                pc += 1
            elif opcode == 'drop':
                if len(stack) < 1:
                    raise RuntimeError("stack underflow")
                stack.pop()
                pc += 1
            elif opcode == 'print':
                if len(stack) < 1:
                    raise RuntimeError("stack underflow")
                val = stack.pop()
                print(val)
                pc += 1
            elif opcode == 'jmp':
                label = parts[1]
                pc = labels[label]
            elif opcode == 'jz':
                if len(stack) < 1:
                    raise RuntimeError("stack underflow")
                val = stack.pop()
                label = parts[1]
                if val == 0:
                    pc = labels[label]
                else:
                    pc += 1
            elif opcode == 'call':
                label = parts[1]
                if len(call_stack) >= max_call_depth:
                    raise RuntimeError("call depth")
                call_stack.append(pc + 1)
                pc = labels[label]
            elif opcode == 'ret':
                if not call_stack:
                    raise RuntimeError("return without call")
                pc = call_stack.pop()
            elif opcode == 'halt':
                break
            else:
                raise RuntimeError("bad instruction")
        except RuntimeError as e:
            print(f"ERR {e}")
            return

if __name__ == '__main__':
    main()
