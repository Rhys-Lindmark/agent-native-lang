import sys


def wrap_text(width, text):
    # Split text into lines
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
        cur_line = ""
        for word in words:
            if len(word) > width:
                # Long word handling
                if cur_line:
                    output_lines.append(cur_line)
                    cur_line = ""
                # Cut into pieces
                pos = 0
                while len(word) - pos > width:
                    output_lines.append(word[pos:pos+width])
                    pos += width
                remainder = word[pos:]
                cur_line = remainder
            else:
                if not cur_line:
                    cur_line = word
                elif len(cur_line) + 1 + len(word) <= width:
                    cur_line += " " + word
                else:
                    output_lines.append(cur_line)
                    cur_line = word
        if cur_line:
            output_lines.append(cur_line)

    if not output_lines:
        return ""
    return "\n".join(output_lines) + "\n"


def selftest():
    # Rule: width valid range 1..200, no sign, no leading zero
    # (validation done in main; here we test wrap logic)

    # Basic greedy wrap
    assert wrap_text(10, "the quick brown fox") == "the quick\nbrown fox\n"

    # Paragraph separation: exactly one empty line
    assert wrap_text(10, "a b\n\n\nc d") == "a b\n\nc d\n"

    # No words -> print nothing
    assert wrap_text(5, "") == ""
    assert wrap_text(5, "   \n  \n") == ""

    # Word longer than W: cut into pieces of exactly W, remainder begins next line
    assert wrap_text(3, "abcdefgh") == "abc\ndef\ngh\n"

    # Long word after existing line: new line started
    assert wrap_text(3, "a bcdef") == "a\nbcd\nef\n"

    # Long word where remainder can take following words
    assert wrap_text(3, "abcdefg hi") == "abc\ndef\nghi\n"  # wait check
    # Actually: "abcdefg" -> abc, def, then remainder "g". Then "hi": g + " " + hi = "g hi" len 4 > 3, so new line "hi"
    assert wrap_text(3, "abcdefg hi") == "abc\ndef\ng\nhi\n"

    # Remainder + next word fits
    assert wrap_text(4, "abcdefg hi") == "abcd\nefg\nhi\n"  # "efg" + " hi" = "efg hi" len 6 > 4, new line
    assert wrap_text(4, "abcdefg h") == "abcd\nefg h\n"  # "efg h" len 5 > 4? no, 5>4 -> new line
    # Let me recompute: "efg" + " " + "h" = "efg h" length 5 > 4, so new line
    assert wrap_text(4, "abcdefg h") == "abcd\nefg\nh\n"
    # Test remainder + word fits: width 4, "abcdefg" -> abcd, efg; then "x" -> "efg x" len 5 > 4 no.
    # width 5: "abcdefg" -> abcde, fg; then "x" -> "fg x" len 4 <= 5 yes
    assert wrap_text(5, "abcdefg x") == "abcde\nfg x\n"

    # Exact fit
    assert wrap_text(5, "abc de") == "abc de\n"  # len 6? "abc de" = 6 > 5 -> separate
    assert wrap_text(5, "abc de") == "abc\nde\n"
    assert wrap_text(6, "abc de") == "abc de\n"

    # Single word fits
    assert wrap_text(5, "abc") == "abc\n"

    # Word exactly W
    assert wrap_text(3, "abc") == "abc\n"
    assert wrap_text(3, "abc d") == "abc\nd\n"

    # Word longer than W exactly multiple
    assert wrap_text(2, "abcd") == "ab\ncd\n"
    assert wrap_text(2, "abcde") == "ab\ncd\ne\n"

    # Multiple paragraphs with long words
    assert wrap_text(3, "abcdef\n\nghijkl") == "abc\ndef\n\nghi\njkl\n"

    # Leading/trailing spaces in lines
    assert wrap_text(5, "  a   b  ") == "a b\n"
    assert wrap_text(5, "  a   b  \n\n  c  ") == "a b\n\nc\n"

    # Width 1
    assert wrap_text(1, "a b c") == "a\nb\nc\n"
    assert wrap_text(1, "ab") == "a\nb\n"

    # Width 200, long line
    long_text = " ".join(["word"] * 100)
    result = wrap_text(200, long_text)
    for line in result.split('\n'):
        if line:
            assert len(line) <= 200

    print("selftest passed")


def main():
    data = sys.stdin.read()
    if not data:
        return
    # First line is width
    nl = data.find('\n')
    if nl == -1:
        first_line = data
        rest = ""
    else:
        first_line = data[:nl]
        rest = data[nl+1:]

    # Validate width: decimal integer 1..200, no sign, no leading zero
    if not first_line.isdigit():
        print("ERR")
        return
    if len(first_line) > 1 and first_line[0] == '0':
        print("ERR")
        return
    w = int(first_line)
    if w < 1 or w > 200:
        print("ERR")
        return

    result = wrap_text(w, rest)
    sys.stdout.write(result)


if __name__ == "__main__":
    main()
