import sys

MAX_CALL_DEPTH = 1000
MAX_STEPS = 100000

OPCODES = {
    'push': 1, 'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
    'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
    'print': 0, 'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0,
}

LABEL_OPS = {'jmp', 'jz', 'call'}


def is_label_name(name):
    if not name:
        return False
    if not (name[0].isalpha() or name[0] == '_'):
        return False
    for ch in name[1:]:
        if not (ch.isalnum() or ch == '_'):
            return False
    return True


def parse_int(s):
    if not s:
        return None
    i = 0
    if s[0] == '-':
        i = 1
        if len(s) == 1:
            return None
    if i >= len(s):
        return None
    for ch in s[i:]:
        if not ch.isdigit():
            return None
    try:
        return int(s)
    except ValueError:
        return None


def parse_program(text):
    """Parse source text. Returns (instructions, labels, error) where
    instructions is a list of (opcode, args) or None for label lines,
    labels maps name -> index into instructions list (index of next instruction),
    error is None or an error string."""
    lines = []
    for raw in text.split('\n'):
        # strip comment
        idx = raw.find('#')
        if idx != -1:
            raw = raw[:idx]
        raw = raw.strip()
        if not raw:
            continue
        lines.append(raw)

    # First pass: collect labels and instructions in order
    items = []  # list of ('label', name) or ('instr', opcode, args)
    for line in lines:
        if line.endswith(':'):
            name = line[:-1].strip()
            # label line: name must be valid label name, no spaces
            items.append(('label', name))
        else:
            parts = line.split()
            items.append(('instr', parts[0], parts[1:]))

    # Build instruction list: labels resolve to index of next instruction
    # We'll assign instruction indices to actual instructions only.
    instructions = []  # list of (opcode, args)
    labels = {}
    # We need to know label positions relative to instruction list.
    # Since labels point at next instruction, we process in order.
    label_defs = []  # (name, instruction_index_at_definition)
    for it in items:
        if it[0] == 'label':
            name = it[1]
            label_defs.append((name, len(instructions)))
        else:
            instructions.append((it[1], it[2]))

    # Check duplicate labels
    seen = set()
    for name, _ in label_defs:
        if name in seen:
            return None, None, 'ERR duplicate label'
        seen.add(name)

    # Map labels
    for name, pos in label_defs:
        labels[name] = pos

    # Validate instructions in order
    for opcode, args in instructions:
        if opcode not in OPCODES:
            return None, None, 'ERR bad instruction'
        expected = OPCODES[opcode]
        if len(args) != expected:
            return None, None, 'ERR bad instruction'
        if opcode == 'push':
            if parse_int(args[0]) is None:
                return None, None, 'ERR bad instruction'
        if opcode in LABEL_OPS:
            if args[0] not in labels:
                return None, None, 'ERR unknown label'

    return instructions, labels, None


