import sys

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    
    # Parse into instructions and labels
    instructions = []  # list of (opcode, operands)
    labels = {}  # name -> instruction index
    label_order = []  # for duplicate detection in order
    
    for raw in lines:
        # strip comment
        idx = raw.find('#')
        if idx >= 0:
            raw = raw[:idx]
        line = raw.strip()
        if not line:
            continue
        # check label definition: name: (possibly with nothing after)
        if line.endswith(':'):
            name = line[:-1].strip()
            # validate label name
            if name and (name[0].isalpha() or name[0] == '_') and all(c.isalnum() or c == '_' for c in name):
                if name in labels:
                    print("ERR duplicate label")
                    return
                labels[name] = len(instructions)
                continue
            else:
                # not a valid label definition -> treat as instruction -> bad instruction
                # but per spec, "name:" defines label; if invalid name, it's a bad instruction
                instructions.append(('__bad__', []))
                continue
        parts = line.split()
        opcode = parts[0]
        operands = parts[1:]
        instructions.append((opcode, operands))
    
    # Validate instructions
    valid_ops = {
        'push': 1, 'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0, 'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0
    }
    
    for opcode, operands in instructions:
        if opcode == '__bad__':
            print("ERR bad instruction")
            return
        if opcode not in valid_ops:
            print("ERR bad instruction")
            return
        if len(operands) != valid_ops[opcode]:
            print("ERR bad instruction")
            return
        if opcode == 'push':
            try:
                int(operands[0])
            except ValueError:
                print("ERR bad instruction")
                return
    
    # Check labels referenced
    for opcode, operands in instructions:
        if opcode in ('jmp', 'jz', 'call'):
            if operands[0] not in labels:
                print("ERR unknown label")
                return
    
    # Execute
    stack = []
    call_stack = []
    pc = 0
    output = []
    steps = 0
    n = len(instructions)
    
    def err(msg):
        for o in output:
            print(o)
        print(msg)
        return
    
    while pc < n:
        if steps >= 100000:
            err("ERR step limit")
            return
        steps += 1
        opcode, operands = instructions[pc]
        
        if opcode == 'push':
            stack.append(int(operands[0]))
            pc += 1
        elif opcode == 'add':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a + b); pc += 1
        elif opcode == 'sub':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a - b); pc += 1
        elif opcode == 'mul':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a * b); pc += 1
        elif opcode == 'div':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            if b == 0:
                err("ERR division by zero"); return
            # truncated toward zero
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q); pc += 1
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
            stack.append(r); pc += 1
        elif opcode == 'lt':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0); pc += 1
        elif opcode == 'eq':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0); pc += 1
        elif opcode == 'dup':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            stack.append(stack[-1]); pc += 1
        elif opcode == 'swap':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            stack[-1], stack[-2] = stack[-2], stack[-1]; pc += 1
        elif opcode == 'over':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            stack.append(stack[-2]); pc += 1
        elif opcode == 'drop':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            stack.pop(); pc += 1
        elif opcode == 'print':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            output.append(str(stack.pop())); pc += 1
        elif opcode == 'jmp':
            pc = labels[operands[0]]
        elif opcode == 'jz':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            v = stack.pop()
            if v == 0:
                pc = labels[operands[0]]
            else:
                pc += 1
        elif opcode == 'call':
            if len(call_stack) >= 1000:
                err("ERR call depth"); return
            call_stack.append(pc + 1)
            pc = labels[operands[0]]
        elif opcode == 'ret':
            if not call_stack:
                err("ERR return without call"); return
            pc = call_stack.pop()
        elif opcode == 'halt':
            break
    
    for o in output:
        print(o)

main()
