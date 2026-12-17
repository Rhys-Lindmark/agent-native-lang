import sys
import re
from collections import Counter


def extract_words(text):
    """Return a list of words: maximal runs of [a-z0-9] after lowercasing A-Z."""
    text = text.lower()
    return re.findall(r'[a-z0-9]+', text)


def top_k_words(k, text):
    """Return list of (word, count) for the k most frequent words."""
    words = extract_words(text)
    counts = Counter(words)
    # sort by count descending, then word ascending
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return items[:k]


def format_output(k, text):
    result = top_k_words(k, text)
    return ''.join(f"{w} {c}\n" for w, c in result)


def selftest():
    # Rule: k can be 0 -> print nothing
    assert format_output(0, "the cat the") == ""

    # Rule: k larger than distinct words -> print all
    assert format_output(10, "a b a") == "a 2\nb 1\n"

    # Rule: empty text -> nothing
    assert format_output(5, "") == ""

    # Rule: A-Z converted to lowercase
    assert format_output(5, "The THE the") == "the 3\n"

    # Rule: apostrophes separate words
    assert format_output(5, "don't") == "don 1\nt 1\n"

    # Rule: non-ASCII letters separate words
    assert format_output(5, "café") == "caf 1\n"

    # Rule: digits are word chars
    assert format_output(5, "abc123 123") == "123 2\nabc123 1\n"

    # Rule: punctuation separates
    assert format_output(5, "a.b,c") == "a 1\nb 1\nc 1\n"

    # Rule: ties broken by ascending byte order
    assert format_output(5, "b a c a b c") == "a 2\nb 2\nc 2\n"

    # Rule: tie break with different counts
    assert format_output(5, "z z y y x") == "y 2\nz 2\nx 1\n"

    # Rule: k limits output
    assert format_output(1, "a a b b c") == "a 2\n"

    # Rule: example
    assert format_output(2, "the cat and the hat\nThe end") == "the 3\nand 1\n"

    # Rule: maximal runs - underscores separate
    assert format_output(5, "a_b") == "a 1\nb 1\n"

    # Rule: uppercase digits unaffected
    assert format_output(5, "A1B2") == "a1b2 1\n"


if __name__ == "__main__":
    data = sys.stdin.read()
    # First line is k
    if data == "":
        pass
    else:
        lines = data.split("\n", 1)
        k_line = lines[0].strip()
        k = int(k_line) if k_line != "" else 0
        text = lines[1] if len(lines) > 1 else ""
        sys.stdout.write(format_output(k, text))
