import sys


def wrap_text(width, text):
    # Split into lines, preserving paragraph structure
    lines = text.split('\n')
    
    # Build paragraphs: each paragraph is a list of words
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
                # Long word: flush current line if non-empty
                if current_line:
                    output_lines.append(current_line)
                    current_line = ""
                # Cut into pieces of exactly W
                pos = 0
                while pos + width <= len(word):
                    output_lines.append(word[pos:pos + width])
                    pos += width
                remainder = word[pos:]
                # remainder (if any, shorter than W) begins next line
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
    # Example from task
    text = "the quick brown fox jumps over the lazy dog\n\nsecond paragraph\n"
    expected = "the quick\nbrown fox\njumps over\nthe lazy\ndog\n\nsecond\nparagraph\n"
    assert wrap_text(10, text) == expected

    # No words -> empty output
    assert wrap_text(5, "") == ""
    assert wrap_text(5, "\n\n   \n") == ""
    assert wrap_text(5, "   \n  \n") == ""

    # Single word fits
    assert wrap_text(10, "hello\n") == "hello\n"

    # Single word longer than W: cut into pieces
    assert wrap_text(3, "abcdefg\n") == "abc\ndef\ng\n"

    # Long word exactly multiple of W
    assert wrap_text(3, "abcdef\n") == "abc\ndef\n"

    # Long word after short word: current line flushed first
    assert wrap_text(3, "a abcdef\n") == "a\nabc\ndef\n"

    # Remainder begins next line, later words may follow
    assert wrap_text(3, "abcdef g\n") == "abc\ndef\ng\n"
    assert wrap_text(3, "abcdefg hi\n") == "abc\ndef\nghi\n"
    # remainder 'g' (1 char), then 'hi' -> "g hi" fits in 3? "g hi" is 4 chars, no.
    # Let's re-check: 'g' then 'hi' -> len('g')+1+2 = 4 > 3, so new line
    assert wrap_text(3, "abcdefg hi\n") == "abc\ndef\ng\nhi\n"

    # Remainder + word fits
    assert wrap_text(5, "abcdefgh hi\n") == "abcde\nfgh\nhi\n"
    # remainder 'fgh' (3), 'hi' -> 3+1+2=6 > 5, new line
    assert wrap_text(5, "abcdefgh hi\n") == "abcde\nfgh\nhi\n"
    # Try remainder 2 chars + word
    assert wrap_text(5, "abcdefg hi\n") == "abcde\nfg hi\n"

    # Greedy wrapping with spaces
    assert wrap_text(5, "aa bb cc dd\n") == "aa bb\ncc dd\n"
    assert wrap_text(5, "aa bb ccc\n") == "aa bb\nccc\n"
    assert wrap_text(5, "aaaaa b\n") == "aaaaa\nb\n"
    assert wrap_text(5, "aaaa b\n") == "aaaa\nb\n"
    assert wrap_text(5, "aaaa bbbb\n") == "aaaa\nbbbb\n"
    assert wrap_text(5, "aaaa bbbb c\n") == "aaaa\nbbbb\nc\n"

    # Word exactly W
    assert wrap_text(5, "abcde f\n") == "abcde\nf\n"

    # Multiple paragraphs separated by blank lines
    assert wrap_text(5, "a b\n\n\nc d\n") == "a b\n\nc d\n"

    # Multiple spaces between words treated as single space
    assert wrap_text(10, "a    b\n") == "a b\n"

    # Leading/trailing spaces on lines
    assert wrap_text(10, "  hello  world  \n") == "hello\nworld\n"
    # Wait: "hello world" is 11 chars > 10, so wraps
    assert wrap_text(10, "  hello  world  \n") == "hello\nworld\n"
    assert wrap_text(11, "  hello  world  \n") == "hello world\n"

    # Width 1
    assert wrap_text(1, "ab cd\n") == "a\nb\nc\nd\n"
    assert wrap_text(1, "a b\n") == "a\nb\n"
    assert wrap_text(1, "abc\n") == "a\nb\nc\n"

    # Width large
    assert wrap_text(200, "hello world\n") == "hello world\n"

    # Long word at start of paragraph after blank separation
    assert wrap_text(3, "a\n\nabcdef\n") == "a\n\nabc\ndef\n"

    # Long word followed by more long words
    assert wrap_text(3, "abcd efgh\n") == "abc\nd\nabc\nef\ngh\n"
    # Let's trace: 'abcd' -> long, no current line, pieces 'abc', remainder 'd'
    # current_line='d'. 'efgh' -> long, current_line 'd' non-empty, flush 'd'.
    # pieces 'abc', remainder 'ef'. current_line='ef'. End: flush 'ef'.
    # Output: abc, d, abc, ef. Hmm but 'ef' then 'gh'? Wait 'efgh' is len 4, W=3.
    # pieces: pos=0: 'abc', pos=3. remainder = 'efgh'[3:] = 'h'? No: len 4, pos+3<=4 -> pos=0: 'efg'? 
    # Wait let me recompute: word='efgh', width=3. pos=0: 0+3<=4 -> output 'efg', pos=3. 3+3<=4? 6<=4 no. remainder='h'.
    # So output: abc, d (from abcd), then efg, remainder 'h'. Then flush 'h'.
    # Final: abc, d, efg, h
    assert wrap_text(3, "abcd efgh\n") == "abc\nd\nefg\nh\n"

    # Empty text with only spaces
    assert wrap_text(10, "     ") == ""

    # Text is only newlines
    assert wrap_text(10, "\n\n\n") == ""

    return True


def main():
    data = sys.stdin.read()
    if not data:
        return
    # First line is width
    newline_idx = data.find('\n')
    if newline_idx == -1:
        first_line = data
        rest = ""
    else:
        first_line = data[:newline_idx]
        rest = data[newline_idx + 1:]
    
    # Validate width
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
