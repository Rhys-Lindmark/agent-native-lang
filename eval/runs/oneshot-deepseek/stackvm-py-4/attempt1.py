import sys

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    
    # Parse lines
    instructions = []  # list of (opcode, operands)
    labels = {}  # name -> instruction index
    label_order = []  # names in order of definition
    label_duplicate = False
    
    for raw in lines:
        # strip comment
        idx = raw.find('#')
        if idx != -1:
            raw = raw[:idx]
        line = raw.strip()
        if not line:
            continue
        # Check if label definition: name:
        if line.endswith(':'):
            name = line[:-1]
            # validate name: letter or underscore, then letters/digits/underscores
            if name and (name[0].isalpha() or name[0] == '_'):
                valid = all(c.isalnum() or c == '_' for c in name)
                if valid:
                    if name in labels:
                        label_duplicate = True
                    else:
                        labels[name] = len(instructions)
                    continue
            # not a valid label -> treat as instruction? Actually line ending with ':' but invalid name
            # The task says a line `name:` defines a label. If not valid name, it's an instruction line.
            # We fall through to instruction parsing.
        
        # instruction
        parts = line.split()
        opcode = parts[0]
        operands = parts[1:]
        instructions.append((opcode, operands))
    
    # Validation order: duplicate label first
    if label_duplicate:
        print("ERR duplicate label")
        return
    
    # Validate instructions in order
    valid_ops = {
        'push': 1, 'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0, 'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0
    }
    
    for opcode, operands in instructions:
        if opcode not in valid_ops:
            print("ERR bad instruction")
            return
        expected = valid_ops[opcode]
        if len(operands) != expected:
            print("ERR bad instruction")
            return
        if opcode == 'push':
            try:
                int(operands[0])
            except ValueError:
                print("ERR bad instruction")
                return
    
    # Check unknown labels
    for opcode, operands in instructions:
        if opcode in ('jmp', 'jz', 'call'):
            if operands[0] not in labels:
                print("ERR unknown label")
                return
    
    # Execution
    stack = []
    call_stack = []
    output = []
    pc = 0
    steps = 0
    n = len(instructions)
    
    def error(msg):
        for o in output:
            print(o)
        print(msg)
    
    while pc < n:
        steps += 1
        if steps > 100000:
            error("ERR step limit")
            return
        opcode, operands = instructions[pc]
        
        if opcode == 'push':
            stack.append(int(operands[0]))
            pc += 1
        elif opcode == 'add':
            if len(stack) < 2:
                error("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a + b)
            pc += 1
        elif opcode == 'sub':
            if len(stack) < 2:
                error("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a - b)
            pc += 1
        elif opcode == 'mul':
            if len(stack) < 2:
                error("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a * b)
            pc += 1
        elif opcode == 'div':
            if len(stack) < 2:
                error("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            if b == 0:
                error("ERR division by zero"); return
            # truncated toward zero
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q)
            pc += 1
        elif opcode == 'mod':
            if len(stack) < 2:
                error("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            if b == 0:
                error("ERR division by zero"); return
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            stack.append(r)
            pc += 1
        elif opcode == 'lt':
            if len(stack) < 2:
                error("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0)
            pc += 1
        elif opcode == 'eq':
            if len(stack) < 2:
                error("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0)
            pc += 1
        elif opcode == 'dup':
            if len(stack) < 1:
                error("ERR stack underflow"); return
            stack.append(stack[-1])
            pc += 1
        elif opcode == 'swap':
            if len(stack) < 2:
                error("ERR stack underflow"); return
            stack[-1], stack[-2] = stack[-2], stack[-1]
            pc += 1
        elif opcode == 'over':
            if len(stack) < 2:
                error("ERR stack underflow"); return
            stack.append(stack[-2])
            pc += 1
        elif opcode == 'drop':
            if len(stack) < 1:
                error("ERR stack underflow"); return
            stack.pop()
            pc += 1
        elif opcode == 'print':
            if len(stack) < 1:
                error("ERR stack underflow"); return
            output.append(str(stack.pop()))
            pc += 1
        elif opcode == 'jmp':
            pc = labels[operands[0]]
        elif opcode == 'jz':
            if len(stack) < 1:
                error("ERR stack underflow"); return
            v = stack.pop()
            if v == 0:
                pc = labels[operands[0]]
            else:
                pc += 1
        elif opcode == 'call':
            if len(call_stack) >= 1000:
                error("ERR call depth"); return
            call_stack.append(pc + 1)
            pc = labels[operands[0]]
        elif opcode == 'ret':
            if not call_stack:
                error("ERR return without call"); return
            pc = call_stack.pop()
        elif opcode == 'halt':
            break
        else:
            # shouldn't happen
            error("ERR bad instruction"); return
    
    for o in output:
        print(o)

if __name__ == '__main__':
    main()