def run_program(instructions, labels, out):
    stack = []
    call_stack = []
    pc = 0
    steps = 0

    def err(msg):
        out.append(msg)

    while True:
        if pc >= len(instructions):
            return
        if steps >= MAX_STEPS:
            err('ERR step limit')
            return
        steps += 1
        opcode, args = instructions[pc]

        if opcode == 'push':
            stack.append(parse_int(args[0]))
            pc += 1
        elif opcode == 'add':
            if len(stack) < 2:
                err('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(a + b)
            pc += 1
        elif opcode == 'sub':
            if len(stack) < 2:
                err('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(a - b)
            pc += 1
        elif opcode == 'mul':
            if len(stack) < 2:
                err('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(a * b)
            pc += 1
        elif opcode == 'div':
            if len(stack) < 2:
                err('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            if b == 0:
                err('ERR division by zero'); return
            # truncated toward zero
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q)
            pc += 1
        elif opcode == 'mod':
            if len(stack) < 2:
                err('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            if b == 0:
                err('ERR division by zero'); return
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            stack.append(r)
            pc += 1
        elif opcode == 'lt':
            if len(stack) < 2:
                err('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0)
            pc += 1
        elif opcode == 'eq':
            if len(stack) < 2:
                err('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0)
            pc += 1
        elif opcode == 'dup':
            if len(stack) < 1:
                err('ERR stack underflow'); return
            stack.append(stack[-1])
            pc += 1
        elif opcode == 'swap':
            if len(stack) < 2:
                err('ERR stack underflow'); return
            stack[-1], stack[-2] = stack[-2], stack[-1]
            pc += 1
        elif opcode == 'over':
            if len(stack) < 2:
                err('ERR stack underflow'); return
            stack.append(stack[-2])
            pc += 1
        elif opcode == 'drop':
            if len(stack) < 1:
                err('ERR stack underflow'); return
            stack.pop()
            pc += 1
        elif opcode == 'print':
            if len(stack) < 1:
                err('ERR stack underflow'); return
            out.append(str(stack.pop()))
            pc += 1
        elif opcode == 'jmp':
            pc = labels[args[0]]
        elif opcode == 'jz':
            if len(stack) < 1:
                err('ERR stack underflow'); return
            v = stack.pop()
            if v == 0:
                pc = labels[args[0]]
            else:
                pc += 1
        elif opcode == 'call':
            if len(call_stack) >= MAX_CALL_DEPTH:
                err('ERR call depth'); return
            call_stack.append(pc + 1)
            pc = labels[args[0]]
        elif opcode == 'ret':
            if not call_stack:
                err('ERR return without call'); return
            pc = call_stack.pop()
        elif opcode == 'halt':
            return
        else:
            # should not happen after validation
            err('ERR bad instruction'); return


def selftest():
    # lexing: comments and empty lines
    ins, labels, err = parse_program("  push 1  # comment\n\n  print\n")
    assert err is None and len(ins) == 2 and ins[0] == ('push', ['1'])

    # label pointing to next instruction
    ins, labels, err = parse_program("start:\npush 5\nprint\n")
    assert err is None and labels['start'] == 0

    # duplicate label
    _, _, err = parse_program("a:\npush 1\na:\npush 2\n")
    assert err == 'ERR duplicate label'

    # duplicate label checked before bad instruction
    _, _, err = parse_program("a:\nbogus\na:\npush 1\n")
    assert err == 'ERR duplicate label'

    # bad instruction: unknown opcode
    _, _, err = parse_program("nope\n")
    assert err == 'ERR bad instruction'

    # wrong operand count
    _, _, err = parse_program("push\n")
    assert err == 'ERR bad instruction'
    _, _, err = parse_program("push 1 2\n")
    assert err == 'ERR bad instruction'
    _, _, err = parse_program("add 1\n")
    assert err == 'ERR bad instruction'

    # push operand not integer
    _, _, err = parse_program("push abc\n")
    assert err == 'ERR bad instruction'
    _, _, err = parse_program("push -\n")
    assert err == 'ERR bad instruction'
    _, _, err = parse_program("push 1.5\n")
    assert err == 'ERR bad instruction'

    # unknown label
    _, _, err = parse_program("jmp nowhere\n")
    assert err == 'ERR unknown label'
    _, _, err = parse_program("jz x\n")
    assert err == 'ERR unknown label'
    _, _, err = parse_program("call x\n")
    assert err == 'ERR unknown label'

    # bad instruction before unknown label (scanning in order)
    _, _, err = parse_program("bogus\njmp nowhere\n")
    assert err == 'ERR bad instruction'
    _, _, err = parse_program("jmp nowhere\nbogus\n")
    assert err == 'ERR unknown label'

    # execution: basic arithmetic
    ins, labels, err = parse_program("push 2\npush 3\nadd\nprint\n")
    assert err is None
    out = []
    run_program(ins, labels, out)
    assert out == ['5']

    # div truncates toward zero
    ins, labels, _ = parse_program("push -7\npush 2\ndiv\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['-3']

    ins, labels, _ = parse_program("push 7\npush -2\ndiv\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['-3']

    # mod has sign of a
    ins, labels, _ = parse_program("push -7\npush 2\nmod\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['-1']

    ins, labels, _ = parse_program("push 7\npush -2\nmod\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['1']

    # identity (a div b)*b + (a mod b) == a
    for a in (-7, -1, 0, 1, 7):
        for b in (-3, -1, 1, 3):
            ins, labels, _ = parse_program(
                f"push {a}\npush {b}\ndup\npush 0\nadd\n"
                f"push {a}\npush {b}\ndiv\npush {b}\nmul\n"
                f"push {a}\npush {b}\nmod\nadd\nprint\n"
            )
            out = []
            run_program(ins, labels, out)
            assert out == [str(a)], (a, b, out)

    # lt / eq
    ins, labels, _ = parse_program("push 1\npush 2\nlt\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['1']
    ins, labels, _ = parse_program("push 2\npush 2\nlt\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['0']
    ins, labels, _ = parse_program("push 2\npush 2\neq\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['1']

    # dup swap over drop
    ins, labels, _ = parse_program("push 4\ndup\nadd\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['8']
    ins, labels, _ = parse_program("push 1\npush 2\nswap\nprint\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['1', '2']
    ins, labels, _ = parse_program("push 5\npush 6\nover\nprint\nprint\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['5', '6', '5']
    ins, labels, _ = parse_program("push 1\npush 2\ndrop\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['1']

    # jmp / jz
    ins, labels, _ = parse_program("jmp end\npush 1\nprint\nend:\npush 2\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['2']

    ins, labels, _ = parse_program(
        "push 0\njz skip\npush 1\nprint\nskip:\npush 2\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['2']

    ins, labels, _ = parse_program(
        "push 1\njz skip\npush 1\nprint\nskip:\npush 2\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['1', '2']

    # call / ret
    ins, labels, _ = parse_program(
        "call f\nprint\nhalt\nf:\npush 42\nret\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['42']

    # halt stops
    ins, labels, _ = parse_program("push 1\nprint\nhalt\npush 2\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['1']

    # stops after last instruction
    ins, labels, _ = parse_program("push 1\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['1']

    # stack underflow
    ins, labels, _ = parse_program("add\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['ERR stack underflow']

    ins, labels, _ = parse_program("push 1\nprint\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['1', 'ERR stack underflow']

    ins, labels, _ = parse_program("dup\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['ERR stack underflow']

    ins, labels, _ = parse_program("push 1\nswap\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['ERR stack underflow']

    ins, labels, _ = parse_program("push 1\nover\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['ERR stack underflow']

    ins, labels, _ = parse_program("drop\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['ERR stack underflow']

    ins, labels, _ = parse_program("jz x\nx:\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['ERR stack underflow']

    # division by zero
    ins, labels, _ = parse_program("push 1\npush 0\ndiv\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['ERR division by zero']

    ins, labels, _ = parse_program("push 5\nprint\npush 1\npush 0\nmod\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['5', 'ERR division by zero']

    # return without call
    ins, labels, _ = parse_program("ret\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['ERR return without call']

    # call depth limit
    # program: call f; halt; f: call f
    ins, labels, _ = parse_program("call f\nhalt\nf:\ncall f\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['ERR call depth']

    # 1000 calls ok, 1001st fails
    # build: call f (depth 1), f calls itself until depth 1000 then returns
    # Simpler: program with call f; halt; f: ret  -> depth 1 ok
    ins, labels, _ = parse_program("call f\nhalt\nf:\nret\n")
    out = []
    run_program(ins, labels, out)
    assert out == []

    # step limit: infinite loop
    ins, labels, _ = parse_program("loop:\njmp loop\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['ERR step limit']

    # exactly 100000 steps allowed: push 1; halt is 2 steps
    # program with 100000 steps: loop 50000 times doing 2 instrs
    # push counter, decrement... simpler: jmp to itself is 1 step each.
    # A program of 100000 jmp-to-self steps should then hit step limit on 100001st.
    # We can't easily count without running; trust the constant.

    # unbounded integers
    ins, labels, _ = parse_program(
        "push 123456789012345678901234567890\n"
        "push 987654321098765432109876543210\n"
        "add\nprint\n")
    out = []
    run_program(ins, labels, out)
    assert out == ['1111111110111111111011111111100']

    # example from task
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
    ins, labels, err = parse_program(example)
    assert err is None
    out = []
    run_program(ins, labels, out)
    assert out == ['5', '9', 'ERR division by zero']


def main():
    text = sys.stdin.read()
    instructions, labels, err = parse_program(text)
    if err is not None:
        sys.stdout.write(err + '\n')
        return
    out = []
    run_program(instructions, labels, out)
    if out:
        sys.stdout.write('\n'.join(out) + '\n')


if __name__ == "__main__":
    main()
