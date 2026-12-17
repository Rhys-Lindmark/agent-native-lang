import sys

def tokenize(line):
    tokens = []
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
        if c in ' \t':
            i += 1
            continue
        col = i + 1
        if c.isalpha() and c.isascii() or c == '_':
            j = i + 1
            while j < n and (line[j].isascii() and (line[j].isalnum() or line[j] == '_')):
                j += 1
            tokens.append("ID:" + line[i:j])
            i = j
        elif c.isdigit() and c.isascii():
            j = i + 1
            while j < n and line[j].isdigit() and line[j].isascii():
                j += 1
            if j < n and (line[j].isascii() and (line[j].isalpha() or line[j] == '_')):
                return "ERR " + str(col)
            tokens.append("INT:" + line[i:j])
            i = j
        elif c == '"':
            j = i + 1
            ok = False
            while j < n:
                ch = line[j]
                if ch == '\\':
                    if j + 1 < n and line[j+1] in '"\\nt':
                        j += 2
                        continue
                    else:
                        return "ERR " + str(j + 1)
                elif ch == '"':
                    j += 1
                    ok = True
                    break
                else:
                    j += 1
            if not ok:
                return "ERR " + str(col)
            tokens.append("STR:" + line[i:j])
            i = j
        else:
            two = line[i:i+2]
            if two in ('==', '!=', '<=', '>=', '&&', '||'):
                tokens.append("OP:" + two)
                i += 2
            elif c in '+-*/<>=!(){};':
                tokens.append("OP:" + c)
                i += 1
            else:
                return "ERR " + str(col)
    return " ".join(tokens)

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    out = []
    for line in lines:
        if line.strip(' \t') == '':
            continue
        out.append(tokenize(line))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
