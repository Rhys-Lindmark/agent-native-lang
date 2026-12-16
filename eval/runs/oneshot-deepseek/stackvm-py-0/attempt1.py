import sys


def main():
    data = sys.stdin.read()
    raw_lines = data.split('\n')

    # Lexing: strip comments and whitespace, skip empty lines
    lines = []
    for line in raw_lines:
        idx = line.find('#')
        if idx != -1:
            line = line[:idx]
        line = line.strip()
        if line:
            lines.append(line)

    # Parse into labels and instructions
    labels = {}
    instructions = []  # list of (opcode, operands, line_for_error?) just opcode+operands
    # We need to map label -> instruction index (position in instructions list)
    # A label on a line points at the next instruction.

    def is_label_def(s):
        # name:  where name = letter or underscore, then letters/digits/underscores
        if not s.endswith(':'):
            return None
        name = s[:-1]
        if not name:
            return None
        c0 = name[0]
        if not (c0.isalpha() or c0 == '_'):
            return None
        for c in name[1:]:
            if not (c.isalnum() or c == '_'):
                return None
        return name

    duplicate_label = False
    seen_labels = {}

    for line in lines:
        lname = is_label_def(line)
        if lname is not None:
            if lname in seen_labels:
                duplicate_label = True
            else:
                seen_labels[lname] = len(instructions)
            continue
        parts = line.split()
        op = parts[0]
        operands = parts[1:]
        instructions.append((op, operands))

    if duplicate_label:
        print("ERR duplicate label")
        return

    # Validate instructions
    # opcode -> (min operands, max operands) exact for most
    no_operand_ops = {'add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq', 'dup',
                      'swap', 'over', 'drop', 'print', 'ret', 'halt'}
    one_label_ops = {'jmp', 'jz', 'call'}
    push_op = 'push'

    def is_integer(s):
        if not s:
            return False
        i = 0
        if s[0] == '-':
            i = 1
            if i >= len(s):
                return False
        for c in s[i:]:
            if not c.isdigit():
                return False
        return True

    # First check bad instruction for all
    for op, operands in instructions:
        if op == push_op:
            if len(operands) != 1 or not is_integer(operands[0]):
                print("ERR bad instruction")
                return
        elif op in no_operand_ops:
            if len(operands) != 0:
                print("ERR bad instruction")
                return
        elif op in one_label_ops:
            if len(operands) != 1:
                print("ERR bad instruction")
                return
        else:
            print("ERR bad instruction")
            return

    # Then check unknown labels
    for op, operands in instructions:
        if op in one_label_ops:
            if operands[0] not in seen_labels:
                print("ERR unknown label")
                return

    # Execution
    stack = []
    call_stack = []
    out = []

    # Program counter
    pc = 0
    n = len(instructions)
    step_count = 0

    # Resolve label to instruction index
    label_pos = seen_labels  # name -> index

    def err(msg):
        # print output so far then error
        sys.stdout.write(''.join(out))
        sys.stdout.write(msg + '\n')
        sys.exit(0)

    while True:
        if pc < 0 or pc >= n:
            # falls off end: stop (after last instruction)
            break
        step_count += 1
        if step_count > 100000:
            err("ERR step limit")

        op, operands = instructions[pc]

        if op == 'push':
            stack.append(int(operands[0]))
            pc += 1
        elif op == 'add':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a + b)
            pc += 1
        elif op == 'sub':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a - b)
            pc += 1
        elif op == 'mul':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a * b)
            pc += 1
        elif op == 'div':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            if b == 0:
                err("ERR division by zero")
            # truncated toward zero
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q)
            pc += 1
        elif op == 'mod':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            if b == 0:
                err("ERR division by zero")
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            stack.append(r)
            pc += 1
        elif op == 'lt':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(1 if a < b else 0)
            pc += 1
        elif op == 'eq':
            if len(stack) < 2:
                err("ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(1 if a == b else 0)
            pc += 1
        elif op == 'dup':
            if len(stack) < 1:
                err("ERR stack underflow")
            stack.append(stack[-1])
            pc += 1
        elif op == 'swap':
            if len(stack) < 2:
                err("ERR stack underflow")
            stack[-1], stack[-2] = stack[-2], stack[-1]
            pc += 1
        elif op == 'over':
            if len(stack) < 2:
                err("ERR stack underflow")
            stack.append(stack[-2])
            pc += 1
        elif op == 'drop':
            if len(stack) < 1:
                err("ERR stack underflow")
            stack.pop()
            pc += 1
        elif op == 'print':
            if len(stack) < 1:
                err("ERR stack underflow")
            v = stack.pop()
            out.append(str(v) + '\n')
            pc += 1
        elif op == 'jmp':
            pc = label_pos[operands[0]]
        elif op == 'jz':
            if len(stack) < 1:
                err("ERR stack underflow")
            v = stack.pop()
            if v == 0:
                pc = label_pos[operands[0]]
            else:
                pc += 1
        elif op == 'call':
            if len(call_stack) >= 1000:
                err("ERR call depth")
            call_stack.append(pc + 1)
            pc = label_pos[operands[0]]
        elif op == 'ret':
            if not call_stack:
                err("ERR return without call")
            pc = call_stack.pop()
        elif op == 'halt':
            break
        else:
            # Should not happen due to validation
            err("ERR bad instruction")

    sys.stdout.write(''.join(out))


if __name__ == '__main__':
    main()
