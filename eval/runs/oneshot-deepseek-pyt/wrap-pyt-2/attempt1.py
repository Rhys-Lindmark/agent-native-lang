import sys


def wrap_text(width, text):
    # Split into lines to detect paragraph boundaries
    lines = text.split('\n')
    # Build paragraphs: groups of consecutive lines containing at least one word
    paragraphs = []
    current = []
    for line in lines:
        words = line.split()
        if words:
            current.extend(words)
        else:
            if current:
                paragraphs.append(current)
                current = []
    if current:
        paragraphs.append(current)

    if not paragraphs:
        return ""

    output_lines = []
    for p_idx, words in enumerate(paragraphs):
        if p_idx > 0:
            output_lines.append("")
        cur = ""
        for word in words:
            if len(word) > width:
                # Long word: must start on a new line (unless current line empty)
                if cur != "":
                    output_lines.append(cur)
                    cur = ""
                # Cut into pieces of exactly width
                while len(word) > width:
                    output_lines.append(word[:width])
                    word = word[width:]
                # remainder (shorter than width) begins next line
                cur = word
            else:
                if cur == "":
                    cur = word
                elif len(cur) + 1 + len(word) <= width:
                    cur = cur + " " + word
                else:
                    output_lines.append(cur)
                    cur = word
        if cur != "":
            output_lines.append(cur)

    if not output_lines:
        return ""
    return "\n".join(output_lines) + "\n"


def selftest():
    # Rule: width validation - valid widths
    assert wrap_text(10, "the quick brown fox jumps over the lazy dog\n\nsecond paragraph\n") == \
        "the quick\nbrown fox\njumps over\nthe lazy\ndog\n\nsecond\nparagraph\n"

    # Rule: width 1
    assert wrap_text(1, "a b c\n") == "a\nb\nc\n"

    # Rule: long word cut into pieces of exactly W
    assert wrap_text(3, "abcdefg\n") == "abc\ndef\ng\n"

    # Rule: long word starts a new line unless current line empty
    assert wrap_text(3, "ab abcdef\n") == "ab\nabc\ndef\n"

    # Rule: remainder begins next line, later words may follow
    assert wrap_text(3, "abcdefg hi\n") == "abc\ndef\nghi\n"

    # Rule: remainder shorter than W, later words follow
    assert wrap_text(3, "abcd hi\n") == "abc\nd\nhi\n"

    # Rule: no words -> nothing
    assert wrap_text(5, "") == ""
    assert wrap_text(5, "   \n\n  \n") == ""

    # Rule: single empty line between paragraphs
    assert wrap_text(5, "a\n\n\n\nb\n") == "a\n\nb\n"

    # Rule: paragraph with multiple lines joined
    assert wrap_text(20, "hello\nworld\n\nfoo bar\n") == "hello world\n\nfoo bar\n"

    # Rule: word exactly fits
    assert wrap_text(5, "hello world\n") == "hello\nworld\n"

    # Rule: word fits with space
    assert wrap_text(5, "hi you\n") == "hi\nyou\n"

    # Rule: word fits on same line
    assert wrap_text(5, "hi yo\n") == "hi yo\n"

    # Rule: long word exactly W length
    assert wrap_text(3, "abc\n") == "abc\n"

    # Rule: long word > W, multiple pieces exactly
    assert wrap_text(2, "abcdef\n") == "ab\ncd\nef\n"

    # Rule: long word > W, remainder then words follow
    assert wrap_text(2, "abcde f\n") == "ab\ncd\ne\nf\n"

    # Rule: trailing newline handling
    assert wrap_text(5, "a\n") == "a\n"

    # Rule: multiple paragraphs separated by many blank lines
    assert wrap_text(10, "a\n\n\n\nb\n\nc\n") == "a\n\nb\n\nc\n"

    # Rule: width 200 boundary
    long_word = "x" * 250
    res = wrap_text(200, long_word + "\n")
    parts = res.split("\n")
    # 200 + 50, then remainder 50
    assert parts[0] == "x" * 200
    assert parts[1] == "x" * 50
    assert parts[2] == ""

    # Rule: width 1, long word
    assert wrap_text(1, "abc\n") == "a\nb\nc\n"

    # Rule: current line empty, long word, no extra blank line
    assert wrap_text(3, "abcdefg\n") == "abc\ndef\ng\n"

    # Rule: empty paragraph handling - only spaces lines separate
    assert wrap_text(5, "a\n   \nb\n") == "a\n\nb\n"


def main():
    data = sys.stdin.read()
    # First line is width
    nl = data.find('\n')
    if nl == -1:
        first = data
        rest = ""
    else:
        first = data[:nl]
        rest = data[nl + 1:]

    # Validate width
    valid = True
    if len(first) == 0:
        valid = False
    else:
        for ch in first:
            if ch < '0' or ch > '9':
                valid = False
                break
        if valid:
            if len(first) > 1 and first[0] == '0':
                valid = False
    if not valid:
        sys.stdout.write("ERR\n")
        return

    width = int(first)
    if width < 1 or width > 200:
        sys.stdout.write("ERR\n")
        return

    result = wrap_text(width, rest)
    sys.stdout.write(result)


if __name__ == "__main__":
    main()
