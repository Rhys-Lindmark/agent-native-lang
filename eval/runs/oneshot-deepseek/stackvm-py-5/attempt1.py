import sys

def main():
    data = sys.stdin.read()
    lines = data.split("\n")
    
    # Lexing
    items = []  # list of (kind, ...) where kind is 'label' or 'instr'
    for line in lines:
        # strip comment
        idx = line.find('#')
        if idx != -1:
            line = line[:idx]
        line = line.strip()
        if not line:
            continue
        # check label
        if line.endswith(':'):
            name = line[:-1].strip()
            # validate name: letter or underscore, then letters, digits, underscores
            if name and (name[0].isalpha() or name[0] == '_'):
                ok = True
                for ch in name[1:]:
                    if not (ch.isalnum() or ch == '_'):
                        ok = False
                        break
                if ok:
                    items.append(('label', name))
                    continue
            # if invalid label name, treat as instruction? Task says "A line `name:` ... defines a label"
            # Invalid label name -> probably bad instruction. We'll treat as instruction.
            items.append(('instr', line))
        else:
            items.append(('instr', line))
    
    # Build program: instructions list, labels dict
    # First pass: labels
    labels = {}
    duplicate = False
    instrs = []  # list of (opcode, operands)
    for kind, val in items:
        if kind == 'label':
            if val in labels:
                duplicate = True
            else:
                labels[val] = len(instrs)  # points to next instruction index
        else:
            parts = val.split()
            instrs.append(parts)
    
    if duplicate:
        print("ERR duplicate label")
        return
    
    # Validate instructions
    valid_ops = {
        'push': 1, 'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0, 'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0
    }
    
    for parts in instrs:
        if not parts:
            print("ERR bad instruction")
            return
        op = parts[0]
        if op not in valid_ops:
            print("ERR bad instruction")
            return
        expected = valid_ops[op]
        if len(parts) - 1 != expected:
            print("ERR bad instruction")
            return
        if op == 'push':
            try:
                int(parts[1])
            except ValueError:
                print("ERR bad instruction")
                return
    
    # Validate labels
    for parts in instrs:
        op = parts[0]
        if op in ('jmp', 'jz', 'call'):
            if parts[1] not in labels:
                print("ERR unknown label")
                return
    
    # Execution
    stack = []
    call_stack = []
    pc = 0
    steps = 0
    output = []
    
    def err(msg):
        for o in output:
            print(o)
        print(msg)
    
    while pc < len(instrs):
        steps += 1
        if steps > 100000:
            err("ERR step limit")
            return
        parts = instrs[pc]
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
            # truncated toward zero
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
    
    for o in output:
        print(o)

if __name__ == "__main__":
    main()
