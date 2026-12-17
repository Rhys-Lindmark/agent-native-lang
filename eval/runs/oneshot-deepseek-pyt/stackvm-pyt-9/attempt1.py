import sys

MAX_CALL_DEPTH = 1000
STEP_LIMIT = 100000


def lex(text):
    lines = []
    for raw in text.splitlines():
        i = raw.find('#')
        if i >= 0:
            raw = raw[:i]
        raw = raw.strip()
        if raw:
            lines.append(raw)
    return lines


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
    # decimal, optional leading '-'
    if not s:
        return None
    body = s[1:] if s[0] == '-' else s
    if not body:
        return None
    if not body.isdigit():
        return None
    return int(s)


OPCODES = {
    'push': 1,
    'add': 0, 'sub': 0, 'mul': 0, 'div': 0, 'mod': 0,
    'lt': 0, 'eq': 0,
    'dup': 0, 'swap': 0, 'over': 0, 'drop': 0, 'print': 0,
    'jmp': 1, 'jz': 1, 'call': 1, 'ret': 0, 'halt': 0,
}

LABEL_OPS = {'jmp', 'jz', 'call'}


def parse_program(text):
    lines = lex(text)
    labels = {}
    instrs = []
    # First pass: collect labels and instruction lines (with label -> index mapping)
    for line in lines:
        if is_label_line(line):
            name = line[:-1]
            if name in labels:
                return None, ('ERR duplicate label',)
            labels[name] = len(instrs)
        else:
            instrs.append(line)
    # Second pass: validate instructions
    parsed = []
    for line in instrs:
        parts = line.split()
        op = parts[0]
        if op not in OPCODES:
            return None, ('ERR bad instruction',)
        argc = OPCODES[op]
        if len(parts) - 1 != argc:
            return None, ('ERR bad instruction',)
        if op == 'push':
            v = parse_int(parts[1])
            if v is None:
                return None, ('ERR bad instruction',)
            parsed.append(('push', v))
        elif op in LABEL_OPS:
            target = parts[1]
            if target not in labels:
                return None, ('ERR unknown label',)
            parsed.append((op, labels[target]))
        else:
            parsed.append((op,))
    return (parsed, labels), None


def run(program):
    instrs = program
    out = []
    stack = []
    callstack = []
    pc = 0
    steps = 0
    n = len(instrs)
    while pc < n:
        steps += 1
        if steps > STEP_LIMIT:
            return out, 'ERR step limit'
        ins = instrs[pc]
        op = ins[0]
        if op == 'push':
            stack.append(ins[1])
            pc += 1
        elif op == 'add':
            if len(stack) < 2:
                return out, 'ERR stack underflow'
            b = stack.pop(); a = stack.pop()
            stack.append(a + b)
            pc += 1
        elif op == 'sub':
            if len(stack) < 2:
                return out, 'ERR stack underflow'
            b = stack.pop(); a = stack.pop()
            stack.append(a - b)
            pc += 1
        elif op == 'mul':
            if len(stack) < 2:
                return out, 'ERR stack underflow'
            b = stack.pop(); a = stack.pop()
            stack.append(a * b)
            pc += 1
        elif op == 'div':
            if len(stack) < 2:
                return out, 'ERR stack underflow'
            b = stack.pop(); a = stack.pop()
            if b == 0:
                return out, 'ERR division by zero'
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q)
            pc += 1
        elif op == 'mod':
            if len(stack) < 2:
                return out, 'ERR stack underflow'
            b = stack.pop(); a = stack.pop()
            if b == 0:
                return out, 'ERR division by zero'
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            stack.append(r)
            pc += 1
        elif op == 'lt':
            if len(stack) < 2:
                return out, 'ERR stack underflow'
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a < b else 0)
            pc += 1
        elif op == 'eq':
            if len(stack) < 2:
                return out, 'ERR stack underflow'
            b = stack.pop(); a = stack.pop()
            stack.append(1 if a == b else 0)
            pc += 1
        elif op == 'dup':
            if len(stack) < 1:
                return out, 'ERR stack underflow'
            stack.append(stack[-1])
            pc += 1
        elif op == 'swap':
            if len(stack) < 2:
                return out, 'ERR stack underflow'
            stack[-1], stack[-2] = stack[-2], stack[-1]
            pc += 1
        elif op == 'over':
            if len(stack) < 2:
                return out, 'ERR stack underflow'
            stack.append(stack[-2])
            pc += 1
        elif op == 'drop':
            if len(stack) < 1:
                return out, 'ERR stack underflow'
            stack.pop()
            pc += 1
        elif op == 'print':
            if len(stack) < 1:
                return out, 'ERR stack underflow'
            out.append(str(stack.pop()))
            pc += 1
        elif op == 'jmp':
            pc = ins[1]
        elif op == 'jz':
            if len(stack) < 1:
                return out, 'ERR stack underflow'
            v = stack.pop()
            if v == 0:
                pc = ins[1]
            else:
                pc += 1
        elif op == 'call':
            if len(callstack) >= MAX_CALL_DEPTH:
                return out, 'ERR call depth'
            callstack.append(pc + 1)
            pc = ins[1]
        elif op == 'ret':
            if not callstack:
                return out, 'ERR return without call'
            pc = callstack.pop()
        elif op == 'halt':
            return out, None
        else:
            return out, 'ERR bad instruction'
    return out, None


