import sys


def wrap_paragraph(words, width):
    """Wrap a single paragraph (list of words) to the given width."""
    lines = []
    current = ""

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
            if current != "":
                lines.append(current)
                current = ""
            i = 0
            while len(word) - i > width:
                lines.append(word[i:i + width])
                i += width
            current = word[i:]

    if current != "":
        lines.append(current)
    return lines


def parse_input(data):
    nl = data.find("\n")
    if nl == -1:
        first = data
        rest = ""
    else:
        first = data[:nl]
        rest = data[nl + 1:]

    if len(first) == 0:
        raise ValueError("bad width")
    for ch in first:
        if ch < "0" or ch > "9":
            raise ValueError("bad width")
    if len(first) > 1 and first[0] == "0":
        raise ValueError("bad width")
    width = int(first)
    if width < 1 or width > 200:
        raise ValueError("bad width")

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
    # Width validation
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

    # Greedy wrapping
    assert solve("10\nthe quick brown fox jumps over the lazy dog\n") == (
        "the quick\nbrown fox\njumps over\nthe lazy\ndog\n"
    )

    # Long word cutting
    assert wrap_paragraph(["abcdefghijklm"], 5) == ["abcde", "fghij", "klm"]
    assert wrap_paragraph(["abcdefghij"], 5) == ["abcde", "fghij"]
    assert wrap_paragraph(["ab", "abcdefghijklm", "cd"], 5) == [
        "ab", "abcde", "fghij", "klm", "cd"
    ]
    # Remainder "klm" (3) + "xy" -> "klm xy" is 6 > 5, so "xy" on new line
    assert wrap_paragraph(["abcdefghijklm", "xy"], 5) == [
        "abcde", "fghij", "klm", "xy"
    ]
    # Remainder + short word fits
    assert wrap_paragraph(["abcdefghijklm", "x"], 5) == [
        "abcde", "fghij", "klm x"
    ]
    # Long word when current line non-empty: flush current first
    assert wrap_paragraph(["ab", "cdefghijk"], 5) == ["ab", "cdefg", "hijk"]

    # Paragraphs separated by one empty line
    assert solve("10\nfoo\n\nbar\n") == "foo\n\nbar\n"
    assert solve("10\nfoo\n\n\nbar\n") == "foo\n\nbar\n"
    assert solve("10\nfoo\n   \nbar\n") == "foo\n\nbar\n"

    # No words -> print nothing
    assert solve("10\n\n   \n") == ""
    assert solve("10\n") == ""

    # Every printed line ends with newline
    out = solve("10\nfoo bar\n")
    assert out.endswith("\n")
    for line in out.split("\n")[:-1]:
        assert "\n" not in line

    # Word exactly width
    assert wrap_paragraph(["abcde"], 5) == ["abcde"]
    assert wrap_paragraph(["abcde", "f"], 5) == ["abcde", "f"]

    # Multiple spaces / tabs as separators
    assert solve("10\na   b\tc\n") == "a b c\n"

    # Width 1 with long word
    assert wrap_paragraph(["abc"], 1) == ["a", "b", "c"]

    # Example from task
    assert solve(
        "10\nthe quick brown fox jumps over the lazy dog\n\nsecond paragraph\n"
    ) == (
        "the quick\nbrown fox\njumps over\nthe lazy\ndog\n\nsecond\nparagraph\n"
    )


if __name__ == "__main__":
    selftest()
    data = sys.stdin.read()
    sys.stdout.write(solve(data))
