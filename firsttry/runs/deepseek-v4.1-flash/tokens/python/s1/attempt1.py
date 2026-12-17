import sys

def tokenize(line):
    tokens = []
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
        # skip spaces and tabs
        if c == ' ' or c == '\t':
            i += 1
            continue
        # ID
        if c.isascii() and (c.isalpha() or c == '_'):
            j = i + 1
            while j < n:
                d = line[j]
                if d.isascii() and (d.isalnum() or d == '_'):
                    j += 1
                else:
                    break
            tokens.append("ID:" + line[i:j])
            i = j
            continue
        # INT
        if c.isdigit() and c.isascii():
            j = i
            while j < n and line[j].isdigit() and line[j].isascii():
                j += 1
            # check if immediately followed by letter or underscore
            if j < n:
                d = line[j]
                if d.isascii() and (d.isalpha() or d == '_'):
                    return "ERR %d" % (i + 1)
            tokens.append("INT:" + line[i:j])
            i = j
            continue
        # STR
        if c == '"':
            start = i
            j = i + 1
            ok = False
            err_col = None
            while j < n:
                d = line[j]
                if d == '\\':
                    if j + 1 >= n:
                        err_col = j + 1
                        break
                    e = line[j + 1]
                    if e in ('"', '\\', 'n', 't'):
                        j += 2
                    else:
                        err_col = j + 1
                        break
                elif d == '"':
                    j += 1
                    ok = True
                    break
                else:
                    j += 1
            if err_col is not None:
                return "ERR %d" % err_col
            if not ok:
                return "ERR %d" % (start + 1)
            tokens.append("STR:" + line[start:j])
            i = j
            continue
        # OP
        two = line[i:i+2]
        if two in ("==", "!=", "<=", ">=", "&&", "||"):
            tokens.append("OP:" + two)
            i += 2
            continue
        if c in "+-*/<>=!(){};":
            tokens.append("OP:" + c)
            i += 1
            continue
        # error
        return "ERR %d" % (i + 1)
    return " ".join(tokens)

def main():
    data = sys.stdin.read()
    for line in data.split("\n"):
        # skip lines that are empty or only spaces/tabs
        if line.strip(" \t") == "":
            continue
        print(tokenize(line))

if __name__ == "__main__":
    main()
