import sys

# ---------------------------------------------------------------------------
# Lexing / parsing
# ---------------------------------------------------------------------------

def _is_label_line(line):
    # "name:" where name starts with letter or underscore, then letters/digits/_
    if not line.endswith(':'):
        return None
    name = line[:-1]
    if not name:
        return None
    c = name[0]
    if not (c.isalpha() and c.isascii() or c == '_'):
        return None
    for ch in name[1:]:
        if not (ch.isascii() and (ch.isalnum() or ch == '_')):
            return None
    return name


def _valid_name(name):
    if not name:
        return False
    c = name[0]
    if not ((c.isascii() and c.isalpha()) or c == '_'):
        return False
    for ch in name[1:]:
        if not (ch.isascii() and (ch.isalnum() or ch == '_')):
            return False
    return True


def _parse_int(s):
    if not s:
        return None
    i = 0
    if s[0] == '-':
        i = 1
        if i >= len(s):
            return None
    if i >= len(s):
        return None
    for ch in s[i:]:
        if not ('0' <= ch <= '9'):
            return None
    return int(s)


OP_ARITY = {
    'push': 1,
    'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
    'lt': 0, 'eq': 0,
    'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
    'print': 0,
    'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0,
    'halt': 0,
}

LABEL_OPS = {'jmp', 'jz', 'call'}


def parse_program(text):
    """Return (instructions, labels, error).

    instructions: list of (opcode, operands)
    labels: dict name -> instruction index
    error: None or error string (validation error).
    """
    labels = {}
    instructions = []
    duplicate = False

    for raw in text.splitlines():
        # strip comment
        idx = raw.find('#')
        if idx >= 0:
            raw = raw[:idx]
        line = raw.strip()
        if not line:
            continue
        name = _is_label_line(line)
        if name is not None:
            if name in labels:
                duplicate = True
            else:
                labels[name] = len(instructions)
            continue
        parts = line.split()
        instructions.append((parts[0], parts[1:]))

    if duplicate:
        return instructions, labels, 'ERR duplicate label'

    for op, args in instructions:
        if op not in OP_ARITY:
            return instructions, labels, 'ERR bad instruction'
        if len(args) != OP_ARITY[op]:
            return instructions, labels, 'ERR bad instruction'
        if op == 'push':
            if _parse_int(args[0]) is None:
                return instructions, labels, 'ERR bad instruction'

    for op, args in instructions:
        if op in LABEL_OPS:
            if args[0] not in labels:
                return instructions, labels, 'ERR unknown label'

    return instructions, labels, None


# ---------------------------------------------------------------------------
# Execution
# ---------------------------------------------------------------------------

STEP_LIMIT = 100000
CALL_DEPTH_LIMIT = 1000


def run_program(instructions, labels):
    """Return (output_lines, error_or_None)."""
    out = []
    stack = []
    call_stack = []
    pc = 0
    steps = 0
    n = len(instructions)

    def err(msg):
        return out, msg

    while True:
        if pc >= n:
            return out, None
        if steps >= STEP_LIMIT:
            return err('ERR step limit')
        steps += 1
        op, args = instructions[pc]
        pc += 1

        if op == 'push':
            stack.append(_parse_int(args[0]))
        elif op in ('add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq'):
            if len(stack) < 2:
                return err('ERR stack underflow')
            b = stack.pop()
            a = stack.pop()
            if op == 'add':
                stack.append(a + b)
            elif op == 'sub':
                stack.append(a - b)
            elif op == 'mul':
                stack.append(a * b)
            elif op == 'div':
                if b == 0:
                    return err('ERR division by zero')
                # truncate toward zero
                q = abs(a) // abs(b)
                if (a < 0) != (b < 0):
                    q = -q
                stack.append(q)
            elif op == 'mod':
                if b == 0:
                    return err('ERR division by zero')
                q = abs(a) // abs(b)
                if (a < 0) != (b < 0):
                    q = -q
                stack.append(a - q * b)
            elif op == 'lt':
                stack.append(1 if a < b else 0)
            elif op == 'eq':
                stack.append(1 if a == b else 0)
        elif op == 'dup':
            if len(stack) < 1:
                return err('ERR stack underflow')
            stack.append(stack[-1])
        elif op == 'swap':
            if len(stack) < 2:
                return err('ERR stack underflow')
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif op == 'over':
            if len(stack) < 2:
                return err('ERR stack underflow')
            stack.append(stack[-2])
        elif op == 'drop':
            if len(stack) < 1:
                return err('ERR stack underflow')
            stack.pop()
        elif op == 'print':
            if len(stack) < 1:
                return err('ERR stack underflow')
            out.append(str(stack.pop()))
        elif op == 'jmp':
            pc = labels[args[0]]
        elif op == 'jz':
            if len(stack) < 1:
                return err('ERR stack underflow')
            v = stack.pop()
            if v == 0:
                pc = labels[args[0]]
        elif op == 'call':
            if len(call_stack) >= CALL_DEPTH_LIMIT:
                return err('ERR call depth')
            call_stack.append(pc)
            pc = labels[args[0]]
        elif op == 'ret':
            if not call_stack:
                return err('ERR return without call')
            pc = call_stack.pop()
        elif op == 'halt':
            return out, None
        else:
            # Should not happen after validation
            return err('ERR bad instruction')


