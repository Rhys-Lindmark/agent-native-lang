import sys

def main():
    data = sys.stdin.read()
    # Split into lines preserving structure
    lines = data.split('\n')
    if not lines:
        return
    first = lines[0]
    # Validate width
    if not first or not first.isdigit() or first[0] == '0' or not (1 <= int(first) <= 200):
        sys.stdout.write("ERR\n")
        return
    W = int(first)
    rest = lines[1:]
    # Group into paragraphs: runs of lines containing at least one word
    paragraphs = []
    current = []
    for line in rest:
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
        # Extract words from the paragraph lines
        words = []
        for line in para:
            for w in line.split():
                if w:
                    words.append(w)
        # Wrap
        cur = ''
        for word in words:
            if cur == '':
                # Start a new line with this word
                if len(word) <= W:
                    cur = word
                else:
                    # Cut long word into pieces of exactly W chars
                    i = 0
                    while len(word) - i > W:
                        out_lines.append(word[i:i+W])
                        i += W
                    cur = word[i:]
            else:
                if len(cur) + 1 + len(word) <= W:
                    cur = cur + ' ' + word
                else:
                    out_lines.append(cur)
                    if len(word) <= W:
                        cur = word
                    else:
                        i = 0
                        while len(word) - i > W:
                            out_lines.append(word[i:i+W])
                            i += W
                        cur = word[i:]
        if cur != '':
            out_lines.append(cur)
        out_lines.append('')  # paragraph separator (empty line)

    # Remove trailing empty line added after last paragraph
    if out_lines and out_lines[-1] == '':
        out_lines.pop()

    if out_lines:
        sys.stdout.write('\n'.join(out_lines) + '\n')

main()
