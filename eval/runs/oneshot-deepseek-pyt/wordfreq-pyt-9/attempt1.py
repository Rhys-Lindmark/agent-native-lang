import sys
import re
from collections import Counter


def extract_words(text: str) -> list[str]:
    """Return the words in text: maximal runs of [a-z0-9] after lowercasing A-Z."""
    result = []
    current = []
    for ch in text:
        if 'A' <= ch <= 'Z':
            current.append(chr(ord(ch) + 32))
        elif ('a' <= ch <= 'z') or ('0' <= ch <= '9'):
            current.append(ch)
        else:
            if current:
                result.append(''.join(current))
                current = []
    if current:
        result.append(''.join(current))
    return result


def top_words(k: int, text: str) -> list[tuple[str, int]]:
    """Return up to k (word, count) pairs sorted by count desc, then word asc."""
    words = extract_words(text)
    counts = Counter(words)
    items = list(counts.items())
    items.sort(key=lambda wc: (-wc[1], wc[0]))
    return items[:max(0, k)]


def selftest() -> None:
    # Rule: k = 0 prints nothing.
    assert top_words(0, "the cat the") == []
    # Rule: lowercase A-Z.
    assert extract_words("ABC") == ["abc"]
    # Rule: only [a-z0-9] are word chars; punctuation separates.
    assert extract_words("a-b'c.d") == ["a", "b", "c", "d"]
    # Rule: non-ASCII letters separate words.
    assert extract_words("caf\u00e9") == ["caf"]
    # Rule: digits are word chars.
    assert extract_words("ab12 cd") == ["ab12", "cd"]
    # Rule: maximal runs — consecutive word chars form one word.
    assert extract_words("hello") == ["hello"]
    # Rule: empty text yields no words.
    assert top_words(5, "") == []
    # Rule: ties broken by ascending byte order.
    assert top_words(10, "b a c a b c") == [("a", 2), ("b", 2), ("c", 2)]
    # Rule: count descending.
    assert top_words(10, "x y y z z z") == [("z", 3), ("y", 2), ("x", 1)]
    # Rule: fewer than k distinct words -> print all.
    assert top_words(100, "only one") == [("one", 1), ("only", 1)]
    # Rule: k limits number of lines.
    assert top_words(1, "a a b b c") == [("a", 2)]
    # Rule: example from task.
    assert top_words(2, "the cat and the hat\nThe end") == [("the", 3), ("and", 1)]
    # Rule: uppercase letters handled.
    assert top_words(5, "The THE the") == [("the", 3)]
    # Rule: empty lines / whitespace only.
    assert top_words(5, "\n\n   \t") == []


def main() -> None:
    data = sys.stdin.read()
    # First line is k; rest is text.
    if '\n' in data:
        first, rest = data.split('\n', 1)
    else:
        first, rest = data, ''
    first = first.strip()
    k = int(first) if first else 0
    out_lines = [f"{w} {c}" for w, c in top_words(k, rest)]
    if out_lines:
        sys.stdout.write('\n'.join(out_lines) + '\n')


if __name__ == "__main__":
    selftest()
    main()
