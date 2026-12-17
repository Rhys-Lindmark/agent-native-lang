import sys


def parse_width(s):
    # Valid: decimal integer 1..200, no sign, no leading zero
    if not s:
        return None
    if not s.isdigit():
        return None
    if len(s) > 1 and s[0] == '0':
        return None
    w = int(s)
    if w < 1 or w > 200:
        return None
    return w


def wrap_paragraph(words, W):
    lines = []
    cur = ""
    for word in words:
        while True:
            if cur == "":
                if len(word) <= W:
                    cur = word
                    break
                else:
                    lines.append(word[:W])
                    word = word[W:]
                    # continue loop with remaining word
            else:
                if len(cur) + 1 + len(word) <= W:
                    cur = cur + " " + word
                    break
                else:
                    lines.append(cur)
                    cur = ""
                    # re-process word with empty cur
    if cur != "":
        lines.append(cur)
    return lines


def wrap_text(W, text):
    # Split text into lines
    raw_lines = text.split('\n')
    # Determine paragraphs: runs of lines containing at least one word
    paragraphs = []
    current_words = []
    for line in raw_lines:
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
        return ""

    out_lines = []
    for i, para in enumerate(paragraphs):
        if i > 0:
            out_lines.append("")
        out_lines.extend(wrap_paragraph(para, W))
    return "\n".join(out_lines) + "\n"


def selftest():
    # Rule: width parsing
    assert parse_width("1") == 1
    assert parse_width("200") == 200
    assert parse_width("0") is None
    assert parse_width("201") is None
    assert parse_width("01") is None
    assert parse_width("-5") is None
    assert parse_width("+5") is None
    assert parse_width("abc") is None
    assert parse_width("") is None
    assert parse_width("10 ") is None

    # Rule: greedy wrap simple
    assert wrap_paragraph(["the", "quick", "brown", "fox", "jumps", "over", "the", "lazy", "dog"], 10) == [
        "the quick", "brown fox", "jumps over", "the lazy", "dog"
    ]

    # Rule: word longer than W cut into pieces
    assert wrap_paragraph(["abcdefghijklm"], 5) == ["abcde", "fghij", "klm"]

    # Rule: long word starts new line unless current line empty
    assert wrap_paragraph(["ab", "cdefghij"], 5) == ["ab", "cdefg", "hij"]

    # Rule: after long word remainder, later words may follow
    assert wrap_paragraph(["abcdefgh", "xy"], 5) == ["abcde", "fgh xy"]

    # Rule: no words -> empty output
    assert wrap_text(10, "") == ""
    assert wrap_text(10, "   \n  \n") == ""

    # Rule: paragraphs separated by exactly one empty line
    text = "the quick brown fox jumps over the lazy dog\n\nsecond paragraph"
    expected = "the quick\nbrown fox\njumps over\nthe lazy\ndog\n\nsecond\nparagraph\n"
    assert wrap_text(10, text) == expected

    # Rule: multiple blank lines between paragraphs collapse to one
    text2 = "a b\n\n\n\nc d"
    assert wrap_text(10, text2) == "a b\n\nc d\n"

    # Rule: leading/trailing blank lines ignored
    text3 = "\n\na b\n\n"
    assert wrap_text(10, text3) == "a b\n"

    # Rule: word exactly W fits
    assert wrap_paragraph(["abcde", "fghij"], 5) == ["abcde", "fghij"]

    # Rule: single word longer than W, exactly multiple
    assert wrap_paragraph(["abcdefghij"], 5) == ["abcde", "fghij"]

    # Rule: width 1
    assert wrap_paragraph(["ab", "c"], 1) == ["a", "b", "c"]


def main():
    data = sys.stdin.read()
    # First line is width
    if '\n' in data:
        first_line, rest = data.split('\n', 1)
    else:
        first_line, rest = data, ""

    W = parse_width(first_line)
    if W is None:
        sys.stdout.write("ERR\n")
        return

    result = wrap_text(W, rest)
    sys.stdout.write(result)


if __name__ == "__main__":
    main()
