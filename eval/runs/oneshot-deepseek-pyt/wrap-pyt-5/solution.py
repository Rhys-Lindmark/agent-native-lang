import sys


def wrap_paragraph(words, width):
    """Greedily wrap a list of words into lines of at most `width` chars."""
    lines = []
    cur = ""
    for word in words:
        if len(word) <= width:
            if cur == "":
                cur = word
            elif len(cur) + 1 + len(word) <= width:
                cur = cur + " " + word
            else:
                lines.append(cur)
                cur = word
        else:
            if cur != "":
                lines.append(cur)
                cur = ""
            i = 0
            n = len(word)
            while n - i > width:
                lines.append(word[i:i + width])
                i += width
            cur = word[i:]
    if cur != "":
        lines.append(cur)
    return lines


def parse_width(first_line):
    """Validate the width line. Return int or None on error."""
    s = first_line
    if s.endswith("\n"):
        s = s[:-1]
    if s.endswith("\r"):
        s = s[:-1]
    if len(s) == 0:
        return None
    if not s.isdigit():
        return None
    if s[0] == "0":
        return None
    w = int(s)
    if w < 1 or w > 200:
        return None
    return w


def split_words(line):
    """Split a line into words: maximal runs of chars other than space."""
    return [w for w in line.split(" ") if w != ""]


def split_paragraphs(text):
    """Split text into paragraphs (lists of words)."""
    paragraphs = []
    current = []
    for line in text.split("\n"):
        words = split_words(line)
        if words:
            current.extend(words)
        else:
            if current:
                paragraphs.append(current)
                current = []
    if current:
        paragraphs.append(current)
    return paragraphs


def wrap_text(width, text):
    """Full pipeline: wrap text at width, return output string."""
    paragraphs = split_paragraphs(text)
    out_lines = []
    for idx, para in enumerate(paragraphs):
        if idx > 0:
            out_lines.append("")
        out_lines.extend(wrap_paragraph(para, width))
    if not out_lines:
        return ""
    return "\n".join(out_lines) + "\n"


def run(data):
    """Process raw input string, return raw output string."""
    nl = data.find("\n")
    if nl == -1:
        first_line = data
        rest = ""
    else:
        first_line = data[:nl]
        rest = data[nl + 1:]
    width = parse_width(first_line)
    if width is None:
        return "ERR\n"
    return wrap_text(width, rest)


def selftest():
    assert parse_width("1") == 1
    assert parse_width("200") == 200
    assert parse_width("0") is None
    assert parse_width("201") is None
    assert parse_width("01") is None
    assert parse_width("+5") is None
    assert parse_width("-5") is None
    assert parse_width("abc") is None
    assert parse_width("") is None
    assert parse_width("10\n") == 10

    assert run("0\nhello world\n") == "ERR\n"
    assert run("abc\nhello\n") == "ERR\n"
    assert run("201\nhello\n") == "ERR\n"

    assert run("10\n\n   \n\t\n") == ""
    assert run("10\n") == ""

    assert wrap_text(10, "the quick brown fox jumps over the lazy dog") == (
        "the quick\nbrown fox\njumps over\nthe lazy\ndog\n"
    )

    assert wrap_text(10, "the quick brown fox jumps over the lazy dog\n\nsecond paragraph") == (
        "the quick\nbrown fox\njumps over\nthe lazy\ndog\n\nsecond\nparagraph\n"
    )
    assert wrap_text(10, "a b\n\n\n\nc d") == "a b\n\nc d\n"

    assert wrap_text(3, "abcdefg") == "abc\ndef\ng\n"
    assert wrap_text(3, "abcdef") == "abc\ndef\n"
    assert wrap_text(3, "a bcdefg") == "a\nbcd\nefg\n"
    assert wrap_text(5, "abcdefg hi") == "abcde\nfg hi\n"
    assert wrap_text(5, "abcde fg") == "abcde\nfg\n"
    assert wrap_text(2, "abcd") == "ab\ncd\n"

    res = wrap_text(7, "aa bb cc dd")
    for line in res.split("\n"):
        assert len(line) <= 7
    assert res == "aa bb\ncc dd\n"

    out = wrap_text(10, "hello world")
    assert out.endswith("\n")

    assert wrap_text(5, "aa  \n   \n bb") == "aa\n\nbb\n"

    # Tab is part of a word (not a separator).
    assert wrap_text(10, "a\tb c") == "a\tb c\n"
    # Tab-only line has a word (the tab), so it's not a paragraph break.
    assert wrap_text(10, "x\n\t\ny") == "x \t y\n"

    assert run("10 \nhello\n") == "ERR\n"
    assert run("05\nhello\n") == "ERR\n"


def main():
    data = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    sys.stdout.write(run(data))


if __name__ == "__main__":
    main()
