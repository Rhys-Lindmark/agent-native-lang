import sys


def wrap_text(width, text):
    lines = text.split('\n')
    
    paragraphs = []
    current_words = []
    
    for line in lines:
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
    
    output_lines = []
    
    for p_idx, words in enumerate(paragraphs):
        if p_idx > 0:
            output_lines.append("")
        
        current_line = ""
        for word in words:
            if len(word) > width:
                if current_line:
                    output_lines.append(current_line)
                    current_line = ""
                pos = 0
                while pos + width <= len(word):
                    output_lines.append(word[pos:pos + width])
                    pos += width
                remainder = word[pos:]
                current_line = remainder
            else:
                if not current_line:
                    current_line = word
                elif len(current_line) + 1 + len(word) <= width:
                    current_line += " " + word
                else:
                    output_lines.append(current_line)
                    current_line = word
        if current_line:
            output_lines.append(current_line)
    
    if not output_lines:
        return ""
    return "\n".join(output_lines) + "\n"


def selftest():
    text = "the quick brown fox jumps over the lazy dog\n\nsecond paragraph\n"
    expected = "the quick\nbrown fox\njumps over\nthe lazy\ndog\n\nsecond\nparagraph\n"
    assert wrap_text(10, text) == expected

    assert wrap_text(5, "") == ""
    assert wrap_text(5, "\n\n   \n") == ""
    assert wrap_text(5, "   \n  \n") == ""

    assert wrap_text(10, "hello\n") == "hello\n"

    assert wrap_text(3, "abcdefg\n") == "abc\ndef\ng\n"
    assert wrap_text(3, "abcdef\n") == "abc\ndef\n"

    assert wrap_text(3, "a abcdef\n") == "a\nabc\ndef\n"

    assert wrap_text(3, "abcdef g\n") == "abc\ndef\ng\n"
    # "abcdefg" -> abc, def, remainder "g"; then "hi" -> 1+1+2=4>3, flush "g", line "hi"
    assert wrap_text(3, "abcdefg hi\n") == "abc\ndef\ng\nhi\n"

    # "abcdefgh" W=5 -> abcde, remainder "fgh"; "hi" -> 3+1+2=6>5, flush, line "hi"
    assert wrap_text(5, "abcdefgh hi\n") == "abcde\nfgh\nhi\n"
    # "abcdefg" W=5 -> abcde, remainder "fg"; "hi" -> 2+1+2=5<=5, "fg hi"
    assert wrap_text(5, "abcdefg hi\n") == "abcde\nfg hi\n"

    assert wrap_text(5, "aa bb cc dd\n") == "aa bb\ncc dd\n"
    assert wrap_text(5, "aa bb ccc\n") == "aa bb\nccc\n"
    assert wrap_text(5, "aaaaa b\n") == "aaaaa\nb\n"
    assert wrap_text(5, "aaaa b\n") == "aaaa\nb\n"
    assert wrap_text(5, "aaaa bbbb\n") == "aaaa\nbbbb\n"
    assert wrap_text(5, "aaaa bbbb c\n") == "aaaa\nbbbb\nc\n"

    assert wrap_text(5, "abcde f\n") == "abcde\nf\n"

    assert wrap_text(5, "a b\n\n\nc d\n") == "a b\n\nc d\n"

    assert wrap_text(10, "a    b\n") == "a b\n"

    assert wrap_text(10, "  hello  world  \n") == "hello\nworld\n"
    assert wrap_text(11, "  hello  world  \n") == "hello world\n"

    assert wrap_text(1, "ab cd\n") == "a\nb\nc\nd\n"
    assert wrap_text(1, "a b\n") == "a\nb\n"
    assert wrap_text(1, "abc\n") == "a\nb\nc\n"

    assert wrap_text(200, "hello world\n") == "hello world\n"

    assert wrap_text(3, "a\n\nabcdef\n") == "a\n\nabc\ndef\n"

    # "abcd" -> abc, remainder "d"; "efgh" -> flush "d", pieces "efg", remainder "h"
    assert wrap_text(3, "abcd efgh\n") == "abc\nd\nefg\nh\n"

    assert wrap_text(10, "     ") == ""
    assert wrap_text(10, "\n\n\n") == ""

    return True


def main():
    data = sys.stdin.read()
    if not data:
        return
    newline_idx = data.find('\n')
    if newline_idx == -1:
        first_line = data
        rest = ""
    else:
        first_line = data[:newline_idx]
        rest = data[newline_idx + 1:]
    
    valid = True
    if not first_line:
        valid = False
    else:
        for ch in first_line:
            if ch < '0' or ch > '9':
                valid = False
                break
        if valid:
            if len(first_line) > 1 and first_line[0] == '0':
                valid = False
            else:
                w = int(first_line)
                if w < 1 or w > 200:
                    valid = False
    
    if not valid:
        sys.stdout.write("ERR\n")
        return
    
    width = int(first_line)
    result = wrap_text(width, rest)
    sys.stdout.write(result)


if __name__ == "__main__":
    main()
