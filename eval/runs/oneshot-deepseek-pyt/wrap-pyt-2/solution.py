import sys


def wrap_text(width, text):
    lines = text.split('\n')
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
                if cur != "":
                    output_lines.append(cur)
                    cur = ""
                while len(word) > width:
                    output_lines.append(word[:width])
                    word = word[width:]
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
    assert wrap_text(10, "the quick brown fox jumps over the lazy dog\n\nsecond paragraph\n") == \
        "the quick\nbrown fox\njumps over\nthe lazy\ndog\n\nsecond\nparagraph\n"

    assert wrap_text(1, "a b c\n") == "a\nb\nc\n"

    assert wrap_text(3, "abcdefg\n") == "abc\ndef\ng\n"

    assert wrap_text(3, "ab abcdef\n") == "ab\nabc\ndef\n"

    # remainder "g" then "hi": "g hi" is 4 > 3, new line
    assert wrap_text(3, "abcdefg hi\n") == "abc\ndef\ng\nhi\n"

    # remainder "d" then "hi": "d hi" is 4 > 3, new line
    assert wrap_text(3, "abcd hi\n") == "abc\nd\nhi\n"

    # remainder "e" then "f": "e f" is 3 <= 2? no, 3 > 2, new line
    assert wrap_text(2, "abcde f\n") == "ab\ncd\ne\nf\n"

    # remainder "e" then word that fits: width 3, "abcde f" -> "e f" = 3 <= 3
    assert wrap_text(3, "abcde f\n") == "abc\nde\nf\n"

    assert wrap_text(5, "") == ""
    assert wrap_text(5, "   \n\n  \n") == ""

    assert wrap_text(5, "a\n\n\n\nb\n") == "a\n\nb\n"

    assert wrap_text(20, "hello\nworld\n\nfoo bar\n") == "hello world\n\nfoo bar\n"

    assert wrap_text(5, "hello world\n") == "hello\nworld\n"

    assert wrap_text(5, "hi you\n") == "hi\nyou\n"

    assert wrap_text(5, "hi yo\n") == "hi yo\n"

    assert wrap_text(3, "abc\n") == "abc\n"

    assert wrap_text(2, "abcdef\n") == "ab\ncd\nef\n"

    assert wrap_text(5, "a\n") == "a\n"

    assert wrap_text(10, "a\n\n\n\nb\n\nc\n") == "a\n\nb\n\nc\n"

    long_word = "x" * 250
    res = wrap_text(200, long_word + "\n")
    parts = res.split("\n")
    assert parts[0] == "x" * 200
    assert parts[1] == "x" * 50
    assert parts[2] == ""

    assert wrap_text(1, "abc\n") == "a\nb\nc\n"

    assert wrap_text(5, "a\n   \nb\n") == "a\n\nb\n"


def main():
    data = sys.stdin.read()
    nl = data.find('\n')
    if nl == -1:
        first = data
        rest = ""
    else:
        first = data[:nl]
        rest = data[nl + 1:]

    valid = True
    if len(first) == 0:
        valid = False
    else:
        for ch in first:
            if ch < '0' or ch > '9':
                valid = False
                break
        if valid and len(first) > 1 and first[0] == '0':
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
