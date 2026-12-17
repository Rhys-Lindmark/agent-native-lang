import sys


def encode(s: str) -> str:
    if not s:
        return ""
    out = []
    i = 0
    n = len(s)
    while i < n:
        j = i
        while j < n and s[j] == s[i]:
            j += 1
        out.append(str(j - i))
        out.append(s[i])
        i = j
    return "".join(out)


def decode(s: str):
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
        if count_str[0] == '0':
            return None
        if j >= n:
            return None
        ch = s[j]
        if not (('a' <= ch <= 'z') or ('A' <= ch <= 'Z')):
            return None
        out.append(ch * int(count_str))
        i = j + 1
    return "".join(out)


def main():
    data = sys.stdin.read()
    lines = data.split("\n")
    results = []
    for line in lines:
        if line == "":
            continue
        if len(line) >= 2 and line[1] == ' ' and line[0] in ('E', 'D'):
            cmd = line[0]
            arg = line[2:]
            if cmd == 'E':
                results.append(encode(arg))
            else:
                dec = decode(arg)
                results.append("ERR" if dec is None else dec)
        else:
            results.append("ERR")
    sys.stdout.write("\n".join(results))
    if results:
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()
