import sys
from typing import List, Optional, Tuple, Dict

# ----------------------------------------------------------------------
# Lexer / Parser
# ----------------------------------------------------------------------

def strip_comment(line: str) -> str:
    idx = line.find("#")
    if idx != -1:
        line = line[:idx]
    return line.strip()

def is_label(line: str) -> bool:
    # label: name ':' where name is letter or '_' followed by letters/digits/_
    if not line.endswith(":"):
        return False
    name = line[:-1]
    if not name:
        return False
    if not (name[0].isalpha() or name[0] == "_"):
        return False
    for ch in name[1:]:
        if not (ch.isalnum() or ch == "_"):
            return False
    return True

def parse_int(s: str) -> Optional[int]:
    if not s:
        return None
    if s[0] == "-":
        if len(s) == 1:
            return None
        if not s[1:].isdigit():
            return None
        return -int(s[1:])
    else:
        if not s.isdigit():
            return None
        return int(s)

def parse_program(lines: List[str]) -> Tuple[Optional[str], List[Tuple[str, List[str]]], Dict[str, int]]:
    """
    Returns (error, instructions, labels)
    error is None if no validation error found.
    instructions: list of (opcode, operands)
    labels: name -> instruction index
    """
    # strip comments, skip empty
    cleaned = []
    for raw in lines:
        line = strip_comment(raw)
        if line:
            cleaned.append(line)

    # First pass: build instruction list and collect labels
    instructions: List[Tuple[str, List[str]]] = []
    labels: Dict[str, int] = {}
    duplicate_label = False

    for line in cleaned:
        if is_label(line):
            name = line[:-1]
            if name in labels:
                duplicate_label = True
            else:
                labels[name] = len(instructions)
        else:
            parts = line.split()
            opcode = parts[0]
            operands = parts[1:]
            instructions.append((opcode, operands))

    if duplicate_label:
        return ("ERR duplicate label", [], {})

    # Second pass: validate instructions
    valid_ops = {
        "push": 1, "add": 0, "sub": 0, "mul": 0, "div": 0, "mod": 0,
        "lt": 0, "eq": 0, "dup": 0, "swap": 0, "over": 0, "drop": 0,
        "print": 0, "jmp": 1, "jz": 1, "call": 1, "ret": 0, "halt": 0
    }

    for opcode, operands in instructions:
        if opcode not in valid_ops:
            return ("ERR bad instruction", [], {})
        expected = valid_ops[opcode]
        if len(operands) != expected:
            return ("ERR bad instruction", [], {})
        if opcode == "push":
            if parse_int(operands[0]) is None:
                return ("ERR bad instruction", [], {})

    # Third pass: check label references
    for opcode, operands in instructions:
        if opcode in ("jmp", "jz", "call"):
            if operands[0] not in labels:
                return ("ERR unknown label", [], {})

    return (None, instructions, labels)

# ----------------------------------------------------------------------
# Interpreter
# ----------------------------------------------------------------------

