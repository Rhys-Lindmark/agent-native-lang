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

    output = []
    for pi, words in enumerate(paragraphs):
        if pi > 0:
            output.append('')
        out_lines = []
        cur = ''
        for word in words:
            if len(word) > width:
                if cur:
                    out_lines.append(cur)
                    cur = ''
                i = 0
                while i + width < len(word):
                    out_lines.append(word[i:i+width])
                    i += width
                cur = word[i:]
            else:
                if not cur:
                    cur = word
                elif len(cur) + 1 + len(word) <= width:
                    cur = cur + ' ' + word
                else:
                    out_lines.append(cur)
                    cur = word
        if cur:
            out_lines.append(cur)
        output.extend(out_lines)
    return output


def selftest():
    # Rule: width valid
    assert wrap_text(10, "the quick brown fox jumps over the lazy dog\n\nsecond paragraph") == [
        "the quick", "brown fox", "jumps over", "the lazy", "dog", "", "second", "paragraph"
    ]
    # Rule: long word cut into pieces of exactly W
    assert wrap_text(3, "abcdefg") == ["abc", "def", "g"]
    # Rule: long word starts new line unless current line empty
    assert wrap_text(5, "ab abcdefg") == ["ab", "abcde", "fg"]
    # Rule: remainder begins next line, later words may follow
    assert wrap_text(5, "abcdefg hi") == ["abcde", "fg hi"]
    # Rule: single space between words
    assert wrap_text(20, "a  b   c") == ["a b c"]
    # Rule: no words -> nothing
    assert wrap_text(5, "   \n  \n") == []
    # Rule: multiple blank lines between paragraphs -> one empty line
    assert wrap_text(20, "a\n\n\n\nb") == ["a", "", "b"]
    # Rule: word exactly W fits
    assert wrap_text(3, "abc") == ["abc"]
    # Rule: word exactly W+1
    assert wrap_text(3, "abcd") == ["abc", "d"]
    # Rule: width 1
    assert wrap_text(1, "ab cd") == ["a", "b", "c", "d"]
    # Rule: leading blank lines ignored
    assert wrap_text(5, "\n\nhello") == ["hello"]
    # Rule: trailing blank lines ignored
    assert wrap_text(5, "hello\n\n") == ["hello"]
    # Rule: multiple words fit exactly
    assert wrap_text(7, "aa bb cc") == ["aa bb", "cc"]
    # Rule: current line + space + word exactly W
    assert wrap_text(5, "ab cde") == ["ab", "cde"]
    # Rule: current line + space + word = W fits
    assert wrap_text(6, "ab cde") == ["ab cde"]


def main():
    data = sys.stdin.read()
    if not data:
        return
    nl = data.find('\n')
    if nl == -1:
        first = data
        rest = ''
    else:
        first = data[:nl]
        rest = data[nl+1:]

    if not (first.isdigit() and first == first.lstrip('0') or first == '0'):
        pass
    # Validate width: decimal integer 1..200, no sign, no leading zero
    valid = False
    if first and first.isdigit():
        if first == '0':
            valid = False
        elif first[0] != '0':
            w = int(first)
            if 1 <= w <= 200:
                valid = True
    if not valid:
        sys.stdout.write("ERR\n")
        return

    width = int(first)
    result = wrap_text(width, rest)
    out = '\n'.join(result)
    if result:
        out += '\n'
    sys.stdout.write(out)


if __name__ == "__main__":
    main()
