import sys


def main():
    data = sys.stdin.read()
    if not data:
        return

    # Split first line
    lines = data.split('\n')
    first = lines[0]
    # Validate width: decimal integer 1..200, no sign, no leading zero
    if not first or not first.isdigit():
        print("ERR")
        return
    if len(first) > 1 and first[0] == '0':
        print("ERR")
        return
    W = int(first)
    if W < 1 or W > 200:
        print("ERR")
        return

    rest = '\n'.join(lines[1:])

    # Split rest into paragraphs: runs of lines containing at least one word
    # A line has a word if it contains a non-space, non-newline char
    raw_lines = rest.split('\n')

    paragraphs = []
    current_para_lines = []
    for ln in raw_lines:
        has_word = any(ch != ' ' for ch in ln)
        if has_word:
            current_para_lines.append(ln)
        else:
            if current_para_lines:
                paragraphs.append(current_para_lines)
                current_para_lines = []
    if current_para_lines:
        paragraphs.append(current_para_lines)

    if not paragraphs:
        return

    out_lines = []

    def wrap_paragraph(para_lines):
        # Extract words in order
        words = []
        for ln in para_lines:
            # split on spaces only (newlines already split)
            for w in ln.split(' '):
                if w:
                    words.append(w)

        result = []
        cur = ""  # current line content (no newline)

        def flush():
            nonlocal cur
            if cur != "":
                result.append(cur)
                cur = ""

        for word in words:
            if len(word) <= W:
                if cur == "":
                    cur = word
                elif len(cur) + 1 + len(word) <= W:
                    cur = cur + " " + word
                else:
                    flush()
                    cur = word
            else:
                # word longer than W
                if cur != "":
                    flush()
                # cut into pieces of exactly W
                pos = 0
                L = len(word)
                while L - pos > W:
                    result.append(word[pos:pos + W])
                    pos += W
                # remainder
                cur = word[pos:]

        flush()
        return result

    for i, para in enumerate(paragraphs):
        if i > 0:
            out_lines.append("")
        out_lines.extend(wrap_paragraph(para))

    sys.stdout.write('\n'.join(out_lines) + '\n')


if __name__ == "__main__":
    main()
