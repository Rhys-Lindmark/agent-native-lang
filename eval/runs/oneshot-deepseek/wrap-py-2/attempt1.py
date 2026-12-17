import sys


def main():
    data = sys.stdin.read()
    lines = data.split('\n')

    first = lines[0] if lines else ''
    if not first.isdigit() or not (1 <= len(first) <= 3) or first[0] == '0' or int(first) < 1 or int(first) > 200:
        sys.stdout.write('ERR')
        return
    # Ensure no sign, no leading zero (already), and only digits
    if not all(c.isdigit() for c in first):
        sys.stdout.write('ERR')
        return

    W = int(first)

    text_lines = lines[1:]

    # Build paragraphs: runs of lines containing at least one word
    paragraphs = []
    current = []
    for line in text_lines:
        if line.strip() == '':
            if current:
                paragraphs.append(current)
                current = []
        else:
            current.append(line)
    if current:
        paragraphs.append(current)

    out_lines = []

    for para in paragraphs:
        # Get words from paragraph lines
        words = []
        for line in para:
            for w in line.split():
                words.append(w)

        if not words:
            continue

        cur = ''
        for w in words:
            if len(w) > W:
                # Long word handling
                if cur != '':
                    out_lines.append(cur)
                    cur = ''
                # Cut into pieces of exactly W
                pos = 0
                while len(w) - pos > W:
                    out_lines.append(w[pos:pos + W])
                    pos += W
                # remainder
                cur = w[pos:]
                # If remainder is exactly W length? The loop above leaves <= W.
                # If remainder is empty (word length multiple of W), cur = ''
            else:
                if cur == '':
                    cur = w
                elif len(cur) + 1 + len(w) <= W:
                    cur += ' ' + w
                else:
                    out_lines.append(cur)
                    cur = w
        if cur != '':
            out_lines.append(cur)

        # Add empty line between paragraphs (will be handled by joining)
        # We'll mark paragraph boundaries by appending a special marker
        out_lines.append(None)  # marker for paragraph break

    # Remove trailing marker
    while out_lines and out_lines[-1] is None:
        out_lines.pop()

    result = []
    for item in out_lines:
        if item is None:
            result.append('')
        else:
            result.append(item)

    if result:
        sys.stdout.write('\n'.join(result) + '\n')


if __name__ == '__main__':
    main()
