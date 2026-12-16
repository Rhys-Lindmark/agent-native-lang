import sys

def encode(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        j = i
        while j < n and s[j] == c:
            j += 1
        out.append(str(j - i))
        out.append(c)
        i = j
    return ''.join(out)

def decode(s):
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
        if j >= n or not s[j].isalpha():
            return None
        count = int(count_str)
        out.append(s[j] * count)
        i = j + 1
    return ''.join(out)

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    results = []
    for line in lines:
        if line == '':
            continue
        if len(line) < 2 or line[1] != ' ':
            continue
        cmd = line[0]
        arg = line[2:]
        if cmd == 'E':
            results.append(encode(arg))
        elif cmd == 'D':
            r = decode(arg)
            results.append('ERR' if r is None else r)
    sys.stdout.write('\n'.join(results) + ('\n' if results else ''))

if __name__ == '__main__':
    main()
