import sys

def main():
    data = sys.stdin.read()
    lines = data.split('\n')

    # Parse lines: strip comments, whitespace, skip empty
    parsed = []  # list of ('label', name) or ('instr', tokens)
    for raw in lines:
        # strip comment
        idx = raw.find('#')
        if idx != -1:
            raw = raw[:idx]
        s = raw.strip()
        if not s:
            continue
        # label?
        if s.endswith(':'):
            name = s[:-1].strip()
            # must be valid label name
            if name and (name[0].isalpha() or name[0] == '_') and all(c.isalnum() or c == '_' for c in name):
                parsed.append(('label', name))
                continue
            else:
                # treat as instruction (will be bad instruction later)
                parsed.append(('instr', s.split()))
        else:
            parsed.append(('instr', s.split()))

    # First pass: collect labels, detect duplicates
    labels = {}
    duplicate = False
    for kind, val in parsed:
        if kind == 'label':
            if val in labels:
                duplicate = True
            else:
                labels[val] = 0  # placeholder index
    if duplicate:
        print("ERR duplicate label")
        return

    # Build instruction list with label indices
    instrs = []  # list of (op, args) or ('label', name) marker? Better: map label->instr index
    label_pos = {}
    for kind, val in parsed:
        if kind == 'label':
            label_pos[val] = len(instrs)
        else:
            instrs.append(val)

    # Validate instructions
    valid_ops = {
        'push': 1, 'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0, 'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0
    }
    jump_ops = {'jmp', 'jz', 'call'}

    for tokens in instrs:
        op = tokens[0]
        if op not in valid_ops:
            print("ERR bad instruction")
            return
        expected = valid_ops[op]
        if len(tokens) - 1 != expected:
            print("ERR bad instruction")
            return
        if op == 'push':
            arg = tokens[1]
            # integer check
            try:
                # must be decimal, optional leading '-'
                ok = False
                if arg:
                    if arg[0] == '-':
                        body = arg[1:]
                    else:
                        body = arg
                    if body and body.isdigit():
                        ok = True
                if not ok:
                    print("ERR bad instruction")
                    return
            except Exception:
                print("ERR bad instruction")
                return

    # Check unknown labels
    for tokens in instrs:
        op = tokens[0]
        if op in jump_ops:
            target = tokens[1]
            if target not in label_pos:
                print("ERR unknown label")
                return

    # Execution
    out = []
    stack = []
    call_stack = []
    pc = 0
    steps = 0
    n = len(instrs)

    def err(msg):
        sys.stdout.write('\n'.join(out))
        if out:
            sys.stdout.write('\n')
        sys.stdout.write(msg + '\n')
        sys.exit(0)

    while pc < n:
        steps += 1
        if steps > 100000:
            err("ERR step limit")
        tokens = instrs[pc]
        op = tokens[0]

        if op == 'push':
            stack.append(int(tokens[1]))
            pc += 1
        elif op == 'add':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            stack.append(a + b)
            pc += 1
        elif op == 'sub':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            stack.append(a - b)
            pc += 1
        elif op == 'mul':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            stack.append(a * b)
            pc += 1
        elif op == 'div':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            if b == 0: err("ERR division by zero")
            # truncated toward zero
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q)
            pc += 1
        elif op == 'mod':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            if b == 0: err("ERR division by zero")
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            stack.append(r)
            pc += 1
        elif op == 'lt':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0)
            pc += 1
        elif op == 'eq':
            if len(stack) < 2: err("ERR stack underflow")
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0)
            pc += 1
        elif op == 'dup':
            if len(stack) < 1: err("ERR stack underflow")
            stack.append(stack[-1])
            pc += 1
        elif op == 'swap':
            if len(stack) < 2: err("ERR stack underflow")
            stack[-1], stack[-2] = stack[-2], stack[-1]
            pc += 1
        elif op == 'over':
            if len(stack) < 2: err("ERR stack underflow")
            stack.append(stack[-2])
            pc += 1
        elif op == 'drop':
            if len(stack) < 1: err("ERR stack underflow")
            stack.pop()
            pc += 1
        elif op == 'print':
            if len(stack) < 1: err("ERR stack underflow")
            out.append(str(stack.pop()))
            pc += 1
        elif op == 'jmp':
            pc = label_pos[tokens[1]]
        elif op == 'jz':
            if len(stack) < 1: err("ERR stack underflow")
            v = stack.pop()
            if v == 0:
                pc = label_pos[tokens[1]]
            else:
                pc += 1
        elif op == 'call':
            if len(call_stack) >= 1000:
                err("ERR call depth")
            call_stack.append(pc + 1)
            pc = label_pos[tokens[1]]
        elif op == 'ret':
            if not call_stack:
                err("ERR return without call")
            pc = call_stack.pop()
        elif op == 'halt':
            break
        else:
            # shouldn't happen after validation
            err("ERR bad instruction")

    # normal end
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
