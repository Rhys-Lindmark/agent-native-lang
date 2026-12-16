import sys

def main():
    data = sys.stdin.read()
    lines = data.split('\n')

    # First pass: strip comments and whitespace, collect non-empty lines
    raw = []
    for line in lines:
        idx = line.find('#')
        if idx != -1:
            line = line[:idx]
        line = line.strip()
        if line:
            raw.append(line)

    # Parse into labels and instructions
    labels = {}
    instructions = []  # list of (opcode, operands, line_index)
    duplicate_label = False

    def is_label(line):
        # name: with nothing after colon
        if not line.endswith(':'):
            return False
        name = line[:-1]
        if not name:
            return False
        c = name[0]
        if not (c.isalpha() or c == '_'):
            return False
        for ch in name[1:]:
            if not (ch.isalnum() or ch == '_'):
                return False
        # must be pure ASCII letters? Use isalpha which may include unicode; restrict
        # Task says letter or underscore. We'll accept ASCII letters.
        for ch in name:
            if not (('a' <= ch <= 'z') or ('A' <= ch <= 'Z') or ch == '_' or ('0' <= ch <= '9')):
                return False
        # first char check already done, but digits not allowed as first
        return True

    for line in raw:
        if is_label(line):
            name = line[:-1]
            if name in labels:
                duplicate_label = True
            else:
                labels[name] = len(instructions)
        else:
            parts = line.split()
            opcode = parts[0]
            operands = parts[1:]
            instructions.append((opcode, operands))

    if duplicate_label:
        print("ERR duplicate label")
        return

    # Validate instructions
    def parse_int(s):
        # optional leading '-', then digits
        if not s:
            return None
        t = s
        if t[0] == '-':
            t = t[1:]
            if not t:
                return None
        for ch in t:
            if not ('0' <= ch <= '9'):
                return None
        try:
            return int(s)
        except ValueError:
            return None

    # Opcode -> expected operand count
    simple_ops = {
        'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0,
        'drop': 0, 'print': 0, 'ret': 0, 'halt': 0,
    }
    jump_ops = {'jmp': 1, 'jz': 1, 'call': 1}

    # We'll store parsed instructions as (opcode, arg) where arg is int for push,
    # label name for jumps, else None
    parsed = []

    for opcode, operands in instructions:
        if opcode == 'push':
            if len(operands) != 1:
                print("ERR bad instruction")
                return
            val = parse_int(operands[0])
            if val is None:
                print("ERR bad instruction")
                return
            parsed.append(('push', val))
        elif opcode in simple_ops:
            if len(operands) != 0:
                print("ERR bad instruction")
                return
            parsed.append((opcode, None))
        elif opcode in jump_ops:
            if len(operands) != 1:
                print("ERR bad instruction")
                return
            parsed.append((opcode, operands[0]))
        else:
            print("ERR bad instruction")
            return

    # Now check unknown labels
    for opcode, arg in parsed:
        if opcode in jump_ops:
            if arg not in labels:
                print("ERR unknown label")
                return

    # Execute
    stack = []
    call_stack = []
    pc = 0
    n = len(parsed)
    steps = 0

    # For jump targets, we need instruction index from label
    # labels map name -> instruction index

    out_lines = []

    def err(msg):
        # print output so far then error
        sys.stdout.write('\n'.join(out_lines))
        if out_lines:
            sys.stdout.write('\n')
        sys.stdout.write(msg + '\n')

    while True:
        if pc < 0 or pc >= n:
            # falls off end: stop normally
            break
        steps += 1
        if steps > 100000:
            err("ERR step limit")
            return
        opcode, arg = parsed[pc]

        if opcode == 'push':
            stack.append(arg)
            pc += 1
        elif opcode == 'add':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a + b)
            pc += 1
        elif opcode == 'sub':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a - b)
            pc += 1
        elif opcode == 'mul':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a * b)
            pc += 1
        elif opcode == 'div':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            if b == 0:
                err("ERR division by zero"); return
            # truncate toward zero
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q)
            pc += 1
        elif opcode == 'mod':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            if b == 0:
                err("ERR division by zero"); return
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            stack.append(r)
            pc += 1
        elif opcode == 'lt':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0)
            pc += 1
        elif opcode == 'eq':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0)
            pc += 1
        elif opcode == 'dup':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            stack.append(stack[-1])
            pc += 1
        elif opcode == 'swap':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            stack[-1], stack[-2] = stack[-2], stack[-1]
            pc += 1
        elif opcode == 'over':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            stack.append(stack[-2])
            pc += 1
        elif opcode == 'drop':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            stack.pop()
            pc += 1
        elif opcode == 'print':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            out_lines.append(str(stack.pop()))
            pc += 1
        elif opcode == 'jmp':
            pc = labels[arg]
        elif opcode == 'jz':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            v = stack.pop()
            if v == 0:
                pc = labels[arg]
            else:
                pc += 1
        elif opcode == 'call':
            if len(call_stack) >= 1000:
                err("ERR call depth"); return
            call_stack.append(pc + 1)
            pc = labels[arg]
        elif opcode == 'ret':
            if not call_stack:
                err("ERR return without call"); return
            pc = call_stack.pop()
        elif opcode == 'halt':
            break
        else:
            # Shouldn't happen
            err("ERR bad instruction"); return

    # Normal end: print output
    if out_lines:
        sys.stdout.write('\n'.join(out_lines))
        sys.stdout.write('\n')

main()
