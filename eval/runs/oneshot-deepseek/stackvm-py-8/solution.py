import sys

def main():
    data = sys.stdin.read().split('\n')
    
    # Lexing
    labels = {}
    instructions = []  # list of (opcode, operands, line_index)
    label_positions = {}  # name -> instruction index
    
    duplicate_label = False
    dup_name = None
    
    for raw in data:
        # strip comment
        idx = raw.find('#')
        if idx != -1:
            raw = raw[:idx]
        line = raw.strip()
        if not line:
            continue
        # check label definition: name: (name = letter or underscore, then letters/digits/underscores)
        if line.endswith(':'):
            name = line[:-1]
            if name and (name[0].isalpha() or name[0] == '_'):
                ok = True
                for c in name[1:]:
                    if not (c.isalnum() or c == '_'):
                        ok = False
                        break
                if ok:
                    if name in labels:
                        if not duplicate_label:
                            duplicate_label = True
                            dup_name = name
                    else:
                        labels[name] = len(instructions)
                    continue
        # instruction
        parts = line.split()
        instructions.append(parts)
    
    if duplicate_label:
        print("ERR duplicate label")
        return
    
    # Validate instructions
    valid_ops = {
        'push': 1, 'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0, 'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0
    }
    
    for parts in instructions:
        op = parts[0]
        if op not in valid_ops:
            print("ERR bad instruction")
            return
        if len(parts) - 1 != valid_ops[op]:
            print("ERR bad instruction")
            return
        if op == 'push':
            arg = parts[1]
            # validate integer: optional leading '-' then digits
            s = arg
            if s.startswith('-'):
                s = s[1:]
            if not s or not s.isdigit():
                print("ERR bad instruction")
                return
    
    # Check unknown labels
    for parts in instructions:
        op = parts[0]
        if op in ('jmp', 'jz', 'call'):
            if parts[1] not in labels:
                print("ERR unknown label")
                return
    
    # Execute
    output = []
    stack = []
    call_stack = []
    pc = 0
    steps = 0
    n = len(instructions)
    
    def err(msg):
        for line in output:
            print(line)
        print(msg)
    
    while True:
        if pc >= n:
            break
        steps += 1
        if steps > 100000:
            err("ERR step limit")
            return
        parts = instructions[pc]
        op = parts[0]
        
        if op == 'push':
            stack.append(int(parts[1]))
            pc += 1
        elif op == 'add':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a + b)
            pc += 1
        elif op == 'sub':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a - b)
            pc += 1
        elif op == 'mul':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(a * b)
            pc += 1
        elif op == 'div':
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
        elif op == 'mod':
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
        elif op == 'lt':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0)
            pc += 1
        elif op == 'eq':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0)
            pc += 1
        elif op == 'dup':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            stack.append(stack[-1])
            pc += 1
        elif op == 'swap':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            stack[-1], stack[-2] = stack[-2], stack[-1]
            pc += 1
        elif op == 'over':
            if len(stack) < 2:
                err("ERR stack underflow"); return
            stack.append(stack[-2])
            pc += 1
        elif op == 'drop':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            stack.pop()
            pc += 1
        elif op == 'print':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            output.append(str(stack.pop()))
            pc += 1
        elif op == 'jmp':
            pc = labels[parts[1]]
        elif op == 'jz':
            if len(stack) < 1:
                err("ERR stack underflow"); return
            v = stack.pop()
            if v == 0:
                pc = labels[parts[1]]
            else:
                pc += 1
        elif op == 'call':
            if len(call_stack) >= 1000:
                err("ERR call depth"); return
            call_stack.append(pc + 1)
            pc = labels[parts[1]]
        elif op == 'ret':
            if not call_stack:
                err("ERR return without call"); return
            pc = call_stack.pop()
        elif op == 'halt':
            break
    
    for line in output:
        print(line)

main()
