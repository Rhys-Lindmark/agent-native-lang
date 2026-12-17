import sys

def main():
    instructions = []
    labels = {}
    line_no = 0
    for raw_line in sys.stdin:
        line_no += 1
        line = raw_line.strip()
        if not line or line.startswith('#'):
            continue
        # Check for label
        if line.endswith(':'):
            label = line[:-1].strip()
            if not label:
                print("ERR bad instruction", file=sys.stderr)
                sys.exit(0)
            if not (label[0].isalpha() or label[0] == '_'):
                print("ERR bad instruction", file=sys.stderr)
                sys.exit(0)
            if not all(c.isalnum() or c == '_' for c in label):
                print("ERR bad instruction", file=sys.stderr)
                sys.exit(0)
            if label in labels:
                print("ERR duplicate label", file=sys.stderr)
                sys.exit(0)
            labels[label] = len(instructions)
            continue
        # Parse instruction
        parts = line.split()
        op = parts[0]
        if op not in ['push', 'add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq',
                      'dup', 'swap', 'over', 'drop', 'print', 'jmp', 'jz', 'call', 'ret', 'halt']:
            print("ERR bad instruction", file=sys.stderr)
            sys.exit(0)
        if op in ['add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq', 'swap', 'over', 'drop']:
            if len(parts) != 1:
                print("ERR bad instruction", file=sys.stderr)
                sys.exit(0)
        elif op == 'push':
            if len(parts) != 2:
                print("ERR bad instruction", file=sys.stderr)
                sys.exit(0)
            try:
                int(parts[1])
            except ValueError:
                print("ERR bad instruction", file=sys.stderr)
                sys.exit(0)
        elif op in ['jmp', 'jz', 'call']:
            if len(parts) != 2:
                print("ERR bad instruction", file=sys.stderr)
                sys.exit(0)
            if parts[1] not in labels:
                print("ERR unknown label", file=sys.stderr)
                sys.exit(0)
        elif op == 'halt':
            if len(parts) != 1:
                print("ERR bad instruction", file=sys.stderr)
                sys.exit(0)
        instructions.append((op, parts[1:] if len(parts) > 1 else None))
    # Validate no unknown labels (already done during parsing)

    # Execution
    stack = []
    call_stack = []
    pc = 0
    step_count = 0
    output_lines = []

    while pc < len(instructions):
        step_count += 1
        if step_count > 100000:
            output_lines = [line.rstrip('\n') for line in output_lines if line]
            print('\n'.join(output_lines))
            print("ERR step limit", file=sys.stderr)
            sys.exit(0)
        op, arg = instructions[pc]
        try:
            if op == 'push':
                stack.append(int(arg[0]))
                pc += 1
            elif op == 'add':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                stack.append(a + b)
                pc += 1
            elif op == 'sub':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                stack.append(a - b)
                pc += 1
            elif op == 'mul':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                stack.append(a * b)
                pc += 1
            elif op == 'div':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                if b == 0:
                    output_lines = [line.rstrip('\n') for line in output_lines if line]
                    print('\n'.join(output_lines))
                    print("ERR division by zero", file=sys.stderr)
                    sys.exit(0)
                stack.append(int(a / b))
                pc += 1
            elif op == 'mod':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                if b == 0:
                    output_lines = [line.rstrip('\n') for line in output_lines if line]
                    print('\n'.join(output_lines))
                    print("ERR division by zero", file=sys.stderr)
                    sys.exit(0)
                stack.append(a % b)
                pc += 1
            elif op == 'lt':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                stack.append(1 if a < b else 0)
                pc += 1
            elif op == 'eq':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                b = stack.pop()
                a = stack.pop()
                stack.append(1 if a == b else 0)
                pc += 1
            elif op == 'dup':
                if len(stack) < 1:
                    raise RuntimeError("stack underflow")
                stack.append(stack[-1])
                pc += 1
            elif op == 'swap':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                stack[-1], stack[-2] = stack[-2], stack[-1]
                pc += 1
            elif op == 'over':
                if len(stack) < 2:
                    raise RuntimeError("stack underflow")
                stack.append(stack[-2])
                pc += 1
            elif op == 'drop':
                if len(stack) < 1:
                    raise RuntimeError("stack underflow")
                stack.pop()
                pc += 1
            elif op == 'print':
                if len(stack) < 1:
                    raise RuntimeError("stack underflow")
                output_lines.append(str(stack.pop()))
                pc += 1
            elif op == 'jmp':
                target = labels[arg[0]]
                pc = target
            elif op == 'jz':
                if len(stack) < 1:
                    raise RuntimeError("stack underflow")
                val = stack.pop()
                target = labels[arg[0]]
                if val == 0:
                    pc = target
                else:
                    pc += 1
            elif op == 'call':
                if len(call_stack) >= 1000:
                    output_lines = [line.rstrip('\n') for line in output_lines if line]
                    print('\n'.join(output_lines))
                    print("ERR call depth", file=sys.stderr)
                    sys.exit(0)
                call_stack.append(pc + 1)
                target = labels[arg[0]]
                pc = target
            elif op == 'ret':
                if not call_stack:
                    output_lines = [line.rstrip('\n') for line in output_lines if line]
                    print('\n'.join(output_lines))
                    print("ERR return without call", file=sys.stderr)
                    sys.exit(0)
                pc = call_stack.pop()
            elif op == 'halt':
                break
        except RuntimeError as e:
            output_lines = [line.rstrip('\n') for line in output_lines if line]
            print('\n'.join(output_lines))
            print(f"ERR {e}", file=sys.stderr)
            sys.exit(0)
    output_lines = [line.rstrip('\n') for line in output_lines if line]
    print('\n'.join(output_lines))

if __name__ == "__main__":
    main()