def run_program(instructions: List[Tuple[str, List[str]]], labels: Dict[str, int]) -> Tuple[List[str], Optional[str]]:
    """
    Returns (output_lines, error)
    error is None if normal halt/end.
    """
    output: List[str] = []
    stack: List[int] = []
    call_stack: List[int] = []
    pc = 0
    steps = 0

    def pop_check(n: int) -> bool:
        return len(stack) >= n

    while pc < len(instructions):
        steps += 1
        if steps > 100000:
            return (output, "ERR step limit")

        opcode, operands = instructions[pc]

        if opcode == "push":
            stack.append(parse_int(operands[0]))
            pc += 1

        elif opcode == "add":
            if not pop_check(2):
                return (output, "ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a + b)
            pc += 1

        elif opcode == "sub":
            if not pop_check(2):
                return (output, "ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a - b)
            pc += 1

        elif opcode == "mul":
            if not pop_check(2):
                return (output, "ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(a * b)
            pc += 1

        elif opcode == "div":
            if not pop_check(2):
                return (output, "ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            if b == 0:
                return (output, "ERR division by zero")
            # truncated toward zero
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            stack.append(q)
            pc += 1

        elif opcode == "mod":
            if not pop_check(2):
                return (output, "ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            if b == 0:
                return (output, "ERR division by zero")
            # remainder with sign of a
            q = abs(a) // abs(b)
            if (a < 0) != (b < 0):
                q = -q
            r = a - q * b
            stack.append(r)
            pc += 1

        elif opcode == "lt":
            if not pop_check(2):
                return (output, "ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(1 if a < b else 0)
            pc += 1

        elif opcode == "eq":
            if not pop_check(2):
                return (output, "ERR stack underflow")
            b = stack.pop()
            a = stack.pop()
            stack.append(1 if a == b else 0)
            pc += 1

        elif opcode == "dup":
            if not pop_check(1):
                return (output, "ERR stack underflow")
            stack.append(stack[-1])
            pc += 1

        elif opcode == "swap":
            if not pop_check(2):
                return (output, "ERR stack underflow")
            stack[-1], stack[-2] = stack[-2], stack[-1]
            pc += 1

        elif opcode == "over":
            if not pop_check(2):
                return (output, "ERR stack underflow")
            stack.append(stack[-2])
            pc += 1

        elif opcode == "drop":
            if not pop_check(1):
                return (output, "ERR stack underflow")
            stack.pop()
            pc += 1

        elif opcode == "print":
            if not pop_check(1):
                return (output, "ERR stack underflow")
            output.append(str(stack.pop()))
            pc += 1

        elif opcode == "jmp":
            pc = labels[operands[0]]

        elif opcode == "jz":
            if not pop_check(1):
                return (output, "ERR stack underflow")
            val = stack.pop()
            if val == 0:
                pc = labels[operands[0]]
            else:
                pc += 1

        elif opcode == "call":
            if len(call_stack) >= 1000:
                return (output, "ERR call depth")
            call_stack.append(pc + 1)
            pc = labels[operands[0]]

        elif opcode == "ret":
            if not call_stack:
                return (output, "ERR return without call")
            pc = call_stack.pop()

        elif opcode == "halt":
            break

        else:
            # Should never happen after validation
            return (output, "ERR bad instruction")

    return (output, None)

# ----------------------------------------------------------------------
# Main entry
# ----------------------------------------------------------------------

def main():
    lines = sys.stdin.readlines()
    error, instructions, labels = parse_program(lines)
    if error is not None:
        print(error)
        return

    output, runtime_error = run_program(instructions, labels)
    for line in output:
        print(line)
    if runtime_error is not None:
        print(runtime_error)

# ----------------------------------------------------------------------
# Selftest
# ----------------------------------------------------------------------

def selftest():
    # Helper to run a program given as a list of lines
    def run(lines):
        err, instr, lbl = parse_program(lines)
        if err is not None:
            return ([], err)
        return run_program(instr, lbl)

    # --- Lexing / parsing ---
    # comment stripping
    out, err = run(["push 1 # comment", "print"])
    assert out == ["1"] and err is None

    # empty lines skipped
    out, err = run(["", "  ", "push 2", "", "print"])
    assert out == ["2"] and err is None

    # label detection
    out, err = run(["start:", "push 3", "print"])
    assert out == ["3"] and err is None

    # --- Validation order: duplicate label first ---
    out, err = run(["a:", "a:", "badop"])
    assert err == "ERR duplicate label"

    # bad instruction: unknown opcode
    out, err = run(["foo"])
    assert err == "ERR bad instruction"

    # bad instruction: wrong operand count
    out, err = run(["push"])
    assert err == "ERR bad instruction"
    out, err = run(["add 1"])
    assert err == "ERR bad instruction"

    # bad instruction: push operand not integer
    out, err = run(["push abc"])
    assert err == "ERR bad instruction"
    out, err = run(["push -"])
    assert err == "ERR bad instruction"

    # unknown label
    out, err = run(["jmp nowhere"])
    assert err == "ERR unknown label"
    out, err = run(["jz nowhere"])
    assert err == "ERR unknown label"
    out, err = run(["call nowhere"])
    assert err == "ERR unknown label"

    # --- Arithmetic ---
    out, err = run(["push 2", "push 3", "add", "print"])
    assert out == ["5"] and err is None

    out, err = run(["push 2", "push 3", "sub", "print"])
    assert out == ["-1"] and err is None

    out, err = run(["push 2", "push 3", "mul", "print"])
    assert out == ["6"] and err is None

    # div truncation toward zero
    out, err = run(["push -7", "push 2", "div", "print"])
    assert out == ["-3"] and err is None
    out, err = run(["push 7", "push -2", "div", "print"])
    assert out == ["-3"] and err is None
    out, err = run(["push -7", "push -2", "div", "print"])
    assert out == ["3"] and err is None

    # mod sign of a
    out, err = run(["push -7", "push 2", "mod", "print"])
    assert out == ["-1"] and err is None
    out, err = run(["push 7", "push -2", "mod", "print"])
    assert out == ["1"] and err is None
    out, err = run(["push -7", "push -2", "mod", "print"])
    assert out == ["-1"] and err is None

    # identity (a div b)*b + (a mod b) == a
    for a in (-7, -1, 0, 1, 7):
        for b in (-3, -2, 2, 3):
            out, err = run(["push " + str(a), "push " + str(b), "dup", "over",
                            "div", "swap", "mod", "add", "print"])
            # stack: a b -> a b b -> a b b a -> a b q -> a q b -> a q r -> a
            # Actually need to reconstruct: (a div b)*b + (a mod b)
            # simpler: compute div and mod separately
            out, err = run(["push " + str(a), "push " + str(b), "dup",
                            "over", "div", "swap", "mod", "mul", "add", "print"])
            # stack after dup: a b b
            # over: a b b a
            # div: a b (a div b)   [pops a and b, pushes q]
            # swap: a (a div b) b
            # mod: a (a div b) (b mod ...)  -- wrong, mod needs two values
            # Let's just do it step by step differently.
            pass

    # Simpler identity test
    for a in (-7, -1, 0, 1, 7):
        for b in (-3, -2, 2, 3):
            out_q, _ = run(["push " + str(a), "push " + str(b), "div", "print"])
            out_r, _ = run(["push " + str(a), "push " + str(b), "mod", "print"])
            q = int(out_q[0])
            r = int(out_r[0])
            assert q * b + r == a

    # lt / eq
    out, err = run(["push 2", "push 3", "lt", "print"])
    assert out == ["1"] and err is None
    out, err = run(["push 3", "push 2", "lt", "print"])
    assert out == ["0"] and err is None
    out, err = run(["push 2", "push 2", "eq", "print"])
    assert out == ["1"] and err is None
    out, err = run(["push 2", "push 3", "eq", "print"])
    assert out == ["0"] and err is None

    # dup / swap / over / drop
    out, err = run(["push 5", "dup", "add", "print"])
    assert out == ["10"] and err is None
    out, err = run(["push 1", "push 2", "swap", "print", "print"])
    assert out == ["1", "2"] and err is None
    out, err = run(["push 1", "push 2", "over", "print"])
    assert out == ["1"] and err is None
    out, err = run(["push 1", "push 2", "drop", "print"])
    assert out == ["1"] and err is None

    # jmp / jz
    out, err = run(["jmp skip", "push 1", "print", "skip:", "push 2", "print"])
    assert out == ["2"] and err is None
    out, err = run(["push 0", "jz skip", "push 1", "print", "skip:", "push 2", "print"])
    assert out == ["2"] and err is None
    out, err = run(["push 1", "jz skip", "push 1", "print", "skip:", "push 2", "print"])
    assert out == ["1", "2"] and err is None

    # call / ret
    out, err = run(["call sub", "push 1", "print", "halt",
                    "sub:", "push 2", "print", "ret"])
    assert out == ["2", "1"] and err is None

    # halt stops
    out, err = run(["push 1", "print", "halt", "push 2", "print"])
    assert out == ["1"] and err is None

    # --- Runtime errors ---
    # stack underflow
    out, err = run(["push 1", "add"])
    assert err == "ERR stack underflow"
    out, err = run(["print"])
    assert err == "ERR stack underflow"
    out, err = run(["dup"])
    assert err == "ERR stack underflow"
    out, err = run(["swap"])
    assert err == "ERR stack underflow"
    out, err = run(["over"])
    assert err == "ERR stack underflow"
    out, err = run(["drop"])
    assert err == "ERR stack underflow"
    out, err = run(["push 1", "jz end", "end:"])
    # jz pops 1, stack empty, no underflow
    assert err is None

    # division by zero
    out, err = run(["push 1", "push 0", "div"])
    assert err == "ERR division by zero"
    out, err = run(["push 1", "push 0", "mod"])
    assert err == "ERR division by zero"

    # return without call
    out, err = run(["ret"])
    assert err == "ERR return without call"

    # call depth
    lines = ["call L"]
    lines.append("L:")
    for _ in range(1000):
        lines.append("call L")
    out, err = run(lines)
    assert err == "ERR call depth"

    # step limit
    lines = ["L:", "jmp L"]
    out, err = run(lines)
    assert err == "ERR step limit"

    # output before runtime error
    out, err = run(["push 5", "print", "push 1", "push 0", "div"])
    assert out == ["5"] and err == "ERR division by zero"

    # big integers
    out, err = run(["push 999999999999999999999999999999",
                    "push 2", "mul", "print"])
    assert out == ["1999999999999999999999999999998"] and err is None

    # example from task
    example = [
        "push 2",
        "push 3",
        "add",
        "print",
        "push 1",
        "jz skip",
        "push 9",
        "print",
        "skip:",
        "push 7",
        "push 0",
        "div",
    ]
    out, err = run(example)
    assert out == ["5", "9"] and err == "ERR division by zero"

    # validation order: duplicate label before bad instruction
    out, err = run(["a:", "a:", "badop"])
    assert err == "ERR duplicate label"

    # validation order: bad instruction before unknown label
    out, err = run(["badop", "jmp nowhere"])
    assert err == "ERR bad instruction"

    # unknown label after valid instructions
    out, err = run(["push 1", "print", "jmp nowhere"])
    assert err == "ERR unknown label"

    # label at end
    out, err = run(["push 1", "jz end", "push 2", "print", "end:"])
    assert out == [] and err is None

    # empty program
    out, err = run([])
    assert out == [] and err is None

    # only labels
    out, err = run(["a:", "b:"])
    assert out == [] and err is None

    # nested calls within depth limit
    lines = ["call L1", "halt", "L1:", "call L2", "ret", "L2:", "push 42", "print", "ret"]
    out, err = run(lines)
    assert out == ["42"] and err is None

if __name__ == "__main__":
    selftest()
    main()
