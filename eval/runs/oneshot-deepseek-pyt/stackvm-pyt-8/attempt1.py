import sys

def tokenize_line(line):
    # Remove comment
    idx = line.find('#')
    if idx != -1:
        line = line[:idx]
    line = line.strip()
    return line

def is_label(line):
    # name: (letter or underscore, then letters/digits/underscores)
    if not line.endswith(':'):
        return None
    name = line[:-1]
    if not name:
        return None
    if not (name[0].isalpha() or name[0] == '_'):
        return None
    for ch in name[1:]:
        if not (ch.isalnum() or ch == '_'):
            return None
    return name

def parse_program(text):
    lines = text.split('\n')
    instructions = []  # list of (opcode, operands, line_no)
    labels = {}  # name -> instruction index
    label_order = []
    for raw in lines:
        line = tokenize_line(raw)
        if not line:
            continue
        lbl = is_label(line)
        if lbl is not None:
            label_order.append((lbl, len(instructions)))
            continue
        parts = line.split()
        opcode = parts[0]
        operands = parts[1:]
        instructions.append((opcode, operands))
    return instructions, label_order

OPCODES = {
    'push': 1, 'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
    'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
    'print': 0, 'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0,
}

def parse_int(s):
    # decimal, optional leading '-'
    if not s:
        return None
    t = s
    neg = False
    if t[0] == '-':
        neg = True
        t = t[1:]
        if not t:
            return None
    if not t.isdigit():
        return None
    # ensure all chars are ascii digits (isdigit allows unicode digits)
    for ch in t:
        if ch < '0' or ch > '9':
            return None
    val = int(t)
    return -val if neg else val

def validate(instructions, label_order):
    # Check duplicate labels first
    seen = set()
    for name, _ in label_order:
        if name in seen:
            return 'ERR duplicate label'
        seen.add(name)
    label_map = {}
    for name, pos in label_order:
        label_map[name] = pos
    # Now scan instructions
    for opcode, operands in instructions:
        if opcode not in OPCODES:
            return 'ERR bad instruction'
        if len(operands) != OPCODES[opcode]:
            return 'ERR bad instruction'
        if opcode == 'push':
            if parse_int(operands[0]) is None:
                return 'ERR bad instruction'
        if opcode in ('jmp', 'jz', 'call'):
            if operands[0] not in label_map:
                return 'ERR unknown label'
    return None

def run(instructions, label_order, out):
    label_map = {}
    for name, pos in label_order:
        label_map[name] = pos

    stack = []
    call_stack = []
    pc = 0
    steps = 0
    n = len(instructions)

    def err(msg):
        out.append(msg)
        return True

    while pc < n:
        steps += 1
        if steps > 100000:
            out.append('ERR step limit')
            return
        opcode, operands = instructions[pc]
        next_pc = pc + 1
        if opcode == 'push':
            stack.append(parse_int(operands[0]))
        elif opcode == 'add':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(a + b)
        elif opcode == 'sub':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(a - b)
        elif opcode == 'mul':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(a * b)
        elif opcode == 'div':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            if b == 0:
                out.append('ERR division by zero'); return
            # truncated toward zero
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q)
        elif opcode == 'mod':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            if b == 0:
                out.append('ERR division by zero'); return
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            stack.append(r)
        elif opcode == 'lt':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0)
        elif opcode == 'eq':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0)
        elif opcode == 'dup':
            if len(stack) < 1:
                out.append('ERR stack underflow'); return
            stack.append(stack[-1])
        elif opcode == 'swap':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif opcode == 'over':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            stack.append(stack[-2])
        elif opcode == 'drop':
            if len(stack) < 1:
                out.append('ERR stack underflow'); return
            stack.pop()
        elif opcode == 'print':
            if len(stack) < 1:
                out.append('ERR stack underflow'); return
            out.append(str(stack.pop()))
        elif opcode == 'jmp':
            next_pc = label_map[operands[0]]
        elif opcode == 'jz':
            if len(stack) < 1:
                out.append('ERR stack underflow'); return
            v = stack.pop()
            if v == 0:
                next_pc = label_map[operands[0]]
        elif opcode == 'call':
            if len(call_stack) >= 1000:
                out.append('ERR call depth'); return
            call_stack.append(next_pc)
            next_pc = label_map[operands[0]]
        elif opcode == 'ret':
            if not call_stack:
                out.append('ERR return without call'); return
            next_pc = call_stack.pop()
        elif opcode == 'halt':
            return
        pc = next_pc

def main():
    text = sys.stdin.read()
    instructions, label_order = parse_program(text)
    err = validate(instructions, label_order)
    out = []
    if err:
        out.append(err)
    else:
        run(instructions, label_order, out)
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

