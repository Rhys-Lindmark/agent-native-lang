import sys


def main():
    data = sys.stdin.read()
    # Split first line from the rest, preserving the rest exactly.
    nl = data.find('\n')
    if nl == -1:
        first = data
        rest = ''
    else:
        first = data[:nl]
        rest = data[nl + 1:]

    # Validate width: decimal integer 1..200, no sign, no leading zero.
    if not first.isdigit() or (len(first) > 1 and first[0] == '0'):
        sys.stdout.write('ERR\n')
        return
    W = int(first)
    if not (1 <= W <= 200):
        sys.stdout.write('ERR\n')
        return

    # Split rest into paragraphs. A paragraph is a maximal run of lines
    # containing at least one word. Lines with no words separate paragraphs.
    paragraphs = []
    current_words = []
    for line in rest.split('\n'):
        words = line.split()
        if words:
            current_words.extend(words)
        else:
            if current_words:
                paragraphs.append(current_words)
                current_words = []
    if current_words:
        paragraphs.append(current_words)

    out_lines = []

    for pi, words in enumerate(paragraphs):
        if pi > 0:
            out_lines.append('')

        cur = ''  # current line content (no trailing space)

        for word in words:
            if len(word) > W:
                # Long word: flush current line first if non-empty.
                if cur:
                    out_lines.append(cur)
                    cur = ''
                # Cut into pieces of exactly W chars.
                i = 0
                while len(word) - i > W:
                    out_lines.append(word[i:i + W])
                    i += W
                # Remainder begins next line.
                cur = word[i:]
            else:
                if not cur:
                    cur = word
                elif len(cur) + 1 + len(word) <= W:
                    cur = cur + ' ' + word
                else:
                    out_lines.append(cur)
                    cur = word

        if cur:
            out_lines.append(cur)

    if out_lines:
        sys.stdout.write('\n'.join(out_lines) + '\n')


if __name__ == '__main__':
    main()