def execute(text):
    program, err = parse_program(text)
    if err is not None:
        return [err[0]]
    out, rerr = run(program)
    result = list(out)
    if rerr is not None:
        result.append(rerr)
    return result


def selftest():
    # lexing / comments / empty lines
    assert lex("push 1 # hi\n\n   # only comment\npush 2") == ["push 1", "push 2"]
    # label detection
    assert is_label_line("foo:")
    assert is_label_line("_x1:")
    assert not is_label_line("1x:")
    assert not is_label_line("foo: bar")
    # parse_int
    assert parse_int("123") == 123
    assert parse_int("-5") == -5
    assert parse_int("+5") is None
    assert parse_int("1.5") is None
    assert parse_int("-") is None
    # duplicate label
    assert execute("a:\na:\nhalt") == ["ERR duplicate label"]
    # bad instruction: unknown opcode
    assert execute("frobnicate") == ["ERR bad instruction"]
    # bad instruction: wrong operand count
    assert execute("push") == ["ERR bad instruction"]
    assert execute("add 1") == ["ERR bad instruction"]
    # bad push operand
    assert execute("push x") == ["ERR bad instruction"]
    # unknown label
    assert execute("jmp nowhere") == ["ERR unknown label"]
    assert execute("call nowhere") == ["ERR unknown label"]
    # validation order: duplicate label before bad instruction
    assert execute("a:\na:\nbogus") == ["ERR duplicate label"]
    # validation order: bad instruction before unknown label
    assert execute("bogus\njmp nowhere") == ["ERR bad instruction"]
    # basic arithmetic
    assert execute("push 2\npush 3\nadd\nprint") == ["5"]
    assert execute("push 5\npush 3\nsub\nprint") == ["2"]
    assert execute("push 5\npush 3\nmul\nprint") == ["15"]
    assert execute("push 7\npush 2\ndiv\nprint") == ["3"]
    assert execute("push -7\npush 2\ndiv\nprint") == ["-3"]
    assert execute("push 7\npush -2\ndiv\nprint") == ["-3"]
    # mod sign of a
    assert execute("push 7\npush 3\nmod\nprint") == ["1"]
    assert execute("push -7\npush 3\nmod\nprint") == ["-1"]
    assert execute("push 7\npush -3\nmod\nprint") == ["1"]
    # identity (a div b)*b + (a mod b) == a
    for a in (-7, -3, 0, 3, 7):
        for b in (-3, -2, 2, 3):
            prog = f"push {a}\npush {b}\ndup\npush {a}\nswap\ndiv\npush {b}\nmul\nswap\nmod\nadd\nprint"
            # simpler: compute q and r separately
            prog = f"push {a}\npush {b}\ndiv\npush {a}\npush {b}\nmod\npush {b}\nmul\nadd\nprint"
            assert execute(prog) == [str(a)]
    # lt / eq
    assert execute("push 1\npush 2\nlt\nprint") == ["1"]
    assert execute("push 2\npush 1\nlt\nprint") == ["0"]
    assert execute("push 2\npush 2\neq\nprint") == ["1"]
    assert execute("push 2\npush 3\neq\nprint") == ["0"]
    # dup / swap / over / drop
    assert execute("push 1\ndup\nadd\nprint") == ["2"]
    assert execute("push 1\npush 2\nswap\nsub\nprint") == ["1"]
    assert execute("push 1\npush 2\nover\nprint\nprint\nprint") == ["1", "2", "1"]
    assert execute("push 1\npush 2\ndrop\nprint") == ["1"]
    # jmp
    assert execute("jmp end\npush 9\nprint\nend:\npush 1\nprint") == ["1"]
    # jz
    assert execute("push 0\njz skip\npush 9\nprint\nskip:\npush 1\nprint") == ["1"]
    assert execute("push 1\njz skip\npush 9\nprint\nskip:\npush 1\nprint") == ["9", "1"]
    # call / ret
    assert execute("call sub\npush 2\nprint\nhalt\nsub:\npush 1\nprint\nret") == ["1", "2"]
    # halt stops
    assert execute("push 1\nprint\nhalt\npush 2\nprint") == ["1"]
    # stops after last instruction
    assert execute("push 1\nprint") == ["1"]
    # stack underflow
    assert execute("add") == ["ERR stack underflow"]
    assert execute("push 1\nprint\nprint") == ["1", "ERR stack underflow"]
    assert execute("dup") == ["ERR stack underflow"]
    assert execute("swap") == ["ERR stack underflow"]
    assert execute("over") == ["ERR stack underflow"]
    assert execute("drop") == ["ERR stack underflow"]
    assert execute("push 0\njz x\nx:") == []
    # division by zero
    assert execute("push 1\npush 0\ndiv") == ["ERR division by zero"]
    assert execute("push 1\npush 0\nmod") == ["ERR division by zero"]
    assert execute("push 5\nprint\npush 1\npush 0\ndiv") == ["5", "ERR division by zero"]
    # return without call
    assert execute("ret") == ["ERR return without call"]
    # call depth
    prog = "call f\nhalt\nf:\n" + "call f\n" * 1000 + "ret\n"
    # 1000 calls allowed, 1001st should fail
    res = execute(prog)
    assert res == ["ERR call depth"], res
    # exactly 1000 nested calls ok
    prog_ok = "call f\nhalt\nf:\n" + "call f\n" * 999 + "ret\n" + "ret\n"
    # this nests: initial call (depth1) + 999 more = 1000, then rets
    res = execute(prog_ok)
    assert res == [], res
    # step limit
    prog = "loop:\njmp loop"
    assert execute(prog) == ["ERR step limit"]
    # exactly 100000 steps ok, 100001 triggers
    # Use a loop that does 100000 steps then halts
    prog = "push 1\n" + "drop\npush 1\n" * 49999 + "halt"
    # steps: push(1) + 49999*(drop,push) = 1 + 99998 = 99999, then halt = 100000
    assert execute(prog) == []
    # one more instruction triggers limit
    prog2 = "push 1\n" + "drop\npush 1\n" * 49999 + "drop\nhalt"
    # steps: 1 + 99998 + 1(drop) = 100000, halt = 100001 -> limit
    assert execute(prog2) == ["ERR step limit"]
    # example from task
    ex = """push 2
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
    assert execute(ex) == ["5", "9", "ERR division by zero"]
    # comment handling in real program
    assert execute("push 1 # one\nprint # show") == ["1"]


def main():
    data = sys.stdin.read()
    result = execute(data)
    sys.stdout.write("\n".join(result) + ("\n" if result else ""))


if __name__ == "__main__":
    main()