def selftest():
    # Helper to run a program string and get output list
    def run_str(s):
        instr, lo = parse_program(s)
        e = validate(instr, lo)
        out = []
        if e:
            out.append(e)
        else:
            run(instr, lo, out)
        return out

    # Basic arithmetic
    assert run_str("push 2\npush 3\nadd\nprint\n") == ['5']
    assert run_str("push 5\npush 3\nsub\nprint\n") == ['2']
    assert run_str("push 5\npush 3\nmul\nprint\n") == ['15']
    assert run_str("push 7\npush 2\ndiv\nprint\n") == ['3']
    assert run_str("push -7\npush 2\ndiv\nprint\n") == ['-3']
    assert run_str("push 7\npush -2\ndiv\nprint\n") == ['-3']
    assert run_str("push -7\npush -2\ndiv\nprint\n") == ['3']
    assert run_str("push 7\npush 2\nmod\nprint\n") == ['1']
    assert run_str("push -7\npush 2\nmod\nprint\n") == ['-1']
    assert run_str("push 7\npush -2\nmod\nprint\n") == ['1']
    assert run_str("push -7\npush -2\nmod\nprint\n") == ['-1']
    # lt, eq
    assert run_str("push 1\npush 2\nlt\nprint\n") == ['1']
    assert run_str("push 2\npush 1\nlt\nprint\n") == ['0']
    assert run_str("push 2\npush 2\neq\nprint\n") == ['1']
    assert run_str("push 2\npush 3\neq\nprint\n") == ['0']
    # stack ops
    assert run_str("push 5\ndup\nadd\nprint\n") == ['10']
    assert run_str("push 1\npush 2\nswap\nprint\nprint\n") == ['1', '2']
    assert run_str("push 1\npush 2\nover\nprint\n") == ['1']
    assert run_str("push 1\npush 2\ndrop\nprint\n") == ['1']
    # jmp/jz/call/ret
    assert run_str("push 1\njz skip\npush 9\nprint\nskip:\npush 7\nprint\n") == ['9', '7']
    assert run_str("push 0\njz skip\npush 9\nprint\nskip:\npush 7\nprint\n") == ['7']
    assert run_str("call f\npush 3\nprint\nhalt\nf:\npush 4\nprint\nret\n") == ['4', '3']
    # halt
    assert run_str("push 1\nprint\nhalt\npush 2\nprint\n") == ['1']
    # fall off end
    assert run_str("push 1\nprint\n") == ['1']
    # comments and blank lines
    assert run_str("# comment\n\npush 1 # inline\nprint\n") == ['1']
    # duplicate label
    assert run_str("a:\na:\nhalt\n") == ['ERR duplicate label']
    # bad instruction
    assert run_str("foo\n") == ['ERR bad instruction']
    assert run_str("push\n") == ['ERR bad instruction']
    assert run_str("push 1 2\n") == ['ERR bad instruction']
    assert run_str("push x\n") == ['ERR bad instruction']
    assert run_str("push 1.5\n") == ['ERR bad instruction']
    assert run_str("add 1\n") == ['ERR bad instruction']
    # unknown label
    assert run_str("jmp nowhere\n") == ['ERR unknown label']
    assert run_str("jz nowhere\n") == ['ERR unknown label']
    assert run_str("call nowhere\n") == ['ERR unknown label']
    # runtime errors
    assert run_str("add\n") == ['ERR stack underflow']
    assert run_str("push 1\ndiv\n") == ['ERR stack underflow']
    assert run_str("push 1\npush 0\ndiv\n") == ['ERR division by zero']
    assert run_str("push 1\npush 0\nmod\n") == ['ERR division by zero']
    assert run_str("ret\n") == ['ERR return without call']
    # call depth
    prog = "call f\nhalt\nf:\ncall f\nret\n"
    assert run_str(prog) == ['ERR call depth']
    # step limit
    prog = "loop:\njmp loop\n"
    assert run_str(prog) == ['ERR step limit']
    # output before error
    out = run_str("push 1\nprint\nadd\n")
    assert out == ['1', 'ERR stack underflow']
    # Example from task
    example = """push 2
push 3
add
print
push 1
jz skip
push 9
print
skip:
push 7
push 0
div
"""
    assert run_str(example) == ['5', '9', 'ERR division by zero']
    # label validation order: duplicate first even if bad instruction exists
    assert run_str("a:\na:\nbadop\n") == ['ERR duplicate label']
    # bad instruction before unknown label
    assert run_str("badop\njmp nowhere\n") == ['ERR bad instruction']
    # labels point to next instruction
    assert run_str("push 1\njmp end\npush 2\nprint\nend:\nprint\n") == ['1']
    # over/dup underflow
    assert run_str("dup\n") == ['ERR stack underflow']
    assert run_str("over\n") == ['ERR stack underflow']
    assert run_str("swap\n") == ['ERR stack underflow']
    assert run_str("drop\n") == ['ERR stack underflow']
    assert run_str("print\n") == ['ERR stack underflow']
    assert run_str("jz x\nx:\nhalt\n") == ['ERR stack underflow']
    # negative push
    assert run_str("push -5\nprint\n") == ['-5']
    # large ints
    assert run_str("push 100000000000000000000\npush 2\nmul\nprint\n") == ['200000000000000000000']
    # underscore label
    assert run_str("_x:\npush 1\nprint\n") == ['1']
    # label with digits
    assert run_str("a1:\npush 1\nprint\n") == ['1']

if __name__ == "__main__":
    selftest()
    main()
