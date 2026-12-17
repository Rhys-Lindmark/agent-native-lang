import sys

def main():
    # Read all input from stdin
    data = sys.stdin.read()
    
    if not data:
        return
    
    lines = data.split('\n')
    
    # First line is k
    try:
        k = int(lines[0].strip())
    except (ValueError, IndexError):
        print("ERR")
        return
    
    # The rest of the input is the text
    # Join remaining lines with newline to preserve original structure for word splitting
    if len(lines) > 1:
        text = '\n'.join(lines[1:])
    else:
        text = ''
    
    # Convert ASCII uppercase to lowercase
    # We need to handle this carefully: convert A-Z to a-z, leave everything else as-is
    result_chars = []
    for ch in text:
        if 'A' <= ch <= 'Z':
            result_chars.append(ch.lower())
        else:
            result_chars.append(ch)
    
    lower_text = ''.join(result_chars)
    
    # Extract words: maximal runs of [a-z0-9]
    words = {}
    current_word = []
    for ch in lower_text:
        if ('a' <= ch <= 'z') or ('0' <= ch <= '9'):
            current_word.append(ch)
        else:
            if current_word:
                word = ''.join(current_word)
                words[word] = words.get(word, 0) + 1
                current_word = []
    # Don't forget the last word if any
    if current_word:
        word = ''.join(current_word)
        words[word] = words.get(word, 0) + 1
    
    # Sort by count descending, then by word ascending (byte order)
    # In Python, string comparison is based on Unicode code points, which for ASCII chars matches byte order
    sorted_words = sorted(words.items(), key=lambda x: (-x[1], x[0]))
    
    # Print up to k results
    for i in range(min(k, len(sorted_words))):
        word, count = sorted_words[i]
        print(f"{word} {count}")


if __name__ == "__main__":
    main()
