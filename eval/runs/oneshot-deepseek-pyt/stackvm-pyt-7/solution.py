import sys

# ---------------------------------------------------------------------------
# Parsing / validation
# ---------------------------------------------------------------------------

def is_label_name(s):
    if not s:
        return False
    c = s[0]
    if not (c.isalpha() and c.isascii()) and c != '_':
        return False
    for c in s[1:]:
        if not ((c.isalnum() and c.isascii()) or c == '_'):
            return False
    return True


def parse_int(s):
    """Return int or None if not a valid decimal integer (optional leading -)."""
    if not s:
        return None
    body = s[1:] if s[0] == '-' else s
    if not body:
        return None
    for c in body:
        if c < '0' or c > '9':
            return None
    return int(s)


ARITY = {
    'push': 1,
    'add': 0, 'sub': 0, 'mul': 0,
    'div': 0, 'mod': 0,
    'lt': 0, 'eq': 0,
    'dup': 0, 'swap': 0, 'over': 0, 'drop': 0,
    'print': 0,
    'jmp': 1, 'jz': 1, 'call': 1,
    'ret': 0, 'halt': 0,
}

LABEL_OPS = {'jmp', 'jz', 'call'}


def parse_program(text):
    """Return (instructions, labels, error).

    instructions: list of (opcode, operands) tuples
    labels: dict name -> instruction index
    error: None or error string
    """
    lines = text.split('\n')
    instructions = []
    labels = {}
    duplicate = False

    for raw in lines:
        # strip comment
        idx = raw.find('#')
        if idx >= 0:
            raw = raw[:idx]
        line = raw.strip()
        if not line:
            continue
        # label definition?
        if line.endswith(':'):
            name = line[:-1]
            if is_label_name(name):
                if name in labels:
                    duplicate = True
                else:
                    labels[name] = len(instructions)
                continue
            # else fall through -> bad instruction
        parts = line.split()
        instructions.append(parts)

    if duplicate:
        return instructions, labels, 'ERR duplicate label'

    # validate instructions in order
    for parts in instructions:
        op = parts[0]
        if op not in ARITY:
            return instructions, labels, 'ERR bad instruction'
        if len(parts) - 1 != ARITY[op]:
            return instructions, labels, 'ERR bad instruction'
        if op == 'push':
            if parse_int(parts[1]) is None:
                return instructions, labels, 'ERR bad instruction'

    for parts in instructions:
        op = parts[0]
        if op in LABEL_OPS:
            if parts[1] not in labels:
                return instructions, labels, 'ERR unknown label'

    return instructions, labels, None


# ---------------------------------------------------------------------------
# Execution
# ---------------------------------------------------------------------------

STEP_LIMIT = 100000
CALL_DEPTH_LIMIT = 1000


def run(instructions, labels):
    """Return (output_lines, error_or_None)."""
    out = []
    stack = []
    call_stack = []
    ip = 0
    n = len(instructions)
    steps = 0

    def pop1():
        if not stack:
            raise RuntimeError('ERR stack underflow')
        return stack.pop()

    def need(k):
        if len(stack) < k:
            raise RuntimeError('ERR stack underflow')

    while True:
        if ip >= n:
            break
        if steps >= STEP_LIMIT:
            return out, 'ERR step limit'
        steps += 1

        parts = instructions[ip]
        op = parts[0]
        next_ip = ip + 1

        try:
            if op == 'push':
                stack.append(parse_int(parts[1]))
            elif op == 'add':
                need(2)
                b = stack.pop()
                a = stack.pop()
                stack.append(a + b)
            elif op == 'sub':
                need(2)
                b = stack.pop()
                a = stack.pop()
                stack.append(a - b)
            elif op == 'mul':
                need(2)
                b = stack.pop()
                a = stack.pop()
                stack.append(a * b)
            elif op == 'div':
                need(2)
                b = stack.pop()
                a = stack.pop()
                if b == 0:
                    raise RuntimeError('ERR division by zero')
                # truncate toward zero
                q = abs(a) // abs(b)
                if (a < 0) != (b < 0):
                    q = -q
                stack.append(q)
            elif op == 'mod':
                need(2)
                b = stack.pop()
                a = stack.pop()
                if b == 0:
                    raise RuntimeError('ERR division by zero')
                q = abs(a) // abs(b)
                if (a < 0) != (b < 0):
                    q = -q
                r = a - q * b
                stack.append(r)
            elif op == 'lt':
                need(2)
                b = stack.pop()
                a = stack.pop()
                stack.append(1 if a < b else 0)
            elif op == 'eq':
                need(2)
                b = stack.pop()
                a = stack.pop()
                stack.append(1 if a == b else 0)
            elif op == 'dup':
                need(1)
                stack.append(stack[-1])
            elif op == 'swap':
                need(2)
                stack[-1], stack[-2] = stack[-2], stack[-1]
            elif op == 'over':
                need(2)
                stack.append(stack[-2])
            elif op == 'drop':
                need(1)
                stack.pop()
            elif op == 'print':
                v = pop1()
                out.append(str(v))
            elif op == 'jmp':
                next_ip = labels[parts[1]]
            elif op == 'jz':
                v = pop1()
                if v == 0:
                    next_ip = labels[parts[1]]
            elif op == 'call':
                if len(call_stack) >= CALL_DEPTH_LIMIT:
                    raise RuntimeError('ERR call depth')
                call_stack.append(next_ip)
                next_ip = labels[parts[1]]
            elif op == 'ret':
                if not call_stack:
                    raise RuntimeError('ERR return without call')
                next_ip = call_stack.pop()
            elif op == 'halt':
                break
        except RuntimeError as e:
            return out, str(e)

        ip = next_ip

    return out, None


