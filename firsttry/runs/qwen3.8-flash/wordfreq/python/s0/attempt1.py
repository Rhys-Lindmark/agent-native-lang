import sys

def main():
    data = sys.stdin.read()
    if not data:
        return
    
    lines = data.split('\n', 1)
    try:
        k = int(lines[0])
    except (ValueError, IndexError):
        print("ERR")
        return
    
    # The rest of the input is the text
    if len(lines) > 1:
        text = lines[1]
    else:
        text = ""
    
    # Convert ASCII uppercase to lowercase
    # We process character by character to extract words
    # A word is a maximal run of characters in [a-z0-9] after lowercasing A-Z
    
    freq = {}
    current_word = []
    
    for ch in text:
        # Check if it's an ASCII letter
        if 'A' <= ch <= 'Z':
            # Convert to lowercase
            ch_lower = chr(ord(ch) + 32)
            current_word.append(ch_lower)
        elif 'a' <= ch <= 'z' or '0' <= ch <= '9':
            current_word.append(ch)
        else:
            # Separator character
            if current_word:
                word = ''.join(current_word)
                freq[word] = freq.get(word, 0) + 1
                current_word = []
    
    # Don't forget the last word
    if current_word:
        word = ''.join(current_word)
        freq[word] = freq.get(word, 0) + 1
    
    # Sort by count descending, then by word ascending (byte order)
    # In Python, string comparison is by Unicode code points which matches byte order for ASCII-only strings
    # Our words only contain [a-z0-9] so they are ASCII
    sorted_words = sorted(freq.items(), key=lambda x: (-x[1], x[0]))
    
    # Print up to k results
    for i in range(min(k, len(sorted_words))):
        word, count = sorted_words[i]
        print(f"{word} {count}")

if __name__ == "__main__":
    main()
