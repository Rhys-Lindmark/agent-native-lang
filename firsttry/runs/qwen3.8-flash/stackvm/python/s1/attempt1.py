import sys

def main():
    input_data = sys.stdin.read()
    lines = input_data.split('\n')
    
    # Lexing and parsing phase
    instructions = []  # List of (opcode, operands) tuples
    labels = {}        # label_name -> instruction_index
    
    for line in lines:
        # Strip comment
        if '#' in line:
            line = line[:line.index('#')]
        
        # Strip whitespace
        line = line.strip()
        
        # Skip empty lines
        if not line:
            continue
        
        # Check if it's a label definition
        if line.endswith(':'):
            name = line[:-1].strip()
            # Validate label name: letter or underscore, then letters, digits, underscores
            if not is_valid_label(name):
                # This shouldn't happen per spec, but treat as bad instruction? 
                # Actually, the spec says "A line `name:` ... defines a label". 
                # If it ends with colon but isn't valid, it might be an error.
                # But let's assume valid labels only. If invalid, we might need to handle.
                # For now, store it. Validation later.
                pass
            
            if name in labels:
                print("ERR duplicate label")
                return
            
            labels[name] = len(instructions)
            continue
        
        # It's an instruction
        parts = line.split()
        if not parts:
            continue
        
        opcode = parts[0]
        operands = parts[1:]
        
        instructions.append((opcode, operands))
    
    def is_valid_label(name):
        if not name:
            return False
        if not (name[0].isalpha() or name[0] == '_'):
            return False
        for c in name[1:]:
            if not (c.isalnum() or c == '_'):
                return False
        return True
    
    # Validation phase
    known_opcodes = {
        'push': 1,
        'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
        'lt': 0, 'eq': 0,
        'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
        'print': 0,
        'jmp': 1, 'jz': 1,
        'call': 1, 'ret': 0,
        'halt': 0
    }
    
    for idx, (opcode, operands) in enumerate(instructions):
        if opcode not in known_opcodes:
            print("ERR bad instruction")
            return
        
        expected_count = known_opcodes[opcode]
        if len(operands) != expected_count:
            print("ERR bad instruction")
            return
        
        if opcode == 'push':
            try:
                int(operands[0])
            except ValueError:
                print("ERR bad instruction")
                return
        
        if opcode in ('jmp', 'jz', 'call'):
            label = operands[0]
            if label not in labels:
                print("ERR unknown label")
                return
    
    # Execution phase
    stack = []
    call_stack = []
    pc = 0
    step_count = 0
    max_steps = 100000
    output_lines = []
    
    while True:
        # Step limit check
        if step_count >= max_steps:
            # About to execute the 100001st instruction
            for line in output_lines:
                print(line)
            print("ERR step limit")
            return
        
        if pc < 0 or pc >= len(instructions):
            # Reached end of program without halt - stop normally
            break
        
        step_count += 1
        opcode, operands = instructions[pc]
        pc += 1
        
        if opcode == 'push':
            val = int(operands[0])
            stack.append(val)
        
        elif opcode == 'add':
            if len(stack) < 2:
                for line in output_lines:
                    print(line)
                print("ERR stack underflow")
                return
            b = stack.pop()
            a = stack.pop()
            stack.append(a + b)
        
        elif opcode == 'sub':
            if len(stack) < 2:
                for line in output_lines:
                    print(line)
                print("ERR stack underflow")
                return
            b = stack.pop()
            a = stack.pop()
            stack.append(a - b)
        
        elif opcode == 'mul':
            if len(stack) < 2:
                for line in output_lines:
                    print(line)
                print("ERR stack underflow")
                return
            b = stack.pop()
            a = stack.pop()
            stack.append(a * b)
        
        elif opcode == 'div':
            if len(stack) < 2:
                for line in output_lines:
                    print(line)
                print("ERR stack underflow")
                return
            b = stack.pop()
            a = stack.pop()
            if b == 0:
                for line in output_lines:
                    print(line)
                print("ERR division by zero")
                return
            # Truncate toward zero
            result = int(a / b) if (a > 0) != (b > 0) else abs(a) // abs(b) * (1 if (a > 0) == (b > 0) else -1)
            # Simpler: Python's // truncates toward negative infinity. We want toward zero.
            q = abs(a) // abs(b)
            if (a < 0) ^ (b < 0):
                q = -q
            stack.append(q)
        
        elif opcode == 'mod':
            if len(stack) < 2:
                for line in output_lines:
                    print(line)
                print("ERR stack underflow")
                return
            b = stack.pop()
            a = stack.pop()
            if b == 0:
                for line in output_lines:
                    print(line)
                print("ERR division by zero")
                return
            # Remainder with sign of a, such that (a div b)*b + (a mod b) = a
            q = abs(a) // abs(b)
            if (a < 0) ^ (b < 0):
                q = -q
            r = a - q * b
            stack.append(r)
        
        elif opcode == 'lt':
            if len(stack) < 2:
                for line in output_lines:
                    print(line)
                print("ERR stack underflow")
                return
            b = stack.pop()
            a = stack.pop()
            stack.append(1 if a < b else 0)
        
        elif opcode == 'eq':
            if len(stack) < 2:
                for line in output_lines:
                    print(line)
                print("ERR stack underflow")
                return
            b = stack.pop()
            a = stack.pop()
            stack.append(1 if a == b else 0)
        
        elif opcode == 'dup':
            if len(stack) < 1:
                for line in output_lines:
                    print(line)
                print("ERR stack underflow")
                return
            stack.append(stack[-1])
        
        elif opcode == 'swap':
            if len(stack) < 2:
                for line in output_lines:
                    print(line)
                print("ERR stack underflow")
                return
            stack[-1], stack[-2] = stack[-2], stack[-1]
        
        elif opcode == 'over':
            if len(stack) < 2:
                for line in output_lines:
                    print(line)
                print("ERR stack underflow")
                return
            stack.append(stack[-2])
        
        elif opcode == 'drop':
            if len(stack) < 1:
                for line in output_lines:
                    print(line)
                print("ERR stack underflow")
                return
            stack.pop()
        
        elif opcode == 'print':
            if len(stack) < 1:
                for line in output_lines:
                    print(line)
                print("ERR stack underflow")
                return
            val = stack.pop()
            output_lines.append(str(val))
        
        elif opcode == 'jmp':
            label = operands[0]
            pc = labels[label]
        
        elif opcode == 'jz':
            if len(stack) < 1:
                for line in output_lines:
                    print(line)
                print("ERR stack underflow")
                return
            val = stack.pop()
            if val == 0:
                label = operands[0]
                pc = labels[label]
        
        elif opcode == 'call':
            if len(call_stack) >= 1000:
                for line in output_lines:
                    print(line)
                print("ERR call depth")
                return
            call_stack.append(pc)
            label = operands[0]
            pc = labels[label]
        
        elif opcode == 'ret':
            if not call_stack:
                for line in output_lines:
                    print(line)
                print("ERR return without call")
                return
            pc = call_stack.pop()
        
        elif opcode == 'halt':
            break
    
    # Print all accumulated output
    for line in output_lines:
        print(line)

if __name__ == '__main__':
    main()
