import sys
import re
from collections import Counter


def extract_words(text: str) -> list[str]:
    """Return words: maximal runs of [a-z0-9] after lowercasing ASCII A-Z."""
    # Convert ASCII uppercase to lowercase; leave everything else unchanged.
    lowered = []
    for ch in text:
        if 'A' <= ch <= 'Z':
            lowered.append(chr(ord(ch) + 32))
        else:
            lowered.append(ch)
    s = ''.join(lowered)
    # A word is a maximal run of [a-z0-9].
    return re.findall(r'[a-z0-9]+', s)


def top_k_words(text: str, k: int) -> list[tuple[str, int]]:
    """Return up to k (word, count) pairs sorted by count desc, word asc."""
    if k <= 0:
        return []
    words = extract_words(text)
    counts = Counter(words)
    # Sort by count descending, then word ascending (byte order for ASCII).
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return items[:k]


def format_output(pairs: list[tuple[str, int]]) -> str:
    return ''.join(f"{w} {c}\n" for w, c in pairs)


def selftest() -> None:
    # Rule: k=0 prints nothing.
    assert top_k_words("hello world", 0) == []
    assert format_output(top_k_words("hello world", 0)) == ""

    # Rule: negative k behaves like 0 (defensive; spec says 0<=k).
    assert top_k_words("hello world", -5) == []

    # Rule: words are maximal runs of [a-z0-9].
    assert extract_words("abc123") == ["abc123"]
    assert extract_words("a1b2") == ["a1b2"]
    assert extract_words("a1b2!c3") == ["a1b2", "c3"]

    # Rule: ASCII letters A-Z converted to lowercase.
    assert extract_words("The CAT") == ["the", "cat"]
    assert extract_words("HeLLo") == ["hello"]

    # Rule: non-alphanumeric chars (including apostrophes) separate words.
    assert extract_words("don't") == ["don", "t"]
    assert extract_words("hello,world") == ["hello", "world"]
    assert extract_words("a.b.c") == ["a", "b", "c"]

    # Rule: non-ASCII letters separate words (not part of [a-z0-9]).
    assert extract_words("café") == ["caf"]
    assert extract_words("naïve") == ["na", "ve"]

    # Rule: empty text -> no words.
    assert extract_words("") == []
    assert top_k_words("", 5) == []

    # Rule: only separators -> no words.
    assert extract_words("!!! ... ???") == []
    assert top_k_words("!!!", 5) == []

    # Rule: ties broken by word ascending byte order.
    pairs = top_k_words("b a c", 3)
    assert pairs == [("a", 1), ("b", 1), ("c", 1)]

    # Rule: count descending.
    pairs = top_k_words("a a b", 2)
    assert pairs == [("a", 2), ("b", 1)]

    # Rule: fewer than k distinct words -> print them all.
    pairs = top_k_words("a b", 10)
    assert pairs == [("a", 1), ("b", 1)]
    assert len(pairs) == 2

    # Rule: k larger than distinct words returns all.
    assert top_k_words("x x y", 1000) == [("x", 2), ("y", 1)]

    # Rule: example from task.
    text = "the cat and the hat\nThe end\n"
    assert top_k_words(text, 2) == [("the", 3), ("and", 1)]
    assert format_output(top_k_words(text, 2)) == "the 3\nand 1\n"

    # Rule: digits are word characters.
    assert top_k_words("1 1 a", 2) == [("1", 2), ("a", 1)]

    # Rule: mixed case merges counts.
    assert top_k_words("The the THE tHe", 1) == [("the", 4)]

    # Rule: output format "word count" one per line.
    out = format_output([("the", 3), ("and", 1)])
    assert out == "the 3\nand 1\n"

    # Rule: k=1 returns single top word.
    assert top_k_words("a b b c c c", 1) == [("c", 3)]


def main() -> None:
    data = sys.stdin.read()
    # First line is k; the rest is text.
    newline = data.find('\n')
    if newline == -1:
        first_line = data
        text = ""
    else:
        first_line = data[:newline]
        text = data[newline + 1:]
    first_line = first_line.strip()
    try:
        k = int(first_line) if first_line != "" else 0
    except ValueError:
        k = 0
    pairs = top_k_words(text, k)
    sys.stdout.write(format_output(pairs))


if __name__ == "__main__":
    main()
