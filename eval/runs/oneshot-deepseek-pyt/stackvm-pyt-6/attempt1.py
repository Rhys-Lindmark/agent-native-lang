import sys

MAX_CALL_DEPTH = 1000
STEP_LIMIT = 100000

def tokenize(line):
    # strip comment
    idx = line.find('#')
    if idx != -1:
        line = line[:idx]
    return line.strip()

def is_label_line(line):
    if not line.endswith(':'):
        return False
    name = line[:-1]
    if not name:
        return False
    if not (name[0].isalpha() or name[0] == '_'):
        return False
    for c in name[1:]:
        if not (c.isalnum() or c == '_'):
            return False
    return True

def parse_int(s):
    if not s:
        return None
    i = 0
    if s[0] == '-':
        i = 1
        if i >= len(s):
            return None
    if i >= len(s):
        return None
    for c in s[i:]:
        if not c.isdigit():
            return None
    try:
        return int(s)
    except ValueError:
        return None

OPCODES = {
    'push': 1, 'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
    'lt': 0, 'eq': 0, 'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
    'print': 0, 'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0,
}

def parse_program(text):
    """Returns (instructions, labels, error). instructions is list of (op, args).
    labels maps name -> instruction index."""
    instructions = []
    labels = {}
    duplicate = False
    for raw in text.splitlines():
        line = tokenize(raw)
        if not line:
            continue
        if is_label_line(line):
            name = line[:-1]
            if name in labels:
                duplicate = True
            else:
                labels[name] = len(instructions)
            continue
        parts = line.split()
        op = parts[0]
        args = parts[1:]
        instructions.append((op, args))
    if duplicate:
        return None, None, 'ERR duplicate label'
    # validate instructions
    for op, args in instructions:
        if op not in OPCODES:
            return None, None, 'ERR bad instruction'
        if len(args) != OPCODES[op]:
            return None, None, 'ERR bad instruction'
        if op == 'push':
            if parse_int(args[0]) is None:
                return None, None, 'ERR bad instruction'
    for op, args in instructions:
        if op in ('jmp', 'jz', 'call'):
            if args[0] not in labels:
                return None, None, 'ERR unknown label'
    return instructions, labels, None

def run(instructions, labels, out):
    stack = []
    call_stack = []
    pc = 0
    steps = 0
    n = len(instructions)
    while pc < n:
        if steps >= STEP_LIMIT:
            out.append('ERR step limit')
            return
        steps += 1
        op, args = instructions[pc]
        next_pc = pc + 1
        if op == 'push':
            stack.append(parse_int(args[0]))
        elif op == 'add':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(a + b)
        elif op == 'sub':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(a - b)
        elif op == 'mul':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(a * b)
        elif op == 'div':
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
        elif op == 'mod':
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
        elif op == 'lt':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0)
        elif op == 'eq':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0)
        elif op == 'dup':
            if len(stack) < 1:
                out.append('ERR stack underflow'); return
            stack.append(stack[-1])
        elif op == 'swap':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif op == 'over':
            if len(stack) < 2:
                out.append('ERR stack underflow'); return
            stack.append(stack[-2])
        elif op == 'drop':
            if len(stack) < 1:
                out.append('ERR stack underflow'); return
            stack.pop()
        elif op == 'print':
            if len(stack) < 1:
                out.append('ERR stack underflow'); return
            out.append(str(stack.pop()))
        elif op == 'jmp':
            next_pc = labels[args[0]]
        elif op == 'jz':
            if len(stack) < 1:
                out.append('ERR stack underflow'); return
            v = stack.pop()
            if v == 0:
                next_pc = labels[args[0]]
        elif op == 'call':
            if len(call_stack) >= MAX_CALL_DEPTH:
                out.append('ERR call depth'); return
            call_stack.append(pc + 1)
            next_pc = labels[args[0]]
        elif op == 'ret':
            if not call_stack:
                out.append('ERR return without call'); return
            next_pc = call_stack.pop()
        elif op == 'halt':
            return
        pc = next_pc