def execute_text(text):
    instructions, labels, err = parse_program(text)
    if err is not None:
        return [err]
    out, rerr = run(instructions, labels)
    if rerr is not None:
        out.append(rerr)
    return out


# ---------------------------------------------------------------------------
# Self test
# ---------------------------------------------------------------------------

def selftest():
    # basic arithmetic and print
    assert execute_text("push 2\npush 3\nadd\nprint") == ["5"]
    assert execute_text("push 5\npush 3\nsub\nprint") == ["2"]
    assert execute_text("push 5\npush 3\nmul\nprint") == ["15"]

    # div truncates toward zero
    assert execute_text("push -7\npush 2\ndiv\nprint") == ["-3"]
    assert execute_text("push 7\npush -2\ndiv\nprint") == ["-3"]
    assert execute_text("push -7\npush -2\ndiv\nprint") == ["3"]

    # mod sign of a
    assert execute_text("push -7\npush 2\nmod\nprint") == ["-1"]
    assert execute_text("push 7\npush -2\nmod\nprint") == ["1"]
    assert execute_text("push -7\npush -2\nmod\nprint") == ["-1"]
    # identity (a div b)*b + (a mod b) = a
    for a in (-7, -1, 0, 1, 7):
        for b in (-3, -1, 1, 3):
            out = execute_text(f"push {a}\npush {b}\ndiv\npush {b}\nmul\n"
                               f"push {a}\npush {b}\nmod\nadd\nprint")
            assert out == [str(a)], (a, b, out)

    # lt / eq
    assert execute_text("push 1\npush 2\nlt\nprint") == ["1"]
    assert execute_text("push 2\npush 1\nlt\nprint") == ["0"]
    assert execute_text("push 2\npush 2\neq\nprint") == ["1"]
    assert execute_text("push 2\npush 3\neq\nprint") == ["0"]

    # dup swap over drop
    assert execute_text("push 1\ndup\nprint\nprint") == ["1", "1"]
    assert execute_text("push 1\npush 2\nswap\nprint\nprint") == ["1", "2"]
    assert execute_text("push 1\npush 2\nover\nprint") == ["1"]
    assert execute_text("push 1\npush 2\ndrop\nprint") == ["1"]

    # labels, jmp, jz
    assert execute_text("push 1\njz skip\npush 9\nprint\nskip:\npush 7\nprint") \
        == ["9", "7"]
    assert execute_text("push 0\njz skip\npush 9\nprint\nskip:\npush 7\nprint") \
        == ["7"]
    assert execute_text("jmp end\npush 1\nprint\nend:\npush 2\nprint") == ["2"]

    # call / ret
    assert execute_text(
        "push 1\ncall f\nprint\nhalt\nf:\npush 2\nadd\nret"
    ) == ["3"]

    # halt
    assert execute_text("push 1\nprint\nhalt\npush 2\nprint") == ["1"]

    # comments and blank lines
    assert execute_text("# hi\n\n  push 1   # trailing\nprint") == ["1"]

    # duplicate label
    assert execute_text("a:\npush 1\na:\npush 2") == ["ERR duplicate label"]

    # bad instruction: unknown opcode
    assert execute_text("frobnicate") == ["ERR bad instruction"]
    # wrong operand count
    assert execute_text("push") == ["ERR bad instruction"]
    assert execute_text("push 1 2") == ["ERR bad instruction"]
    assert execute_text("add 1") == ["ERR bad instruction"]
    # push operand not integer
    assert execute_text("push abc") == ["ERR bad instruction"]
    assert execute_text("push 1.5") == ["ERR bad instruction"]
    assert execute_text("push -") == ["ERR bad instruction"]
    assert execute_text("push +3") == ["ERR bad instruction"]

    # unknown label
    assert execute_text("jmp nowhere") == ["ERR unknown label"]
    assert execute_text("push 0\njz nowhere") == ["ERR unknown label"]
    assert execute_text("call nowhere") == ["ERR unknown label"]

    # validation order: duplicate label wins over bad instruction
    assert execute_text("a:\na:\nfrobnicate") == ["ERR duplicate label"]
    # bad instruction wins over unknown label
    assert execute_text("jmp nowhere\nfrobnicate") == ["ERR bad instruction"]

    # stack underflow
    assert execute_text("add") == ["ERR stack underflow"]
    assert execute_text("push 1\nprint\nprint") == ["1", "ERR stack underflow"]
    assert execute_text("drop") == ["ERR stack underflow"]
    assert execute_text("swap") == ["ERR stack underflow"]
    assert execute_text("over") == ["ERR stack underflow"]
    assert execute_text("dup") == ["ERR stack underflow"]

    # division by zero (output so far kept)
    assert execute_text("push 5\nprint\npush 1\npush 0\ndiv") == ["5", "ERR division by zero"]
    assert execute_text("push 1\npush 0\nmod") == ["ERR division by zero"]

    # return without call
    assert execute_text("ret") == ["ERR return without call"]

    # call depth: 1000 calls ok, 1001st fails
    prog = "call f\nhalt\nf:\ncall f\nret"
    # This recurses forever; depth limit should trigger
    out = execute_text(prog)
    assert out == ["ERR call depth"], out

    # exactly 1000 calls allowed then a non-call
    lines = []
    for i in range(1000):
        lines.append(f"call f{i}")
    lines.append("push 42")
    lines.append("print")
    lines.append("halt")
    for i in range(1000):
        lines.append(f"f{i}:")
        lines.append("ret")
    out = execute_text("\n".join(lines))
    assert out == ["42"], out

    # step limit
    out = execute_text("loop:\njmp loop")
    assert out == ["ERR step limit"], out

    # step limit: exactly 100000 steps ok
    # program: push 0, then 99999 drops? simpler: a loop counting is hard.
    # Use 100000 instructions executed exactly: push then 99999 drops is 100000.
    # But drops need values. Instead use jmp loop with a halt reachable?
    # Simpler: 100000 straight-line no-ops via 'push 0' + 'drop' pairs.
    # 50000 pairs = 100000 instructions.
    lines = []
    for _ in range(50000):
        lines.append("push 0")
        lines.append("drop")
    out = execute_text("\n".join(lines))
    assert out == [], out

    # 100001 steps triggers limit
    lines = []
    for _ in range(50000):
        lines.append("push 0")
        lines.append("drop")
    lines.append("push 0")  # 100001st instruction
    out = execute_text("\n".join(lines))
    assert out == ["ERR step limit"], out

    # unbounded integers
    assert execute_text("push 1000000000000000000000\npush 1000000000000000000000\nmul\nprint") \
        == ["1000000000000000000000000000000000000000000"]

    # label at end of program
    assert execute_text("push 1\nprint\nend:") == ["1"]
    assert execute_text("jmp end\npush 1\nprint\nend:") == []

    # underscore label
    assert execute_text("_x:\npush 1\nprint") == ["1"]

    # label-like but invalid name -> bad instruction
    assert execute_text("1abc:\npush 1") == ["ERR bad instruction"]

    # print keeps output before runtime error
    assert execute_text("push 1\nprint\npush 2\nprint\nret") == ["1", "2", "ERR return without call"]

    # empty program
    assert execute_text("") == []
    assert execute_text("# only comments\n\n") == []


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    text = sys.stdin.read()
    result = execute_text(text)
    sys.stdout.write("\n".join(result))
    if result:
        sys.stdout.write("\n")
