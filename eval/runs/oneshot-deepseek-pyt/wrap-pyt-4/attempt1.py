import sys


def parse_width(s):
    """Return int width if s is a valid width string, else None."""
    if not s or not s.isdigit():
        return None
    if len(s) > 1 and s[0] == '0':
        return None
    w = int(s)
    if w < 1 or w > 200:
        return None
    return w


def split_paragraphs(text):
    """Split text into paragraphs; each paragraph is a list of words."""
    paragraphs = []
    current = []
    for line in text.split('\n'):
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


def wrap_paragraph(words, width):
    """Greedily wrap a list of words to width. Return list of output lines."""
    lines = []
    cur = ""

    def emit(line):
        lines.append(line)

    for word in words:
        if cur == "":
            if len(word) <= width:
                cur = word
            else:
                # cut long word into pieces
                i = 0
                while len(word) - i > width:
                    emit(word[i:i + width])
                    i += width
                cur = word[i:]
        else:
            if len(cur) + 1 + len(word) <= width:
                cur = cur + " " + word
            else:
                emit(cur)
                if len(word) <= width:
                    cur = word
                else:
                    i = 0
                    while len(word) - i > width:
                        emit(word[i:i + width])
                        i += width
                    cur = word[i:]
    if cur != "":
        emit(cur)
    return lines


def wrap_text(width, text):
    """Return full output string (or '' if no words)."""
    paragraphs = split_paragraphs(text)
    if not paragraphs:
        return ""
    blocks = []
    for para in paragraphs:
        blocks.append("\n".join(wrap_paragraph(para, width)))
    return "\n\n".join(blocks) + "\n"


def selftest():
    # Rule: valid width parsing
    assert parse_width("1") == 1
    assert parse_width("10") == 10
    assert parse_width("200") == 200
    assert parse_width("0") is None
    assert parse_width("201") is None
    assert parse_width("01") is None
    assert parse_width("") is None
    assert parse_width("+5") is None
    assert parse_width("-5") is None
    assert parse_width("abc") is None
    assert parse_width("1a") is None

    # Rule: no words -> nothing
    assert wrap_text(10, "") == ""
    assert wrap_text(10, "   \n  \n") == ""

    # Rule: greedy wrap
    assert wrap_text(10, "the quick brown fox jumps over the lazy dog") == (
        "the quick\nbrown fox\njumps over\nthe lazy\ndog\n"
    )

    # Rule: paragraphs separated by empty lines -> one empty line between
    text = "a\n\n\nb"
    assert wrap_text(10, text) == "a\n\nb\n"

    # Rule: paragraph = run of lines with words
    text = "a b\nc d\n\n\ne f"
    assert wrap_text(10, text) == "a b c d\n\ne f\n"

    # Rule: word longer than width cut into pieces
    assert wrap_text(3, "abcdefg") == "abc\ndef\ng\n"
    assert wrap_text(3, "abcdef") == "abc\ndef\n"

    # Rule: long word after a current line starts new line first
    assert wrap_text(3, "ab abcdefg") == "ab\nabc\ndef\ng\n"

    # Rule: remainder begins next line, later words may follow
    assert wrap_text(3, "abcdefg hi") == "abc\ndef\ng\nhi\n"
    assert wrap_text(4, "abcdefghij kl") == "abcd\nefgh\nij\nkl\n"
    assert wrap_text(4, "abcdefghij klm") == "abcd\nefgh\nij\nklm\n"

    # Rule: word exactly width
    assert wrap_text(3, "abc") == "abc\n"
    assert wrap_text(3, "ab abc") == "ab\nabc\n"

    # Rule: single space joining
    assert wrap_text(5, "a b c") == "a b c\n"
    assert wrap_text(4, "a b c") == "a b\nc\n"

    # Rule: empty lines within paragraph ignored
    assert wrap_text(10, "a\n\nb") == "a\n\nb\n"

    # Rule: every printed line ends with newline
    out = wrap_text(10, "a b")
    assert out.endswith("\n")

    # Rule: single paragraph no trailing empty line
    assert wrap_text(10, "a") == "a\n"

    # Rule: width 1
    assert wrap_text(1, "a b") == "a\nb\n"
    assert wrap_text(1, "abc") == "a\nb\nc\n"

    # Rule: long word begins when current line empty
    assert wrap_text(2, "abcdef") == "ab\ncd\nef\n"


def main():
    data = sys.stdin.read()
    if not data:
        return
    # First line is width; rest is text
    nl = data.find('\n')
    if nl == -1:
        first = data
        rest = ""
    else:
        first = data[:nl]
        rest = data[nl + 1:]
    # strip possible trailing \r
    if first.endswith('\r'):
        first = first[:-1]
    width = parse_width(first)
    if width is None:
        sys.stdout.write("ERR\n")
        return
    out = wrap_text(width, rest)
    sys.stdout.write(out)


if __name__ == "__main__":
    main()