def selftest():
    # lexing: comment stripping, empty lines, labels
    ins, labs, err = parse_program("push 1 # comment\n\nfoo:\nprint\n")
    assert err is None
    assert labs == {'foo': 1}
    assert ins == [('push', ['1']), ('print', [])]

    # duplicate label
    _, _, err = parse_program("a:\na:\nhalt\n")
    assert err == 'ERR duplicate label'

    # bad instruction: unknown opcode
    _, _, err = parse_program("nope\n")
    assert err == 'ERR bad instruction'

    # bad instruction: wrong operand count
    _, _, err = parse_program("add 1\n")
    assert err == 'ERR bad instruction'

    # bad instruction: push not integer
    _, _, err = parse_program("push x\n")
    assert err == 'ERR bad instruction'

    # unknown label
    _, _, err = parse_program("jmp missing\n")
    assert err == 'ERR unknown label'

    # ordering: duplicate label checked before bad instruction
    _, _, err = parse_program("a:\na:\nnope\n")
    assert err == 'ERR duplicate label'

    # ordering: bad instruction checked before unknown label
    _, _, err = parse_program("nope\njmp missing\n")
    assert err == 'ERR bad instruction'

    def run_text(t):
        ins, labs, err = parse_program(t)
        if err:
            return [err]
        out = []
        run(ins, labs, out)
        return out

    # basic arithmetic and print
    assert run_text("push 2\npush 3\nadd\nprint\n") == ['5']
    assert run_text("push 5\npush 3\nsub\nprint\n") == ['2']
    assert run_text("push 5\npush 3\nmul\nprint\n") == ['15']

    # division truncation toward zero
    assert run_text("push -7\npush 2\ndiv\nprint\n") == ['-3']
    assert run_text("push 7\npush -2\ndiv\nprint\n") == ['-3']
    assert run_text("push -7\npush -2\ndiv\nprint\n") == ['3']

    # mod sign of a
    assert run_text("push -7\npush 2\nmod\nprint\n") == ['-1']
    assert run_text("push 7\npush -2\nmod\nprint\n") == ['1']
    assert run_text("push -7\npush -2\nmod\nprint\n") == ['-1']

    # lt, eq
    assert run_text("push 1\npush 2\nlt\nprint\n") == ['1']
    assert run_text("push 2\npush 2\neq\nprint\n") == ['1']
    assert run_text("push 3\npush 2\nlt\nprint\n") == ['0']

    # dup, swap, over, drop
    assert run_text("push 1\ndup\nadd\nprint\n") == ['2']
    assert run_text("push 1\npush 2\nswap\nsub\nprint\n") == ['1']
    assert run_text("push 1\npush 2\nover\nprint\n") == ['1']
    assert run_text("push 1\npush 2\ndrop\nprint\n") == ['1']

    # jmp, jz, label positioning
    assert run_text("jmp end\npush 9\nprint\nend:\npush 1\nprint\n") == ['1']
    assert run_text("push 0\njz skip\npush 9\nprint\nskip:\npush 1\nprint\n") == ['1']
    assert run_text("push 1\njz skip\npush 9\nprint\nskip:\npush 1\nprint\n") == ['9', '1']

    # call/ret
    assert run_text("call f\npush 2\nprint\nhalt\nf:\npush 1\nprint\nret\n") == ['1', '2']

    # halt stops
    assert run_text("push 1\nprint\nhalt\npush 2\nprint\n") == ['1']

    # stops after last instruction
    assert run_text("push 1\nprint\n") == ['1']

    # runtime errors
    assert run_text("add\n") == ['ERR stack underflow']
    assert run_text("push 1\nadd\n") == ['ERR stack underflow']
    assert run_text("push 1\npush 0\ndiv\n") == ['ERR division by zero']
    assert run_text("push 1\npush 0\nmod\n") == ['ERR division by zero']
    assert run_text("ret\n") == ['ERR return without call']
    assert run_text("push 1\nprint\npush 1\npush 0\ndiv\n") == ['1', 'ERR division by zero']

    # output so far before underflow
    assert run_text("push 1\nprint\nadd\n") == ['1', 'ERR stack underflow']

    # call depth: 1000 allowed, 1001st fails
    prog = "call f\nhalt\nf:\n"
    # recursive call: f calls itself; after 1000 entries, next call fails
    prog = "call f\nhalt\nf:\ncall f\nret\n"
    out = run_text(prog)
    assert out == ['ERR call depth']

    # exactly 1000 nested calls should succeed (ret chain)
    lines = ["call f0", "halt"]
    for i in range(1000):
        lines.append("f%d:" % i)
        if i < 999:
            lines.append("call f%d" % (i + 1))
        lines.append("ret")
    out = run_text("\n".join(lines) + "\n")
    assert out == [], out

    # step limit: about to execute 100001st instruction
    # 100000 instructions allowed; use jmp loop to exceed
    out = run_text("loop:\njmp loop\n")
    assert out == ['ERR step limit']

    # exactly 100000 steps should be okay if program ends; construct with halt at step 100000
    # A program with N instructions executed and then ends.
    # Use: push 0 repeated? Simpler: a jmp loop that halts via counter is complex.
    # Test that 100000 instructions execute: use 100000 'push 0' then halt? That's 100001 instrs.
    # Instead: 99999 pushes then halt = 100000 instructions.
    lines = ["push 0"] * 99999 + ["halt"]
    out = run_text("\n".join(lines) + "\n")
    assert out == [], out

    # 100000 pushes then halt = 100001 instructions -> step limit
    lines = ["push 0"] * 100000 + ["halt"]
    out = run_text("\n".join(lines) + "\n")
    assert out == ['ERR step limit']

    # unbounded integers
    assert run_text("push 999999999999999999999999999999\npush 1\nadd\nprint\n") == ['1000000000000000000000000000000']

    # push with optional leading minus
    assert run_text("push -5\nprint\n") == ['-5']

    # label name rules: underscore and digits after first char
    assert run_text("_a1:\npush 1\nprint\n") == ['1']

    # '#' comment inside line
    assert run_text("push 1 # hi\nprint\n") == ['1']

    # label pointing at next instruction (end)
    assert run_text("push 1\nprint\nend:\n") == ['1']

    # jz jumps only when zero
    assert run_text("push 0\njz a\npush 1\nprint\na:\npush 2\nprint\n") == ['2']

    # over with only one value -> underflow
    assert run_text("push 1\nover\n") == ['ERR stack underflow']

    # swap underflow
    assert run_text("push 1\nswap\n") == ['ERR stack underflow']

    # dup underflow
    assert run_text("dup\n") == ['ERR stack underflow']

    # drop underflow
    assert run_text("drop\n") == ['ERR stack underflow']

    # print underflow
    assert run_text("print\n") == ['ERR stack underflow']

    # jz underflow
    assert run_text("jz a\na:\nhalt\n") == ['ERR stack underflow']

def main():
    data = sys.stdin.read()
    instructions, labels, err = parse_program(data)
    out = []
    if err:
        out.append(err)
    else:
        run(instructions, labels, out)
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
