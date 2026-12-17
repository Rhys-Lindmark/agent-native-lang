import sys


def parse_program(lines):
    """Parse lines into labels and instructions. Returns (labels, instructions) or raises error."""
    # First pass: collect labels and instructions with line indices
    labels = {}  # label -> instruction index
    instructions = []  # list of (opcode, operands, original_line_index)
    
    for line in lines:
        # Strip comments
        if '#' in line:
            line = line[:line.index('#')]
        line = line.strip()
        
        if not line:
            continue
        
        # Check if it's a label definition
        # A label is "name:" where name matches [a-zA-Z_][a-zA-Z0-9_]*
        if line.endswith(':'):
            name = line[:-1].strip()
            # Validate label name
            if not name:
                # Empty label name - treat as bad instruction? But spec says label: format
                # Let's consider this an invalid line, but the spec doesn't explicitly say.
                # We'll treat it as a bad instruction since it's not a valid label def per grammar.
                # Actually, let's be careful: the spec says "A line `name:` ... defines a label".
                # If name is empty, it might not match the pattern. Let's check the pattern.
                pass
            
            # Check if name matches letter/underscore followed by letters/digits/underscores
            valid_name = True
            if not name:
                valid_name = False
            elif not (name[0].isalpha() or name[0] == '_'):
                valid_name = False
            else:
                for c in name[1:]:
                    if not (c.isalnum() or c == '_'):
                        valid_name = False
                        break
            
            if valid_name:
                if name in labels:
                    return None, None, 'duplicate_label', name
                labels[name] = len(instructions)  # points to next instruction
                continue
            else:
                # Not a valid label definition, treat as instruction line
                pass
        
        # It's an instruction line
        parts = line.split()
        if not parts:
            continue
        
        opcode = parts[0]
        operands = parts[1:]
        instructions.append((opcode, operands))
    
    return labels, instructions, None, None


def validate_program(labels, instructions):
    """Validate all instructions. Return error string or None."""
    valid_opcodes_with_operand_counts = {
        'push': lambda ops: len(ops) == 1 and is_valid_int(ops[0]),
        'add': lambda ops: len(ops) == 0,
        'sub': lambda ops: len(ops) == 0,
        'mul': lambda ops: len(ops) == 0,
        'div': lambda ops: len(ops) == 0,
        'mod': lambda ops: len(ops) == 0,
        'lt': lambda ops: len(ops) == 0,
        'eq': lambda ops: len(ops) == 0,
        'dup': lambda ops: len(ops) == 0,
        'swap': lambda ops: len(ops) == 0,
        'over': lambda ops: len(ops) == 0,
        'drop': lambda ops: len(ops) == 0,
        'print': lambda ops: len(ops) == 0,
        'jmp': lambda ops: len(ops) == 1 and ops[0] in labels,
        'jz': lambda ops: len(ops) == 1 and ops[0] in labels,
        'call': lambda ops: len(ops) == 1 and ops[0] in labels,
        'ret': lambda ops: len(ops) == 0,
        'halt': lambda ops: len(ops) == 0,
    }
    
    for i, (opcode, operands) in enumerate(instructions):
        if opcode not in valid_opcodes_with_operand_counts:
            return 'ERR bad instruction'
        
        checker = valid_opcodes_with_operand_counts[opcode]
        result = checker(operands)
        
        if result is False:
            # Need to distinguish between bad instruction and unknown label
            if opcode in ('jmp', 'jz', 'call'):
                if len(operands) != 1:
                    return 'ERR bad instruction'
                if operands[0] not in labels:
                    return 'ERR unknown label'
                # If both conditions fail, we already checked len first in some cases
                # Let's redo more carefully
            else:
                return 'ERR bad instruction'
    
    # Second pass more carefully to get the right error order
    for i, (opcode, operands) in enumerate(instructions):
        if opcode not in valid_opcodes_with_operand_counts:
            return 'ERR bad instruction'
        
        if opcode == 'push':
            if len(operands) != 1:
                return 'ERR bad instruction'
            if not is_valid_int(operands[0]):
                return 'ERR bad instruction'
        elif opcode in ('jmp', 'jz', 'call'):
            if len(operands) != 1:
                return 'ERR bad instruction'
            if operands[0] not in labels:
                return 'ERR unknown label'
        elif opcode in ('add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq', 'dup', 'swap', 'over', 'drop', 'print', 'ret', 'halt'):
            if len(operands) != 0:
                return 'ERR bad instruction'
    
    return None


def is_valid_int(s):
    """Check if s is a valid integer literal (decimal, optional leading minus)."""
    if not s:
        return False
    start = 0
    if s[0] == '-':
        start = 1
        if len(s) == 1:
            return False
    for c in s[start:]:
        if not c.isdigit():
            return False
    return True


