import sys, re
sys.set_int_max_str_digits(0)

LABEL = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*:$')
INT = re.compile(r'^-?[0-9]+$')
ZERO = {'add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq', 'dup', 'swap', 'over',
        'drop', 'print', 'ret', 'halt'}
JUMP = {'jmp', 'jz', 'call'}


def main():
    labels = {}
    instrs = []
    dup = False
    for line in sys.stdin.read().split('\n'):
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        if LABEL.match(line):
            n = line[:-1]
            if n in labels:
                dup = True
            labels[n] = len(instrs)
            continue
        instrs.append(line.split())
    if dup:
        print("ERR duplicate label")
        return
    for t in instrs:
        op = t[0]
        if op == 'push':
            if len(t) != 2 or not INT.match(t[1]):
                print("ERR bad instruction")
                return
        elif op in ZERO:
            if len(t) != 1:
                print("ERR bad instruction")
                return
        elif op in JUMP:
            if len(t) != 2:
                print("ERR bad instruction")
                return
            if t[1] not in labels:
                print("ERR unknown label")
                return
        else:
            print("ERR bad instruction")
            return

    out = []
    st = []
    cs = []
    pc = 0
    steps = 0
    n = len(instrs)
    err = None
    while pc < n:
        if steps >= 100000:
            err = "ERR step limit"
            break
        steps += 1
        t = instrs[pc]
        op = t[0]
        pc += 1
        if op == 'push':
            st.append(int(t[1]))
        elif op in ('add', 'sub', 'mul', 'div', 'mod', 'lt', 'eq'):
            if len(st) < 2:
                err = "ERR stack underflow"
                break
            b = st.pop()
            a = st.pop()
            if op == 'add':
                st.append(a + b)
            elif op == 'sub':
                st.append(a - b)
            elif op == 'mul':
                st.append(a * b)
            elif op == 'lt':
                st.append(1 if a < b else 0)
            elif op == 'eq':
                st.append(1 if a == b else 0)
            else:
                if b == 0:
                    err = "ERR division by zero"
                    break
                q = abs(a) // abs(b)
                if (a < 0) != (b < 0):
                    q = -q
                if op == 'div':
                    st.append(q)
                else:
                    st.append(a - q * b)
        elif op == 'dup':
            if not st:
                err = "ERR stack underflow"
                break
            st.append(st[-1])
        elif op == 'swap':
            if len(st) < 2:
                err = "ERR stack underflow"
                break
            st[-1], st[-2] = st[-2], st[-1]
        elif op == 'over':
            if len(st) < 2:
                err = "ERR stack underflow"
                break
            st.append(st[-2])
        elif op == 'drop':
            if not st:
                err = "ERR stack underflow"
                break
            st.pop()
        elif op == 'print':
            if not st:
                err = "ERR stack underflow"
                break
            out.append(str(st.pop()))
        elif op == 'jmp':
            pc = labels[t[1]]
        elif op == 'jz':
            if not st:
                err = "ERR stack underflow"
                break
            if st.pop() == 0:
                pc = labels[t[1]]
        elif op == 'call':
            if len(cs) >= 1000:
                err = "ERR call depth"
                break
            cs.append(pc)
            pc = labels[t[1]]
        elif op == 'ret':
            if not cs:
                err = "ERR return without call"
                break
            pc = cs.pop()
        elif op == 'halt':
            break
    if err:
        out.append(err)
    sys.stdout.write(''.join(s + '\n' for s in out))


main()
