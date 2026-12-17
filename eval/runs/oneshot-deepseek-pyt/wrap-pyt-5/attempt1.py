import sys


def wrap_paragraph(words, width):
    """Greedily wrap a list of words into lines of at most `width` chars."""
    lines = []
    cur = ""  # current line being built (no trailing space)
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
            # Long word: must be cut into pieces of exactly `width`.
            if cur != "":
                lines.append(cur)
                cur = ""
            # Cut the long word into chunks of `width`.
            i = 0
            n = len(word)
            while n - i > width:
                lines.append(word[i:i + width])
                i += width
            # Remainder (< width) becomes the current line.
            cur = word[i:]
    if cur != "":
        lines.append(cur)
    return lines


def parse_width(first_line):
    """Validate the width line. Return int or None on error."""
    s = first_line
    # Strip trailing newline only (the whole first line is the width token).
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


def split_paragraphs(text):
    """Split text into paragraphs (lists of words)."""
    paragraphs = []
    current = []
    for line in text.split("\n"):
        words = line.split()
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
    # Split off the first line.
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
    # Rule: width valid range and format.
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

    # Rule: invalid width -> only ERR.
    assert run("0\nhello world\n") == "ERR\n"
    assert run("abc\nhello\n") == "ERR\n"
    assert run("201\nhello\n") == "ERR\n"

    # Rule: no words -> print nothing.
    assert run("10\n\n   \n\t\n") == ""
    assert run("10\n") == ""

    # Rule: greedy wrapping.
    assert wrap_text(10, "the quick brown fox jumps over the lazy dog") == (
        "the quick\nbrown fox\njumps over\nthe lazy\ndog\n"
    )

    # Rule: empty line between paragraphs, single empty line.
    assert wrap_text(10, "the quick brown fox jumps over the lazy dog\n\nsecond paragraph") == (
        "the quick\nbrown fox\njumps over\nthe lazy\ndog\n\nsecond\nparagraph\n"
    )
    # Multiple blank lines still produce exactly one empty line between.
    assert wrap_text(10, "a b\n\n\n\nc d") == "a b\n\nc d\n"

    # Rule: word longer than W is cut into pieces of exactly W.
    assert wrap_text(3, "abcdefg") == "abc\ndef\ng\n"
    assert wrap_text(3, "abcdef") == "abc\ndef\n"
    # Long word after words on current line: current line flushed first.
    assert wrap_text(3, "a bcdefg") == "a\nbcd\nefg\n"
    # Remainder begins next line; later words may follow it.
    assert wrap_text(5, "abcdefg hi") == "abcde\nfg hi\n"
    # A word exactly W stays whole.
    assert wrap_text(5, "abcde fg") == "abcde\nfg\n"
    # Word longer than W when current line is empty.
    assert wrap_text(2, "abcd") == "ab\ncd\n"

    # Rule: single space joins words; line length <= W.
    res = wrap_text(7, "aa bb cc dd")
    for line in res.split("\n"):
        assert len(line) <= 7
    assert res == "aa bb\ncc dd\n"

    # Rule: every printed line ends with newline (when output non-empty).
    out = wrap_text(10, "hello world")
    assert out.endswith("\n")

    # Rule: paragraphs separated by lines with no words (spaces only).
    assert wrap_text(5, "aa  \n   \n bb") == "aa\n\nbb\n"

    # Rule: tabs/other whitespace? Words are maximal runs of non-space, non-newline.
    # So tabs are part of words.
    assert wrap_text(10, "a\tb c") == "a\tb c\n"

    # Rule: width line with trailing spaces is invalid (not pure digits).
    assert run("10 \nhello\n") == "ERR\n"

    # Rule: leading zero invalid.
    assert run("05\nhello\n") == "ERR\n"


def main():
    data = sys.stdin.buffer.read().decode("utf-8", "surrogateescape")
    sys.stdout.write(run(data))


if __name__ == "__main__":
    main()
