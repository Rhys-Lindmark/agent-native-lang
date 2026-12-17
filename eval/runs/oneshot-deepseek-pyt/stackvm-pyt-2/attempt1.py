import sys


def tokenize_line(line):
    """Strip comment and whitespace; return None for empty lines, else list of tokens."""
    idx = line.find('#')
    if idx != -1:
        line = line[:idx]
    line = line.strip()
    if not line:
        return None
    return line.split()


def is_label_line(tokens):
    if len(tokens) != 1:
        return False
    t = tokens[0]
    if not t.endswith(':'):
        return False
    name = t[:-1]
    return is_valid_label(name)


def is_valid_label(name):
    if not name:
        return False
    c = name[0]
    if not (c.isalpha() and c.isascii() or c == '_'):
        return False
    for c in name[1:]:
        if not ((c.isalnum() and c.isascii()) or c == '_'):
            return False
    return True


def parse_program(text):
    """Parse text into (labels dict, instructions list). Returns (labels, instrs, error)."""
    labels = {}
    instrs = []
    duplicate = False
    for line in text.split('\n'):
        tokens = tokenize_line(line)
        if tokens is None:
            continue
        if is_label_line(tokens):
            name = tokens[0][:-1]
            if name in labels:
                duplicate = True
            else:
                labels[name] = len(instrs)
            continue
        instrs.append(tokens)
    if duplicate:
        return labels, instrs, 'ERR duplicate label'
    return labels, instrs, None


ARITH = {'add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq'}
UNARY = {'dup', 'swap', 'over', 'drop', 'print', 'ret', 'halt'}
JUMPS = {'jmp', 'jz', 'call'}
NO_OPERAND = ARITH | {'dup', 'swap', 'over', 'drop', 'print', 'ret', 'halt'}


def validate(labels, instrs):
    """Return error string or None."""
    for tokens in instrs:
        op = tokens[0]
        if op == 'push':
            if len(tokens) != 2:
                return 'ERR bad instruction'
            if not is_integer(tokens[1]):
                return 'ERR bad instruction'
        elif op in NO_OPERAND:
            if len(tokens) != 1:
                return 'ERR bad instruction'
        elif op in JUMPS:
            if len(tokens) != 2:
                return 'ERR bad instruction'
            if tokens[1] not in labels:
                return 'ERR unknown label'
        else:
            return 'ERR bad instruction'
    return None


def is_integer(s):
    if not s:
        return False
    i = 0
    if s[0] == '-':
        if len(s) == 1:
            return False
        i = 1
    for c in s[i:]:
        if not ('0' <= c <= '9'):
            return False
    return True


class Machine:
    def __init__(self, labels, instrs, out):
        self.labels = labels
        self.instrs = instrs
        self.stack = []
        self.callstack = []
        self.pc = 0
        self.out = out
        self.steps = 0

    def run(self):
        instrs = self.instrs
        while True:
            if self.pc >= len(instrs):
                return None
            if self.steps >= 100000:
                return 'ERR step limit'
            self.steps += 1
            tokens = instrs[self.pc]
            op = tokens[0]
            err = self.execute(op, tokens)
            if err is not None:
                return err

    def execute(self, op, tokens):
        st = self.stack
        if op == 'push':
            st.append(int(tokens[1]))
            self.pc += 1
            return None
        if op == 'dup':
            if len(st) < 1:
                return 'ERR stack underflow'
            st.append(st[-1])
            self.pc += 1
            return None
        if op == 'swap':
            if len(st) < 2:
                return 'ERR stack underflow'
            st[-1], st[-2] = st[-2], st[-1]
            self.pc += 1
            return None
        if op == 'over':
            if len(st) < 2:
                return 'ERR stack underflow'
            st.append(st[-2])
            self.pc += 1
            return None
        if op == 'drop':
            if len(st) < 1:
                return 'ERR stack underflow'
            st.pop()
            self.pc += 1
            return None
        if op == 'print':
            if len(st) < 1:
                return 'ERR stack underflow'
            self.out.append(str(st.pop()))
            self.pc += 1
            return None
        if op in ARITH:
            if len(st) < 2:
                return 'ERR stack underflow'
            b = st.pop()
            a = st.pop()
            if op == 'add':
                st.append(a + b)
            elif op == 'sub':
                st.append(a - b)
            elif op == 'mul':
                st.append(a * b)
            elif op == 'div':
                if b == 0:
                    return 'ERR division by zero'
                q = abs(a) // abs(b)
                if (a < 0) != (b < 0):
                    q = -q
                st.append(q)
            elif op == 'mod':
                if b == 0:
                    return 'ERR division by zero'
                q = abs(a) // abs(b)
                if (a < 0) != (b < 0):
                    q = -q
                st.append(a - q * b)
            elif op == 'lt':
                st.append(1 if a < b else 0)
            elif op == 'eq':
                st.append(1 if a == b else 0)
            self.pc += 1
            return None
        if op == 'jmp':
            self.pc = self.labels[tokens[1]]
            return None
        if op == 'jz':
            if len(st) < 1:
                return 'ERR stack underflow'
            v = st.pop()
            if v == 0:
                self.pc = self.labels[tokens[1]]
            else:
                self.pc += 1
            return None
        if op == 'call':
            if len(self.callstack) >= 1000:
                return 'ERR call depth'
            self.callstack.append(self.pc + 1)
            self.pc = self.labels[tokens[1]]
            return None
        if op == 'ret':
            if not self.callstack:
                return 'ERR return without call'
            self.pc = self.callstack.pop()
            return None
        if op == 'halt':
            self.pc = len(self.instrs)
            return None
        return 'ERR bad instruction'