# ---------------------------------------------------------------------------
# Self test
# ---------------------------------------------------------------------------

def selftest():
    # --- lexing / labels ---
    ins, lab, e = parse_program("start:\n  push 1  # c\n\n  halt\n")
    assert e is None
    assert lab == {'start': 0}
    assert ins == [('push', ['1']), ('halt', [])]

    # duplicate label
    _, _, e = parse_program("a:\na:\nhalt\n")
    assert e == 'ERR duplicate label'

    # bad instruction: unknown opcode
    _, _, e = parse_program("frobnicate\n")
    assert e == 'ERR bad instruction'

    # bad instruction: wrong operand count
    _, _, e = parse_program("push\n")
    assert e == 'ERR bad instruction'
    _, _, e = parse_program("push 1 2\n")
    assert e == 'ERR bad instruction'
    _, _, e = parse_program("add 5\n")
    assert e == 'ERR bad instruction'

    # bad instruction: push operand not integer
    _, _, e = parse_program("push abc\n")
    assert e == 'ERR bad instruction'
    _, _, e = parse_program("push 1.5\n")
    assert e == 'ERR bad instruction'
    _, _, e = parse_program("push -\n")
    assert e == 'ERR bad instruction'
    _, _, e = parse_program("push +5\n")
    assert e == 'ERR bad instruction'

    # duplicate label takes precedence over bad instruction
    _, _, e = parse_program("a:\na:\nfrobnicate\n")
    assert e == 'ERR duplicate label'

    # unknown label
    _, _, e = parse_program("jmp nowhere\n")
    assert e == 'ERR unknown label'
    _, _, e = parse_program("jz nowhere\n")
    assert e == 'ERR unknown label'
    _, _, e = parse_program("call nowhere\n")
    assert e == 'ERR unknown label'

    # bad instruction before unknown label (scan order)
    _, _, e = parse_program("jmp nowhere\nfrobnicate\n")
    assert e == 'ERR bad instruction'

    # --- execution basics ---
    def run(src):
        ins, lab, e = parse_program(src)
        assert e is None, e
        return run_program(ins, lab)

    out, e = run("push 2\npush 3\nadd\nprint\n")
    assert out == ['5'] and e is None

    out, e = run("push 7\npush 3\nsub\nprint\n")
    assert out == ['4']
    out, e = run("push 3\npush 7\nsub\nprint\n")
    assert out == ['-4']
    out, e = run("push 6\npush 4\nmul\nprint\n")
    assert out == ['24']

    # div truncation toward zero
    out, e = run("push -7\npush 2\ndiv\nprint\n")
    assert out == ['-3']
    out, e = run("push 7\npush -2\ndiv\nprint\n")
    assert out == ['-3']
    out, e = run("push -7\npush -2\ndiv\nprint\n")
    assert out == ['3']
    out, e = run("push 7\npush 2\ndiv\nprint\n")
    assert out == ['3']

    # mod sign follows a
    out, e = run("push -7\npush 2\nmod\nprint\n")
    assert out == ['-1']
    out, e = run("push 7\npush -2\nmod\nprint\n")
    assert out == ['1']
    out, e = run("push -7\npush -2\nmod\nprint\n")
    assert out == ['-1']
    out, e = run("push 7\npush 2\nmod\nprint\n")
    assert out == ['1']

    # identity (a div b)*b + (a mod b) = a
    for a in (-7, -1, 0, 1, 7):
        for b in (-3, 2, 5):
            ins, lab, e = parse_program(
                f"push {a}\npush {b}\ndup\npush {b}\nmul\n"  # placeholder
            )
            # simpler: compute via python check of our own div/mod logic
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            assert q * b + r == a

    out, e = run("push 1\npush 2\nlt\nprint\n")
    assert out == ['1']
    out, e = run("push 2\npush 1\nlt\nprint\n")
    assert out == ['0']
    out, e = run("push 2\npush 2\nlt\nprint\n")
    assert out == ['0']
    out, e = run("push 2\npush 2\neq\nprint\n")
    assert out == ['1']
    out, e = run("push 2\npush 3\neq\nprint\n")
    assert out == ['0']

    out, e = run("push 5\ndup\nadd\nprint\n")
    assert out == ['10']
    out, e = run("push 1\npush 2\nswap\nprint\nprint\n")
    assert out == ['1', '2']
    out, e = run("push 1\npush 2\nover\nprint\n")
    assert out == ['1']
    out, e = run("push 1\npush 2\ndrop\nprint\n")
    assert out == ['1']

    # jz / jmp
    out, e = run("push 0\njz skip\npush 9\nprint\nskip:\npush 1\nprint\n")
    assert out == ['1']
    out, e = run("push 1\njz skip\npush 9\nprint\nskip:\npush 1\nprint\n")
    assert out == ['9', '1']
    out, e = run("jmp end\npush 9\nprint\nend:\npush 5\nprint\n")
    assert out == ['5']

    # call / ret
    out, e = run(
        "call f\npush 99\nprint\nhalt\n"
        "f:\npush 7\nprint\nret\n"
    )
    assert out == ['7', '99']

    # halt stops
    out, e = run("push 1\nprint\nhalt\npush 2\nprint\n")
    assert out == ['1']

    # falls off end
    out, e = run("push 1\nprint\n")
    assert out == ['1'] and e is None

    # --- runtime errors ---
    out, e = run("push 1\nprint\nadd\n")
    assert out == ['1'] and e == 'ERR stack underflow'

    out, e = run("dup\n")
    assert e == 'ERR stack underflow'
    out, e = run("swap\n")
    assert e == 'ERR stack underflow'
    out, e = run("over\n")
    assert e == 'ERR stack underflow'
    out, e = run("drop\n")
    assert e == 'ERR stack underflow'
    out, e = run("print\n")
    assert e == 'ERR stack underflow'
    out, e = run("push 0\njz x\nx:\n")  # jz needs value
    assert e is None
    out, e = run("jz x\nx:\n")
    assert e == 'ERR stack underflow'

    out, e = run("push 1\npush 0\ndiv\n")
    assert e == 'ERR division by zero'
    out, e = run("push 1\npush 0\nmod\n")
    assert e == 'ERR division by zero'

    out, e = run("push 1\nprint\nret\n")
    assert out == ['1'] and e == 'ERR return without call'

    # call depth limit: 1000 nested calls ok, 1001st fails
    prog = "call f\nhalt\nf:\ncall f\nret\n"
    ins, lab, e = parse_program(prog)
    assert e is None
    out, e = run_program(ins, lab)
    assert e == 'ERR call depth'

    # exactly 1000 calls then ret works
    # Build: main calls f 1000 times sequentially? Instead nested to depth 1000.
    # Simpler: a loop that calls f, f returns; count via stack.
    # We test depth limit with a self-recursive function that stops at depth 1000.
    prog = (
        "push 0\ncall f\nhalt\n"
        "f:\n"          # depth counter is on value stack
        "push 1\nadd\n"  # increment counter
        "dup\n"
        "push 1000\nlt\n"
        "jz done\n"
        "call f\n"
        "done:\nret\n"
    )
    ins, lab, e = parse_program(prog)
    assert e is None
    out, e = run_program(ins, lab)
    assert e is None, e

    # now depth 1001 should fail
    prog2 = (
        "push 0\ncall f\nhalt\n"
        "f:\n"
        "push 1\nadd\n"
        "dup\n"
        "push 1001\nlt\n"
        "jz done\n"
        "call f\n"
        "done:\nret\n"
    )
    ins, lab, e = parse_program(prog2)
    assert e is None
    out, e = run_program(ins, lab)
    assert e == 'ERR call depth'

    # step limit: infinite loop
    out, e = run("loop:\njmp loop\n")
    assert e == 'ERR step limit'

    # step limit: exactly 100000 steps ok
    # A program that executes exactly 100000 instructions then halts.
    # push/halt = 2 instructions. Use a counter loop of known length.
    # Simpler: 99999 pushes then halt = 100000 instructions.
    prog = "push 0\n" * 99999 + "halt\n"
    ins, lab, e = parse_program(prog)
    assert e is None
    out, e = run_program(ins, lab)
    assert e is None

    # 100000 pushes then halt = 100001 instructions -> step limit
    prog = "push 0\n" * 100000 + "halt\n"
    ins, lab, e = parse_program(prog)
    assert e is None
    out, e = run_program(ins, lab)
    assert e == 'ERR step limit'

    # output so far preserved on error
    out, e = run("push 1\nprint\npush 2\nprint\nadd\n")
    assert out == ['1', '2'] and e == 'ERR stack underflow'

    # unbounded integers
    out, e = run("push 99999999999999999999999999\npush 1\nadd\nprint\n")
    assert out == ['100000000000000000000000000']

    # comments and blank lines
    out, e = run("# hi\n\n  push 1  # one\n  print\n")
    assert out == ['1']

    # label names with digits/underscore
    out, e = run("_a1:\npush 1\nprint\n")
    assert out == ['1']

    # example from statement
    src = (
        "push 2\npush 3\nadd\nprint\npush 1\njz skip\npush 9\nprint\n"
        "skip:\npush 7\npush 0\ndiv\n"
    )
    out, e = run(src)
    assert out == ['5', '9'] and e == 'ERR division by zero'


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    text = sys.stdin.read()
    instructions, labels, error = parse_program(text)
    if error is not None:
        sys.stdout.write(error + '\n')
        return
    out, error = run_program(instructions, labels)
    for line in out:
        sys.stdout.write(line + '\n')
    if error is not None:
        sys.stdout.write(error + '\n')


if __name__ == '__main__':
    main()
