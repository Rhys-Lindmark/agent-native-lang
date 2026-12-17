import re
import sys


class VMError(Exception):
    pass


LABEL_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
INT_RE = re.compile(r"-?[0-9]+")

# opcode -> operand count
ARITY = {
    "push": 1,
    "add": 0, "sub": 0, "mul": 0, "div": 0, "mod": 0,
    "lt": 0, "eq": 0,
    "dup": 0, "swap": 0, "over": 0, "drop": 0,
    "print": 0,
    "jmp": 1, "jz": 1, "call": 1,
    "ret": 0, "halt": 0,
}
JUMPS = ("jmp", "jz", "call")


def fail(out, msg):
    sys.stdout.write("".join(out) + msg + "\n")


def main():
    # Values are unbounded; lift the int<->str digit limit so large
    # literals and large printed values work.
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)

    text = sys.stdin.read()

    labels = {}
    dup = False
    raw_instrs = []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if line.endswith(":") and LABEL_RE.fullmatch(line[:-1]):
            name = line[:-1]
            if name in labels:
                dup = True
            else:
                labels[name] = len(raw_instrs)
        else:
            raw_instrs.append(line.split())

    if dup:
        sys.stdout.write("ERR duplicate label\n")
        return

    prog = []
    for toks in raw_instrs:
        op, args = toks[0], toks[1:]
        if op not in ARITY or len(args) != ARITY[op]:
            sys.stdout.write("ERR bad instruction\n")
            return
        if op == "push":
            if not INT_RE.fullmatch(args[0]):
                sys.stdout.write("ERR bad instruction\n")
                return
            prog.append((op, int(args[0])))
        elif op in JUMPS:
            if args[0] not in labels:
                sys.stdout.write("ERR unknown label\n")
                return
            prog.append((op, labels[args[0]]))
        else:
            prog.append((op, None))

    out = []
    stack = []
    calls = []
    pc = 0
    steps = 0
    n = len(prog)

    def need(k):
        if len(stack) < k:
            raise VMError("ERR stack underflow")

    try:
        while pc < n:
            if steps >= 100000:
                raise VMError("ERR step limit")
            steps += 1
            op, arg = prog[pc]
            pc += 1

            if op == "push":
                stack.append(arg)
            elif op in ("add", "sub", "mul", "div", "mod", "lt", "eq"):
                need(2)
                b = stack.pop()
                a = stack.pop()
                if op == "add":
                    stack.append(a + b)
                elif op == "sub":
                    stack.append(a - b)
                elif op == "mul":
                    stack.append(a * b)
                elif op in ("div", "mod"):
                    if b == 0:
                        raise VMError("ERR division by zero")
                    q = abs(a) // abs(b)
                    if (a < 0) != (b < 0):
                        q = -q
                    if op == "div":
                        stack.append(q)
                    else:
                        stack.append(a - q * b)
                elif op == "lt":
                    stack.append(1 if a < b else 0)
                else:  # eq
                    stack.append(1 if a == b else 0)
            elif op == "dup":
                need(1)
                stack.append(stack[-1])
            elif op == "swap":
                need(2)
                stack[-1], stack[-2] = stack[-2], stack[-1]
            elif op == "over":
                need(2)
                stack.append(stack[-2])
            elif op == "drop":
                need(1)
                stack.pop()
            elif op == "print":
                need(1)
                out.append(str(stack.pop()) + "\n")
            elif op == "jmp":
                pc = arg
            elif op == "jz":
                need(1)
                if stack.pop() == 0:
                    pc = arg
            elif op == "call":
                if len(calls) >= 1000:
                    raise VMError("ERR call depth")
                calls.append(pc)
                pc = arg
            elif op == "ret":
                if not calls:
                    raise VMError("ERR return without call")
                pc = calls.pop()
            elif op == "halt":
                break
    except VMError as e:
        fail(out, str(e))
        return

    sys.stdout.write("".join(out))


if __name__ == "__main__":
    main()