def run_program(text):
    labels, instrs, err = parse_program(text)
    if err is None:
        err = validate(labels, instrs)
    if err is not None:
        return err + '\n'
    out = []
    m = Machine(labels, instrs, out)
    err = m.run()
    result = '\n'.join(out)
    if out:
        result += '\n'
    if err is not None:
        result += err + '\n'
    return result


def selftest():
    # basic arithmetic
    assert run_program("push 2\npush 3\nadd\nprint\n") == "5\n"
    assert run_program("push 2\npush 3\nsub\nprint\n") == "-1\n"
    assert run_program("push 2\npush 3\nmul\nprint\n") == "6\n"
    # div truncates toward zero
    assert run_program("push -7\npush 2\ndiv\nprint\n") == "-3\n"
    assert run_program("push 7\npush -2\ndiv\nprint\n") == "-3\n"
    # mod sign of a
    assert run_program("push -7\npush 2\nmod\nprint\n") == "-1\n"
    assert run_program("push 7\npush -2\nmod\nprint\n") == "1\n"
    # lt, eq
    assert run_program("push 1\npush 2\nlt\nprint\n") == "1\n"
    assert run_program("push 2\npush 2\neq\nprint\n") == "1\n"
    # dup, swap, over, drop
    assert run_program("push 1\ndup\nadd\nprint\n") == "2\n"
    assert run_program("push 1\npush 2\nswap\nprint\nprint\n") == "1\n2\n"
    assert run_program("push 1\npush 2\nover\nprint\nprint\nprint\n") == "1\n2\n1\n"
    assert run_program("push 1\npush 2\ndrop\nprint\n") == "1\n"
    # jump
    assert run_program("jmp end\npush 1\nprint\nend:\npush 2\nprint\n") == "2\n"
    assert run_program("push 1\njz end\npush 9\nprint\nend:\nhalt\n") == ""
    assert run_program("push 0\njz end\npush 9\nprint\nend:\npush 5\nprint\n") == "5\n"
    # call/ret
    assert run_program("call f\nhalt\nf:\npush 42\nprint\nret\n") == "42\n"
    # comments and blank lines
    assert run_program("# comment\n\npush 1 # inline\nprint\n") == "1\n"
    # halt
    assert run_program("push 1\nprint\nhalt\npush 2\nprint\n") == "1\n"
    # errors: duplicate label
    assert run_program("a:\na:\nhalt\n") == "ERR duplicate label\n"
    # bad instruction
    assert run_program("bogus\n") == "ERR bad instruction\n"
    assert run_program("push x\n") == "ERR bad instruction\n"
    assert run_program("push\n") == "ERR bad instruction\n"
    assert run_program("push 1 2\n") == "ERR bad instruction\n"
    assert run_program("add 1\n") == "ERR bad instruction\n"
    assert run_program("jmp\n") == "ERR bad instruction\n"
    # unknown label
    assert run_program("jmp nowhere\n") == "ERR unknown label\n"
    assert run_program("push 0\njz nowhere\n") == "ERR unknown label\n"
    assert run_program("call nowhere\n") == "ERR unknown label\n"
    # validation order: duplicate label before bad instruction
    assert run_program("a:\na:\nbogus\n") == "ERR duplicate label\n"
    # validation order: bad instruction before unknown label
    assert run_program("bogus\njmp nowhere\n") == "ERR bad instruction\n"
    # stack underflow
    assert run_program("add\n") == "ERR stack underflow\n"
    assert run_program("push 1\nprint\nprint\n") == "1\nERR stack underflow\n"
    assert run_program("dup\n") == "ERR stack underflow\n"
    assert run_program("swap\n") == "ERR stack underflow\n"
    assert run_program("over\n") == "ERR stack underflow\n"
    assert run_program("drop\n") == "ERR stack underflow\n"
    assert run_program("jz x\nx:\n") == "ERR stack underflow\n"
    # division by zero
    assert run_program("push 1\npush 0\ndiv\n") == "ERR division by zero\n"
    assert run_program("push 1\npush 0\nmod\n") == "ERR division by zero\n"
    # output so far then error
    assert run_program("push 1\nprint\npush 2\npush 0\ndiv\n") == "1\nERR division by zero\n"
    # return without call
    assert run_program("ret\n") == "ERR return without call\n"
    # call depth
    prog = "call f\nhalt\nf:\ncall f\nret\n"
    assert run_program(prog) == "ERR call depth\n"
    # step limit
    prog = "loop:\njmp loop\n"
    assert run_program(prog) == "ERR step limit\n"
    # unbounded integers
    assert run_program("push 99999999999999999999999999\npush 1\nadd\nprint\n") == "100000000000000000000000000\n"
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
    assert run_program(example) == "5\n9\nERR division by zero\n"


def main():
    data = sys.stdin.read()
    sys.stdout.write(run_program(data))


if __name__ == "__main__":
    main()
