import sys

def solve():
    lines = sys.stdin.readlines()
    
    # Lexing and Parsing
    program_raw = []
    labels = {}
    
    for line in lines:
        # Strip comments and whitespace
        content = line.split('#')[0].strip()
        if not content:
            continue
            
        if content.endswith(':'):
            label_name = content[:-1]
            # Validation: label name = letter or underscore, then letters, digits, underscores
            if label_name and (label_name[0].isalpha() or label_name[0] == '_') and \
               all(c.isalnum() or c == '_' for c in label_name):
                if label_name in labels:
                    print("ERR duplicate label")
                    return
                labels[label_name] = len(program_raw)
            else:
                # The task says "name: defines a label". If it doesn't match the regex, 
                # it's technically not a label definition. But usually, we treat it as such.
                # Based on the spec, let's assume label names provided follow the rules.
                pass
        else:
            program_raw.append(content.split())

    # Validate instructions and labels
    # Labels are mapped to the index of the instruction immediately following them.
    # Since labels don't count as instructions, we need to re-map labels to instruction indices.
    
    # Correcting label mapping: labels point to the next instruction.
    # Let's re-process to get exact instruction indices.
    instr_list = []
    label_map = {}
    
    # Resetting labels for accurate indexing
    labels_found = {}
    current_instr_idx = 0
    
    # Re-read lines to strictly separate labels from instructions
    for line in lines:
        content = line.split('#')[0].strip()
        if not content: continue
        if content.endswith(':'):
            name = content[:-1]
            if name in labels_found:
                print("ERR duplicate label")
                return
            labels_found[name] = current_instr_idx
        else:
            instr_list.append(content.split())
            current_instr_idx += 1

    # Validate Opcodes and Operands
    valid_ops = {
        'push': 1, 'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0, 'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0
    }
    
    for i, parts in enumerate(instr_list):
        op = parts[0]
        if op not in valid_ops or len(parts) != 1 + valid_ops[op]:
            print("ERR bad instruction")
            return
        if op == 'push':
            try:
                int(parts[1])
            except ValueError:
                print("ERR bad instruction")
                return

    # Validate labels used in instructions
    for parts in instr_list:
        op = parts[0]
        if op in ('jmp', 'jz', 'call'):
            target = parts[1]
            if target not in labels_found:
                print("ERR unknown label")
                return

    # Execution
    stack = []
    call_stack = []
    pc = 0
    steps = 0
    
    while pc < len(instr_list):
        if steps >= 100000:
            print("ERR step limit")
            return
        
        steps += 1
        parts = instr_list[pc]
        op = parts[0]
        
        if op == 'push':
            stack.append(int(parts[1]))
        elif op == 'add':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            stack.append(a + b)
        elif op == 'sub':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            stack.append(a - b)
        elif op == 'mul':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            stack.append(a * b)
        elif op == 'div':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            if b == 0: print("ERR division by zero"); return
            stack.append(int(a / b)) # Truncate toward zero
        elif op == 'mod':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            if b == 0: print("ERR division by zero"); return
            # Remainder with sign of a: a = q*b + r
            q = int(a / b)
            stack.append(a - q * b)
        elif op == 'lt':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            stack.append(1 if a < b else 0)
        elif op == 'eq':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            stack.append(1 if a == b else 0)
        elif op == 'dup':
            if len(stack) < 1: print("ERR stack underflow"); return
            stack.append(stack[-1])
        elif op == 'swap':
            if len(stack) < 2: print("ERR stack underflow"); return
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif op == 'over':
            if len(stack) < 2: print("ERR stack underflow"); return
            stack.append(stack[-2])
        elif op == 'drop':
            if len(stack) < 1: print("ERR stack underflow"); return
            stack.pop()
        elif op == 'print':
            if len(stack) < 1: print("ERR stack underflow"); return
            print(stack.pop())
        elif op == 'jmp':
            pc = labels_found[parts[1]]
            continue
        elif op == 'jz':
            if len(stack) < 1: print("ERR stack underflow"); return
            val = stack.pop()
            if val == 0:
                pc = labels_found[parts[1]]
                continue
        elif op == 'call':
            if len(call_stack) >= 1000:
                print("ERR call depth")
                return
            call_stack.append(pc + 1)
            pc = labels_found[parts[1]]
            continue
        elif op == 'ret':
            if not call_stack:
                print("ERR return without call")
                return
            pc = call_stack.pop()
            continue
        elif op == 'halt':
            return
        
        pc += 1

if __name__ == "__main__":
    solve()
