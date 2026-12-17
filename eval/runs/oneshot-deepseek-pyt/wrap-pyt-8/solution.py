import sys


def wrap_text(width, text):
    # Split into lines, determine paragraphs.
    lines = text.split("\n")
    words = []
    paragraphs = []
    current = []
    for line in lines:
        line_words = line.split()
        if line_words:
            current.extend(line_words)
        else:
            if current:
                paragraphs.append(current)
                current = []
    if current:
        paragraphs.append(current)

    if not paragraphs:
        return ""

    out_lines = []
    for p_idx, para in enumerate(paragraphs):
        if p_idx > 0:
            out_lines.append("")
        cur_line = ""
        for word in para:
            if len(word) > width:
                # Long word: must start a new line.
                if cur_line:
                    out_lines.append(cur_line)
                    cur_line = ""
                # Cut into pieces of exactly width.
                i = 0
                while i + width <= len(word):
                    out_lines.append(word[i:i + width])
                    i += width
                rem = word[i:]
                cur_line = rem  # remainder (may be empty)
            else:
                if not cur_line:
                    cur_line = word
                elif len(cur_line) + 1 + len(word) <= width:
                    cur_line = cur_line + " " + word
                else:
                    out_lines.append(cur_line)
                    cur_line = word
        if cur_line:
            out_lines.append(cur_line)

    return "\n".join(out_lines) + "\n" if out_lines else ""


def parse_width(s):
    # Valid: decimal integer 1..200, no sign, no leading zero.
    if not s:
        return None
    if not s.isdigit():
        return None
    if len(s) > 1 and s[0] == "0":
        return None
    try:
        v = int(s)
    except ValueError:
        return None
    if v < 1 or v > 200:
        return None
    return v


def process(data):
    # First line is width.
    if "\n" in data:
        first, rest = data.split("\n", 1)
    else:
        first, rest = data, ""
    # Strip possible trailing \r on first line
    if first.endswith("\r"):
        first = first[:-1]
    w = parse_width(first)
    if w is None:
        return "ERR\n"
    return wrap_text(w, rest)


def selftest():
    # Rule: width validation
    assert parse_width("1") == 1
    assert parse_width("200") == 200
    assert parse_width("0") is None
    assert parse_width("201") is None
    assert parse_width("01") is None
    assert parse_width("+5") is None
    assert parse_width("-5") is None
    assert parse_width("") is None
    assert parse_width("abc") is None
    assert parse_width("1a") is None

    # Rule: basic greedy wrap
    assert wrap_text(10, "the quick brown fox jumps over the lazy dog") == (
        "the quick\nbrown fox\njumps over\nthe lazy\ndog\n"
    )

    # Rule: paragraphs separated by empty line, exactly one blank line
    assert wrap_text(10, "a b\n\n\nc d") == "a b\n\nc d\n"

    # Rule: no words -> nothing
    assert wrap_text(5, "") == ""
    assert wrap_text(5, "   \n  \n") == ""

    # Rule: long word cut into pieces of exactly W
    assert wrap_text(3, "abcdefg") == "abc\ndef\ng\n"
    assert wrap_text(3, "abcdef") == "abc\ndef\n"

    # Rule: long word starts a new line unless current line empty
    assert wrap_text(5, "ab abcdefg") == "ab\nabcde\nfg\n"
    assert wrap_text(5, "abcde abcdefg") == "abcde\nabcde\nfg\n"

    # Rule: remainder begins next line, later words may follow
    assert wrap_text(3, "abcdefg hi") == "abc\ndef\ng\nhi\n"
    assert wrap_text(3, "abcdefg hi j") == "abc\ndef\ng\nhi\nj\n"
    assert wrap_text(4, "abcdefgh hi") == "abcd\nefgh\nhi\n"

    # Rule: remainder can host following word if it fits
    assert wrap_text(4, "abcdefg hi") == "abcd\nefg\nhi\n"
    # remainder "efg" length 3, adding " hi" -> "efg hi" length 6 > 4, so no.

    # A case where remainder plus word fits:
    assert wrap_text(5, "abcdefg hi") == "abcde\nfg hi\n"

    # Rule: word exactly width fits on line
    assert wrap_text(5, "abcde fghij") == "abcde\nfghij\n"
    assert wrap_text(5, "ab abcde") == "ab\nabcde\n"

    # Rule: space handling; multiple spaces between words collapse
    assert wrap_text(10, "a    b\t\tc") == "a b c\n"

    # Rule: leading/trailing spaces ignored
    assert wrap_text(10, "   a b   ") == "a b\n"

    # Rule: width 1
    assert wrap_text(1, "a b c") == "a\nb\nc\n"
    assert wrap_text(1, "abc") == "a\nb\nc\n"

    # Rule: process with invalid width
    assert process("0\nhello") == "ERR\n"
    assert process("abc\nhello") == "ERR\n"
    assert process("201\nhello") == "ERR\n"
    assert process("10\nhello world") == "hello\nworld\n"

    # Multiple paragraphs with long words
    assert wrap_text(3, "abcdefg\n\nhi") == "abc\ndef\ng\n\nhi\n"

    # Empty input
    assert process("") == "ERR\n"


if __name__ == "__main__":
    data = sys.stdin.read()
    sys.stdout.write(process(data))
