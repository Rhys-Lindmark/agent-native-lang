import sys

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    if not lines:
        sys.stdout.write("ERR")
        return
    first = lines[0]
    if not first or not first.isdigit() or first[0] == '0':
        sys.stdout.write("ERR")
        return
    W = int(first)
    if W < 1 or W > 200:
        sys.stdout.write("ERR")
        return

    rest = lines[1:]
    paragraphs = []
    current = []
    for line in rest:
        words = line.split()
        if words:
            current.extend(words)
        else:
            if current:
                paragraphs.append(current)
                current = []
    if current:
        paragraphs.append(current)

    out = []
    for para in paragraphs:
        cur_line = ""
        for word in para:
            if len(word) <= W:
                if not cur_line:
                    cur_line = word
                elif len(cur_line) + 1 + len(word) <= W:
                    cur_line += " " + word
                else:
                    out.append(cur_line)
                    cur_line = word
            else:
                if cur_line:
                    out.append(cur_line)
                    cur_line = ""
                i = 0
                while len(word) - i > W:
                    out.append(word[i:i+W])
                    i += W
                cur_line = word[i:]
        if cur_line:
            out.append(cur_line)
        out.append("")

    if out:
        out.pop()
    if out:
        sys.stdout.write("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
