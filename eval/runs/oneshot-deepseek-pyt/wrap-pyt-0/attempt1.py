import sys


def wrap_paragraph(words, width):
    """Wrap a single paragraph (list of words) to the given width."""
    lines = []
    current = ""  # current output line (no trailing space)

    for word in words:
        if len(word) <= width:
            if current == "":
                current = word
            elif len(current) + 1 + len(word) <= width:
                current = current + " " + word
            else:
                lines.append(current)
                current = word
        else:
            # Word longer than width.
            if current != "":
                lines.append(current)
                current = ""
            # Cut word into chunks of exactly width; remainder begins next line.
            i = 0
            while len(word) - i > width:
                lines.append(word[i:i + width])
                i += width
            # Remainder (1..width chars) becomes current line.
            current = word[i:]
            # If remainder is exactly width long, it's a full line by itself;
            # but later words could not follow it (would exceed width), so
            # keep it as current — next word will force a new line via check.
            # However if remainder length == width, any next word will overflow,
            # so it's effectively a line. We keep it as current; the overflow
            # check handles it. But if remainder is width and no more words,
            # it still gets appended at the end. Good.

    if current != "":
        lines.append(current)
    return lines


def parse_input(data):
    """Return (width, list_of_paragraphs) or raise ValueError on bad width."""
    # First line is width.
    nl = data.find("\n")
    if nl == -1:
        first = data
        rest = ""
    else:
        first = data[:nl]
        rest = data[nl + 1:]

    # Validate width: decimal integer 1..200, no sign, no leading zero.
    if len(first) == 0:
        raise ValueError("bad width")
    if not first.isdigit():
        raise ValueError("bad width")
    # isdigit allows unicode digits; restrict to ASCII 0-9
    for ch in first:
        if ch < "0" or ch > "9":
            raise ValueError("bad width")
    if len(first) > 1 and first[0] == "0":
        raise ValueError("bad width")
    width = int(first)
    if width < 1 or width > 200:
        raise ValueError("bad width")

    # Split rest into paragraphs separated by blank (word-less) lines.
    paragraphs = []
    current_words = []
    for line in rest.split("\n"):
        words = line.split()
        if words:
            current_words.extend(words)
        else:
            if current_words:
                paragraphs.append(current_words)
                current_words = []
    if current_words:
        paragraphs.append(current_words)

    return width, paragraphs


def solve(data):
    try:
        width, paragraphs = parse_input(data)
    except ValueError:
        return "ERR\n"

    if not paragraphs:
        return ""

    out_lines = []
    for idx, para in enumerate(paragraphs):
        if idx > 0:
            out_lines.append("")
        out_lines.extend(wrap_paragraph(para, width))

    return "".join(line + "\n" for line in out_lines)


def selftest():
    # Rule: width validation
    assert solve("10\nthe quick\n") == "the quick\n"
    assert solve("0\nhello\n") == "ERR\n"
    assert solve("201\nhello\n") == "ERR\n"
    assert solve("01\nhello\n") == "ERR\n"
    assert solve("+5\nhello\n") == "ERR\n"
    assert solve("-5\nhello\n") == "ERR\n"
    assert solve("abc\nhello\n") == "ERR\n"
    assert solve("\nhello\n") == "ERR\n"
    assert solve("200\nhello\n") == "hello\n"
    assert solve("1\nhello\n") == "h\ne\nl\nl\no\n"

    # Rule: greedy wrapping
    assert solve("10\nthe quick brown fox jumps over the lazy dog\n") == (
        "the quick\nbrown fox\njumps over\nthe lazy\ndog\n"
    )

    # Rule: long word cutting
    assert wrap_paragraph(["abcdefghijklm"], 5) == ["abcde", "fghij", "klm"]
    assert wrap_paragraph(["abcdefghij"], 5) == ["abcde", "fghij"]
    assert wrap_paragraph(["ab", "abcdefghijklm", "cd"], 5) == [
        "ab", "abcde", "fghij", "klm", "cd"
    ]
    # After remainder, later words may follow
    assert wrap_paragraph(["abcdefghijklm", "xy"], 5) == ["abcde", "fghij", "klm xy"]
    # Long word when current line non-empty: flush current first
    assert wrap_paragraph(["ab", "cdefghijk"], 5) == ["ab", "cdefg", "hijk"]

    # Rule: paragraphs separated by one empty line
    assert solve("10\nfoo\n\nbar\n") == "foo\n\nbar\n"
    assert solve("10\nfoo\n\n\nbar\n") == "foo\n\nbar\n"
    assert solve("10\nfoo\n   \nbar\n") == "foo\n\nbar\n"

    # Rule: no words -> print nothing
    assert solve("10\n\n   \n") == ""
    assert solve("10\n") == ""

    # Rule: every printed line ends with newline
    out = solve("10\nfoo bar\n")
    assert out.endswith("\n")
    for line in out.split("\n")[:-1]:
        assert "\n" not in line

    # Edge: word exactly width
    assert wrap_paragraph(["abcde"], 5) == ["abcde"]
    assert wrap_paragraph(["abcde", "f"], 5) == ["abcde", "f"]

    # Edge: multiple spaces / tabs treated as separators
    assert solve("10\na   b\tc\n") == "a b c\n"

    # Edge: width 1 with long word
    assert wrap_paragraph(["abc"], 1) == ["a", "b", "c"]


if __name__ == "__main__":
    selftest()
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