def run_program(labels, instructions):
    """Execute the program. Print output and errors as specified."""
    stack = []
    call_stack = []
    pc = 0
    step_count = 0
    
    while True:
        # Check step limit before executing
        step_count += 1
        if step_count > 100000:
            print('ERR step limit')
            return
        
        if pc >= len(instructions):
            # Execution stops after last instruction
            return
        
        opcode, operands = instructions[pc]
        
        try:
            if opcode == 'push':
                val = int(operands[0])
                stack.append(val)
                pc += 1
                
            elif opcode == 'add':
                if len(stack) < 2:
                    raise StackUnderflowError()
                b = stack.pop()
                a = stack.pop()
                stack.append(a + b)
                pc += 1
                
            elif opcode == 'sub':
                if len(stack) < 2:
                    raise StackUnderflowError()
                b = stack.pop()
                a = stack.pop()
                stack.append(a - b)
                pc += 1
                
            elif opcode == 'mul':
                if len(stack) < 2:
                    raise StackUnderflowError()
                b = stack.pop()
                a = stack.pop()
                stack.append(a * b)
                pc += 1
                
            elif opcode == 'div':
                if len(stack) < 2:
                    raise StackUnderflowError()
                b = stack.pop()
                a = stack.pop()
                if b == 0:
                    raise DivisionByZeroError()
                # Truncated toward zero
                q = int(a / b)
                stack.append(q)
                pc += 1
                
            elif opcode == 'mod':
                if len(stack) < 2:
                    raise StackUnderflowError()
                b = stack.pop()
                a = stack.pop()
                if b == 0:
                    raise DivisionByZeroError()
                # Remainder with sign of a
                # Python's % has sign of divisor, so we need to adjust
                r = a % b
                if r != 0 and (r < 0) != (a < 0):
                    r -= b
                stack.append(r)
                pc += 1
                
            elif opcode == 'lt':
                if len(stack) < 2:
                    raise StackUnderflowError()
                b = stack.pop()
                a = stack.pop()
                stack.append(1 if a < b else 0)
                pc += 1
                
            elif opcode == 'eq':
                if len(stack) < 2:
                    raise StackUnderflowError()
                b = stack.pop()
                a = stack.pop()
                stack.append(1 if a == b else 0)
                pc += 1
                
            elif opcode == 'dup':
                if len(stack) < 1:
                    raise StackUnderflowError()
                stack.append(stack[-1])
                pc += 1
                
            elif opcode == 'swap':
                if len(stack) < 2:
                    raise StackUnderflowError()
                stack[-1], stack[-2] = stack[-2], stack[-1]
                pc += 1
                
            elif opcode == 'over':
                if len(stack) < 2:
                    raise StackUnderflowError()
                stack.append(stack[-2])
                pc += 1
                
            elif opcode == 'drop':
                if len(stack) < 1:
                    raise StackUnderflowError()
                stack.pop()
                pc += 1
                
            elif opcode == 'print':
                if len(stack) < 1:
                    raise StackUnderflowError()
                val = stack.pop()
                print(val)
                pc += 1
                
            elif opcode == 'jmp':
                label = operands[0]
                pc = labels[label]
                
            elif opcode == 'jz':
                if len(stack) < 1:
                    raise StackUnderflowError()
                val = stack.pop()
                if val == 0:
                    label = operands[0]
                    pc = labels[label]
                else:
                    pc += 1
                    
            elif opcode == 'call':
                if len(call_stack) >= 1000:
                    raise CallDepthError()
                label = operands[0]
                call_stack.append(pc + 1)  # return position is next instruction
                pc = labels[label]
                
            elif opcode == 'ret':
                if len(call_stack) == 0:
                    raise ReturnWithoutCallError()
                pc = call_stack.pop()
                
            elif opcode == 'halt':
                return
                
            else:
                # Should not reach here due to validation
                return
                
        except StackUnderflowError:
            print('ERR stack underflow')
            return
        except DivisionByZeroError:
            print('ERR division by zero')
            return
        except ReturnWithoutCallError:
            print('ERR return without call')
            return
        except CallDepthError:
            print('ERR call depth')
            return


class StackUnderflowError(Exception):
    pass

class DivisionByZeroError(Exception):
    pass

class ReturnWithoutCallError(Exception):
    pass

class CallDepthError(Exception):
    pass


def main():
    data = sys.stdin.read()
    lines = data.splitlines()
    
    labels, instructions, err_type, err_data = parse_program(lines)
    
    if err_type == 'duplicate_label':
        print('ERR duplicate label')
        return
    
    if labels is None or instructions is None:
        # Parsing failed in a way that should have been caught; fallback
        print('ERR bad instruction')
        return
    
    # Validate instructions
    error = validate_program(labels, instructions)
    if error:
        print(error)
        return
    
    # Run the program
    run_program(labels, instructions)


if __name__ == '__main__':
    main()
