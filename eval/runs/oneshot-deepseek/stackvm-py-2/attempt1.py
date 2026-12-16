import sys


def main():
    data = sys.stdin.read()
    lines = data.splitlines()

    # Parse lines into labels and instructions
    # Each instruction: (opcode, operands, label_it_has) - label attached to instruction index
    raw_instructions = []  # list of (line_text, attached_labels)
    labels = {}  # name -> instruction index
    pending_labels = []
    duplicate_label = False

    for line in lines:
        # strip comment
        hash_idx = line.find('#')
        if hash_idx >= 0:
            line = line[:hash_idx]
        line = line.strip()
        if not line:
            continue
        # check label definition: ends with ':' and is a single token
        if line.endswith(':'):
            name = line[:-1].strip()
            # must be a valid label name
            if name and (name[0].isalpha() or name[0] == '_') and all(c.isalnum() or c == '_' for c in name):
                # It's a label definition
                if name in labels:
                    duplicate_label = True
                else:
                    labels[name] = len(raw_instructions)
                continue
        # otherwise instruction
        raw_instructions.append(line)

    if duplicate_label:
        print("ERR duplicate label")
        return

    # Now parse instructions
    # opcode -> operand count
    opcodes = {
        'push': 1,
        'add': 0, 'sub': 0, 'mul': 0,
        'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0,
        'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0,
        'jmp': 1, 'jz': 1, 'call': 1,
        'ret': 0,
        'halt': 0,
    }
    jump_ops = {'jmp', 'jz', 'call'}

    instructions = []  # list of (opcode, operand) where operand is int or label name

    for text in raw_instructions:
        parts = text.split()
        op = parts[0]
        if op not in opcodes:
            print("ERR bad instruction")
            return
        expected = opcodes[op]
        if len(parts) - 1 != expected:
            print("ERR bad instruction")
            return
        if op == 'push':
            try:
                val = int(parts[1])
            except ValueError:
                print("ERR bad instruction")
                return
            instructions.append((op, val))
        elif op in jump_ops:
            instructions.append((op, parts[1]))
        else:
            instructions.append((op, None))

    # Validate jump targets
    for op, operand in instructions:
        if op in jump_ops:
            if operand not in labels:
                print("ERR unknown label")
                return

    # Execute
    stack = []
    call_stack = []
    pc = 0
    n = len(instructions)
    steps = 0

    def trunc_div(a, b):
        # truncated toward zero
        q = abs(a) // abs(b)
        if (a < 0) != (b < 0):
            q = -q
        return q

    def trunc_mod(a, b):
        return a - trunc_div(a, b) * b

    output = []

    while True:
        if pc >= n:
            break
        steps += 1
        if steps > 100000:
            output.append("ERR step limit")
            break
        op, operand = instructions[pc]
        pc += 1

        if op == 'push':
            stack.append(operand)
        elif op == 'add':
            if len(stack) < 2:
                output.append("ERR stack underflow"); break
            b = stack.pop(); a = stack.pop()
            stack.append(a + b)
        elif op == 'sub':
            if len(stack) < 2:
                output.append("ERR stack underflow"); break
            b = stack.pop(); a = stack.pop()
            stack.append(a - b)
        elif op == 'mul':
            if len(stack) < 2:
                output.append("ERR stack underflow"); break
            b = stack.pop(); a = stack.pop()
            stack.append(a * b)
        elif op == 'div':
            if len(stack) < 2:
                output.append("ERR stack underflow"); break
            b = stack.pop(); a = stack.pop()
            if b == 0:
                output.append("ERR division by zero"); break
            stack.append(trunc_div(a, b))
        elif op == 'mod':
            if len(stack) < 2:
                output.append("ERR stack underflow"); break
            b = stack.pop(); a = stack.pop()
            if b == 0:
                output.append("ERR division by zero"); break
            stack.append(trunc_mod(a, b))
        elif op == 'lt':
            if len(stack) < 2:
                output.append("ERR stack underflow"); break
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0)
        elif op == 'eq':
            if len(stack) < 2:
                output.append("ERR stack underflow"); break
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0)
        elif op == 'dup':
            if len(stack) < 1:
                output.append("ERR stack underflow"); break
            stack.append(stack[-1])
        elif op == 'swap':
            if len(stack) < 2:
                output.append("ERR stack underflow"); break
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif op == 'over':
            if len(stack) < 2:
                output.append("ERR stack underflow"); break
            stack.append(stack[-2])
        elif op == 'drop':
            if len(stack) < 1:
                output.append("ERR stack underflow"); break
            stack.pop()
        elif op == 'print':
            if len(stack) < 1:
                output.append("ERR stack underflow"); break
            output.append(str(stack.pop()))
        elif op == 'jmp':
            pc = labels[operand]
        elif op == 'jz':
            if len(stack) < 1:
                output.append("ERR stack underflow"); break
            v = stack.pop()
            if v == 0:
                pc = labels[operand]
        elif op == 'call':
            if len(call_stack) >= 1000:
                output.append("ERR call depth"); break
            call_stack.append(pc)
            pc = labels[operand]
        elif op == 'ret':
            if len(call_stack) == 0:
                output.append("ERR return without call"); break
            pc = call_stack.pop()
        elif op == 'halt':
            break

    sys.stdout.write('\n'.join(output))
    if output:
        sys.stdout.write('\n')


if __name__ == '__main__':
    main()
