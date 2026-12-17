import sys
import re


def count_words(text: str) -> dict[str, int]:
    # Convert ASCII uppercase letters to lowercase, then find maximal runs of [a-z0-9].
    text = text.translate(str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ",
                                        "abcdefghijklmnopqrstuvwxyz"))
    counts: dict[str, int] = {}
    for word in re.findall(r"[a-z0-9]+", text):
        counts[word] = counts.get(word, 0) + 1
    return counts


def top_k_words(text: str, k: int) -> list[tuple[str, int]]:
    counts = count_words(text)
    # Sort by count descending, then word ascending (byte order).
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    if k < 0:
        k = 0
    return ordered[:k]


def format_output(items: list[tuple[str, int]]) -> str:
    return "".join(f"{word} {count}\n" for word, count in items)


def solve(data: str) -> str:
    # First line is k; the rest is the text.
    if "\n" in data:
        first, rest = data.split("\n", 1)
    else:
        first, rest = data, ""
    first = first.strip()
    k = int(first) if first else 0
    return format_output(top_k_words(rest, k))


def selftest() -> None:
    # Rule: uppercase ASCII letters are lowercased.
    assert count_words("The THE tHe") == {"the": 3}
    # Rule: maximal runs of [a-z0-9]; digits count as word chars.
    assert count_words("abc123 456") == {"abc123": 1, "456": 1}
    # Rule: punctuation and apostrophes separate words.
    assert count_words("don't stop") == {"don": 1, "t": 1, "stop": 1}
    # Rule: non-ASCII letters separate words.
    assert count_words("café") == {"caf": 1}
    # Rule: ties broken by ascending byte order.
    assert top_k_words("b a c", 3) == [("a", 1), ("b", 1), ("c", 1)]
    # Rule: count descending.
    assert top_k_words("a a b", 2) == [("a", 2), ("b", 1)]
    # Rule: k=0 prints nothing.
    assert top_k_words("a b c", 0) == []
    # Rule: fewer than k distinct words -> print all.
    assert top_k_words("a b", 1000) == [("a", 1), ("b", 1)]
    # Rule: empty text -> no words.
    assert top_k_words("", 5) == []
    # Rule: example from statement.
    assert solve("2\nthe cat and the hat\nThe end\n") == "the 3\nand 1\n"
    # Rule: no trailing newline in input.
    assert solve("1\na a b") == "a 2\n"
    # Rule: k line with surrounding whitespace.
    assert solve("  2  \na b c\n") == "a 1\nb 1\n"
    # Rule: empty input / just k.
    assert solve("") == ""
    assert solve("3\n") == ""
    # Rule: digits and letters combine into one word.
    assert count_words("a1b2 a1b2") == {"a1b2": 2}


def main() -> None:
    data = sys.stdin.read()
    sys.stdout.write(solve(data))


if __name__ == "__main__":
    main()
