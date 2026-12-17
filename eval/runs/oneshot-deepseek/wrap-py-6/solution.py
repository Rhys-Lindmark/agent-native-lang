import sys


def main():
    data = sys.stdin.read()
    if not data:
        return
    # Split first line
    nl = data.find('\n')
    if nl == -1:
        first = data
        rest = ''
    else:
        first = data[:nl]
        rest = data[nl+1:]

    # Validate width
    if not first or not first.isdigit() or first[0] == '0' or not (1 <= int(first) <= 200):
        # also ensure no sign, no leading zero
        sys.stdout.write('ERR\n')
        return

    W = int(first)

    # Split rest into lines
    lines = rest.split('\n')

    # Build paragraphs: runs of lines containing at least one word
    paragraphs = []
    current = []
    for line in lines:
        has_word = any(c not in ' \n' for c in line)
        if has_word:
            current.append(line)
        else:
            if current:
                paragraphs.append(current)
                current = []
    if current:
        paragraphs.append(current)

    if not paragraphs:
        return

    out_lines = []

    for p_idx, para in enumerate(paragraphs):
        if p_idx > 0:
            out_lines.append('')
        # Gather words
        words = []
        for line in para:
            for w in line.split():
                words.append(w)

        # Wrap
        cur = ''  # current output line content (without trailing newline)
        for word in words:
            if len(word) > W:
                # Word longer than W
                if cur:
                    out_lines.append(cur)
                    cur = ''
                # Cut into pieces of exactly W
                i = 0
                while len(word) - i >= W:
                    out_lines.append(word[i:i+W])
                    i += W
                rem = word[i:]
                cur = rem  # may be empty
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


main()
