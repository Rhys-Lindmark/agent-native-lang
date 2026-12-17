import sys


def main():
    data = sys.stdin.read()
    if not data:
        return

    # Split into lines, keeping structure. The first line is W.
    # We must handle the case where the first line has any content.
    lines = data.split('\n')

    first = lines[0]
    # Validate W: decimal integer 1..200, no sign, no leading zero
    valid = True
    if not first:
        valid = False
    else:
        for ch in first:
            if ch < '0' or ch > '9':
                valid = False
                break
        if valid:
            if len(first) > 1 and first[0] == '0':
                valid = False
            else:
                w = int(first)
                if w < 1 or w > 200:
                    valid = False

    if not valid:
        sys.stdout.write("ERR\n")
        return

    w = int(first)

    # The remaining lines form the text. Note: if input ended right after
    # the first line (no newline), lines has length 1 and text is empty.
    text_lines = lines[1:]

    # Build paragraphs: a paragraph is a run of lines containing at least one word.
    # Lines with no words separate paragraphs.
    paragraphs = []
    current_words = []

    for line in text_lines:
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

    for p_idx, words in enumerate(paragraphs):
        if p_idx > 0:
            out_lines.append("")

        cur = ""  # current line content (may be empty meaning no line started)

        for word in words:
            if len(word) > w:
                # Long word: if current line is non-empty, flush it first.
                if cur != "":
                    out_lines.append(cur)
                    cur = ""
                # Cut into pieces of exactly w characters.
                i = 0
                n = len(word)
                while n - i > w:
                    out_lines.append(word[i:i + w])
                    i += w
                # Remainder begins the next line.
                cur = word[i:]
            else:
                if cur == "":
                    cur = word
                elif len(cur) + 1 + len(word) <= w:
                    cur = cur + " " + word
                else:
                    out_lines.append(cur)
                    cur = word

        if cur != "":
            out_lines.append(cur)

    sys.stdout.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
