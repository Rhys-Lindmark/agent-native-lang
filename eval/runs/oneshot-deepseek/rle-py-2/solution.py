import sys

def encode(s: str) -> str:
    if not s:
        return ""
    out = []
    i = 0
    n = len(s)
    while i < n:
        j = i + 1
        while j < n and s[j] == s[i]:
            j += 1
        out.append(str(j - i))
        out.append(s[i])
        i = j
    return "".join(out)

def decode(s: str):
    if s == "":
        return ""
    out = []
    i = 0
    n = len(s)
    while i < n:
        if not s[i].isdigit():
            return None
        j = i
        while j < n and s[j].isdigit():
            j += 1
        count_str = s[i:j]
        if len(count_str) > 1 and count_str[0] == '0':
            return None
        if j >= n:
            return None
        ch = s[j]
        if not (('A' <= ch <= 'Z') or ('a' <= ch <= 'z')):
            return None
        count = int(count_str)
        if count < 1:
            return None
        out.append(ch * count)
        i = j + 1
    return "".join(out)

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    result = []
    for line in lines:
        if line == "":
            continue
        if len(line) < 2 or line[1] != ' ':
            # Malformed command line; skip or treat? Task says format is "E <s>" or "D <s>".
            # We'll just skip lines that don't match.
            continue
        cmd = line[0]
        s = line[2:]
        if cmd == 'E':
            result.append(encode(s))
        elif cmd == 'D':
            dec = decode(s)
            if dec is None:
                result.append("ERR")
            else:
                result.append(dec)
        else:
            continue
    sys.stdout.write("\n".join(result))
    if result:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
