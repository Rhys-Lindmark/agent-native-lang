import sys

def parse_width(line):
    s = line.strip()
    if not s:
        return None
    if len(s) > 1 and s[0] == '0':
        return None
    if not s.isdigit():
        return None
    w = int(s)
    if w < 1 or w > 200:
        return None
    return w

def wrap_paragraph(words, W):
    lines = []
    cur = ""
    for word in words:
        if len(word) > W:
            if cur:
                lines.append(cur)
                cur = ""
            # cut into pieces of exactly W, remainder begins next line
            i = 0
            while len(word) - i > W:
                lines.append(word[i:i+W])
                i += W
            cur = word[i:]
        else:
            if not cur:
                cur = word
            elif len(cur) + 1 + len(word) <= W:
                cur = cur + " " + word
            else:
                lines.append(cur)
                cur = word
    if cur:
        lines.append(cur)
    return lines

def split_paragraphs(text):
    paragraphs = []
    cur = []
    for line in text.split('\n'):
        words = line.split()
        if words:
            cur.extend(words)
        else:
            if cur:
                paragraphs.append(cur)
                cur = []
    if cur:
        paragraphs.append(cur)
    return paragraphs

def wrap_text(W, text):
    paragraphs = split_paragraphs(text)
    out_lines = []
    for idx, para in enumerate(paragraphs):
        if idx > 0:
            out_lines.append("")
        out_lines.extend(wrap_paragraph(para, W))
    return out_lines

def selftest():
    # width parsing
    assert parse_width("10") == 10
    assert parse_width("1") == 1
    assert parse_width("200") == 200
    assert parse_width("0") is None
    assert parse_width("201") is None
    assert parse_width("-5") is None
    assert parse_width("+5") is None
    assert parse_width("05") is None
    assert parse_width("") is None
    assert parse_width("abc") is None
    assert parse_width("1 0") is None

    # basic wrapping
    assert wrap_text(10, "the quick brown fox jumps over the lazy dog") == [
        "the quick", "brown fox", "jumps over", "the lazy", "dog"]
    # word longer than W
    assert wrap_text(3, "abcdefg") == ["abc", "def", "g"]
    assert wrap_text(3, "a abcdefg b") == ["a", "abc", "def", "g b"]
    # long word at start
    assert wrap_text(3, "abcdefg x") == ["abc", "def", "g x"]
    # long word exactly multiple
    assert wrap_text(3, "abcdef") == ["abc", "def"]
    # paragraphs separated by blank lines
    assert wrap_text(10, "the quick brown fox jumps over the lazy dog\n\nsecond paragraph") == [
        "the quick", "brown fox", "jumps over", "the lazy", "dog",
        "", "second", "paragraph"]
    # multiple blank lines collapse
    assert wrap_text(5, "a\n\n\n\nb") == ["a", "", "b"]
    # no words
    assert wrap_text(5, "") == []
    assert wrap_text(5, "   \n  \n") == []
    # single word fits
    assert wrap_text(5, "hello") == ["hello"]
    # word exactly W
    assert wrap_text(5, "hello world") == ["hello", "world"]
    # long word followed by fitting word on remainder line
    assert wrap_text(5, "abcdefghij x") == ["abcde", "fghij", "x"]
    assert wrap_text(5, "abcdefg xy") == ["abcde", "fg xy"]
    # leading spaces ignored, words split on whitespace
    assert wrap_text(5, "  a   b  ") == ["a b"]

if __name__ == "__main__":
    data = sys.stdin.read()
    lines = data.split('\n')
    width_line = lines[0] if lines else ""
    W = parse_width(width_line)
    if W is None:
        sys.stdout.write("ERR\n")
    else:
        text = '\n'.join(lines[1:])
        out = wrap_text(W, text)
        if out:
            sys.stdout.write('\n'.join(out) + '\n')
