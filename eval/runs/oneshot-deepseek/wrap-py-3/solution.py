import sys

def main():
    data = sys.stdin.read()
    if not data:
        return

    # Split first line (up to first newline) for width
    nl = data.find('\n')
    if nl == -1:
        first = data
        rest = ''
    else:
        first = data[:nl]
        rest = data[nl+1:]

    # Validate width: decimal integer 1..200, no sign, no leading zero
    if not first.isdigit():
        sys.stdout.write("ERR\n")
        return
    # no leading zero (unless it's just "0", but 0 is out of range anyway)
    if len(first) > 1 and first[0] == '0':
        sys.stdout.write("ERR\n")
        return
    W = int(first)
    if W < 1 or W > 200:
        sys.stdout.write("ERR\n")
        return

    # Parse paragraphs from rest
    lines = rest.split('\n')
    paragraphs = []
    current_words = []
    for line in lines:
        words = line.split()
        if words:
            current_words.extend(words)
        else:
            if current_words:
                paragraphs.append(current_words)
                current_words = []
    if current_words:
        paragraphs.append(current_words)

    if not paragraphs:
        return

    out_lines = []

    for pi, words in enumerate(paragraphs):
        if pi > 0:
            out_lines.append('')
        # wrap greedily
        cur = ''  # current line content
        for w in words:
            if len(w) <= W:
                if cur == '':
                    cur = w
                elif len(cur) + 1 + len(w) <= W:
                    cur = cur + ' ' + w
                else:
                    out_lines.append(cur)
                    cur = w
            else:
                # word longer than W
                if cur != '':
                    out_lines.append(cur)
                    cur = ''
                # cut into pieces of exactly W
                i = 0
                L = len(w)
                while L - i > W:
                    out_lines.append(w[i:i+W])
                    i += W
                # remainder begins next line
                cur = w[i:]
        if cur != '':
            out_lines.append(cur)

    sys.stdout.write('\n'.join(out_lines) + '\n')

if __name__ == '__main__':
    main()
