import sys
import re
from collections import Counter


def tokenize(text):
    """Return list of words: maximal runs of [a-z0-9] after lowercasing A-Z."""
    return re.findall(r'[a-z0-9]+', text.lower())


def top_k_words(k, text):
    """Return list of (word, count) for k most frequent words."""
    words = tokenize(text)
    counts = Counter(words)
    # sort by count descending, then word ascending (byte order; ASCII words)
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return items[:k]


def run(k, text):
    """Produce output string for given k and text."""
    if k <= 0:
        return ""
    result = top_k_words(k, text)
    return "\n".join(f"{w} {c}" for w, c in result)


def selftest():
    # Rule: k=0 prints nothing
    assert run(0, "hello world") == ""
    # Rule: empty text prints nothing
    assert run(5, "") == ""
    # Rule: example from task
    assert run(2, "the cat and the hat\nThe end") == "the 3\nand 1"
    # Rule: uppercase converted to lowercase
    assert run(1, "HELLO hello Hello") == "hello 3"
    # Rule: non-alnum separates words (apostrophe, punctuation, non-ASCII)
    assert tokenize("don't stop-me now!") == ["don", "t", "stop", "me", "now"]
    assert tokenize("café naïve") == ["caf", "na", "ve"]
    # Rule: digits are part of words
    assert tokenize("abc123 456") == ["abc123", "456"]
    # Rule: tie broken by ascending byte order
    assert run(5, "b a c") == "a 1\nb 1\nc 1"
    # Rule: fewer than k distinct words -> print all
    assert run(10, "x y") == "x 1\ny 1"
    # Rule: count descending
    assert run(3, "a a a b b c") == "a 3\nb 2\nc 1"
    # Rule: only alnum runs, e.g., underscores separate
    assert tokenize("a_b") == ["a", "b"]
    # Rule: k larger than distinct count
    assert run(1000, "only") == "only 1"
    # Rule: mixed case and punctuation
    assert run(2, "The, THE! the?") == "the 3"


def main():
    data = sys.stdin.read()
    # First line is k
    if data == "":
        return
    # split first line
    nl = data.find("\n")
    if nl == -1:
        first = data
        rest = ""
    else:
        first = data[:nl]
        rest = data[nl + 1:]
    first = first.strip()
    if first == "":
        k = 0
    else:
        k = int(first)
    out = run(k, rest)
    if out:
        sys.stdout.write(out + "\n")


if __name__ == "__main__":
    main()
