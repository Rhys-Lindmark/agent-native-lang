import sys

def solve():
    lines = sys.stdin.readlines()
    
    program_raw = []
    labels = {}
    label_count = 0
    
    # Lexing and Label collection
    for line in lines:
        line = line.split('#')[0].strip()
        if not line:
            continue
        if line.endswith(':'):
            label_name = line[:-1]
            if label_name in labels:
                print("ERR duplicate label")
                return
            labels[label_name] = label_count
            # We don't increment label_count here because labels aren't instructions
        else:
            program_raw.append(line.split())
            label_count += 1

    # Re-calculate label positions based on instruction indices
    # The original logic was: "a label pointing at the next instruction"
    # We need to map label names to the index in the program_raw list.
    actual_labels = {}
    instr_idx = 0
    # We need to re-process the input to correctly map labels to instruction indices
    # because labels don't occupy a slot in the instruction array.
    
    # Resetting and doing a proper two-pass parse
    final_instructions = []
    label_map = {}
    current_instr_idx = 0
    
    # We need to iterate through the original lines again to handle labels correctly
    for line in lines:
        line = line.split('#')[0].strip()
        if not line: continue
        if line.endswith(':'):
            name = line[:-1]
            if name in label_map:
                print("ERR duplicate label")
                return
            label_map[name] = current_instr_idx
        else:
            final_instructions.append(line.split())
            current_instr_idx += 1

    # Validate instructions and labels
    for i, instr in enumerate(final_instructions):
        op = instr[0]
        args = instr[1:]
        
        if op == 'push':
            if len(args) != 1:
                print("ERR bad instruction")
                return
            try:
                int(args[0])
            except ValueError:
                print("ERR bad instruction")
                return
        elif op in ('add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq', 'dup', 'swap', 'over', 'drop', 'print', 'ret', 'halt'):
            if len(args) != 0:
                print("ERR bad instruction")
                return
        elif op in ('jmp', 'jz', 'call'):
            if len(args) != 1:
                print("ERR bad instruction")
                return
        else:
            print("ERR bad instruction")
            return

    # Validate labels exist
    for instr in final_instructions:
        op = instr[0]
        if op in ('jmp', 'jz', 'call'):
            target = instr[1]
            if target not in label_map:
                print("ERR unknown label")
                return

    # Execution
    stack = []
    call_stack = []
    pc = 0
    steps = 0
    
    while pc < len(final_instructions):
        if steps >= 100000:
            print("ERR step limit")
            return
        steps += 1
        
        instr = final_instructions[pc]
        op = instr[0]
        
        if op == 'push':
            stack.append(int(instr[1]))
            pc += 1
        elif op == 'add':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            stack.append(a + b)
            pc += 1
        elif op == 'sub':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            stack.append(a - b)
            pc += 1
        elif op == 'mul':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            stack.append(a * b)
            pc += 1
        elif op == 'div':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            if b == 0: print("ERR division by zero"); return
            # Python // is floor, we need truncate toward zero
            stack.append(int(a / b))
            pc += 1
        elif op == 'mod':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            if b == 0: print("ERR division by zero"); return
            # Remainder with sign of a: a = (a // b)*b + (a % b)
            # In Python, a % b has sign of b. We need sign of a.
            res = a % b
            if (res > 0 and a < 0) or (res < 0 and a > 0):
                # This case happens if signs differ and res is non-zero
                # Because a = q*b + r, if r is not 0, r must have sign of a
                # Python's % returns sign of b.
                # Correct logic for "remainder with sign of a":
                # q = int(a/b), r = a - q*b
                pass
            q = int(a / b)
            stack.append(a - q * b)
            pc += 1
        elif op == 'lt':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            stack.append(1 if a < b else 0)
            pc += 1
        elif op == 'eq':
            if len(stack) < 2: print("ERR stack underflow"); return
            b, a = stack.pop(), stack.pop()
            stack.append(1 if a == b else 0)
            pc += 1
        elif op == 'dup':
            if len(stack) < 1: print("ERR stack underflow"); return
            stack.append(stack[-1])
            pc += 1
        elif op == 'swap':
            if len(stack) < 2: print("ERR stack underflow"); return
            stack[-1], stack[-2] = stack[-2], stack[-1]
            pc += 1
        elif op == 'over':
            if len(stack) < 2: print("ERR stack underflow"); return
            stack.append(stack[-2])
            pc += 1
        elif op == 'drop':
            if len(stack) < 1: print("ERR stack underflow"); return
            stack.pop()
            pc += 1
        elif op == 'print':
            if len(stack) < 1: print("ERR stack underflow"); return
            print(stack.pop())
            pc += 1
        elif op == 'jmp':
            pc = label_map[instr[1]]
        elif op == 'jz':
            if len(stack) < 1: print("ERR stack underflow"); return
            val = stack.pop()
            if val == 0:
                pc = label_map[instr[1]]
            else:
                pc += 1
        elif op == 'call':
            if len(call_stack) >= 1000:
                print("ERR call depth")
                return
            call_stack.append(pc + 1)
            pc = label_map[instr[1]]
        elif op == 'ret':
            if not call_stack:
                print("ERR return without call")
                return
            pc = call_stack.pop()
        elif op == 'halt':
            return
        else:
            # Should not happen due to validation
            pc += 1

if __name__ == "__main__":
    solve()
