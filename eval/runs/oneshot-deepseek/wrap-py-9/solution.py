import sys


def main():
    data = sys.stdin.read()
    if not data:
        return

    # Split first line (width) from the rest
    nl = data.find('\n')
    if nl == -1:
        first_line = data
        rest = ''
    else:
        first_line = data[:nl]
        rest = data[nl+1:]

    # Validate width: decimal integer 1..200, no sign, no leading zero
    valid = True
    if not first_line:
        valid = False
    else:
        for ch in first_line:
            if ch < '0' or ch > '9':
                valid = False
                break
        if valid:
            if len(first_line) > 1 and first_line[0] == '0':
                valid = False
            else:
                w = int(first_line)
                if w < 1 or w > 200:
                    valid = False

    if not valid:
        sys.stdout.write("ERR\n")
        return

    W = int(first_line)

    # Parse paragraphs: split rest into lines, group runs of lines containing words
    lines = rest.split('\n')
    # Note: if rest ends with '\n', split gives trailing empty string; that's fine

    paragraphs = []
    current_words = []
    for line in lines:
        # words in this line: split on spaces only (newlines already separated)
        words = line.split(' ')
        words = [x for x in words if x != '']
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

    for pi, para in enumerate(paragraphs):
        if pi > 0:
            out_lines.append('')

        cur = ''  # current output line content (without trailing newline)
        for word in para:
            if len(word) <= W:
                if cur == '':
                    cur = word
                elif len(cur) + 1 + len(word) <= W:
                    cur = cur + ' ' + word
                else:
                    out_lines.append(cur)
                    cur = word
            else:
                # long word
                if cur != '':
                    out_lines.append(cur)
                    cur = ''
                # cut into pieces of exactly W
                pos = 0
                L = len(word)
                while L - pos > W:
                    out_lines.append(word[pos:pos+W])
                    pos += W
                # remainder (1..W chars) begins next line
                cur = word[pos:]
        if cur != '':
            out_lines.append(cur)

    sys.stdout.write('\n'.join(out_lines) + '\n')


if __name__ == '__main__':
    main()
