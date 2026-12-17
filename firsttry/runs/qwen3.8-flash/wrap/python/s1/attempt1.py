import sys


def main():
    data = sys.stdin.read()
    
    # Parse the first line as width W
    lines = data.split('\n')
    if not lines:
        print("ERR")
        return
    
    first_line = lines[0]
    
    # Validate W: decimal integer from 1 to 200, no sign, no leading zero
    try:
        if len(first_line) == 0:
            raise ValueError
        # Check for non-digit characters
        if not first_line.isdigit():
            raise ValueError
        W = int(first_line)
        if W < 1 or W > 200:
            raise ValueError
        # Check for leading zero (but "0" itself is invalid since W>=1, and "0..." would be caught by digit check + range)
        # Actually, if it's all digits and between 1-200, leading zero only matters for numbers like "01", "001" etc.
        # But "01".isdigit() is True, int("01")=1 which is in range. So we need explicit check.
        if len(first_line) > 1 and first_line[0] == '0':
            raise ValueError
    except (ValueError, IndexError):
        print("ERR")
        return
    
    # The rest of the input after the first line
    if len(lines) <= 1:
        rest = ""
    else:
        rest = '\n'.join(lines[1:])
    
    # Split into paragraphs
    # A paragraph is a run of lines that contain at least one word
    # Paragraphs are separated by one or more lines with no words (empty or only spaces)
    
    # First, split the rest into lines
    if rest == "":
        text_lines = []
    else:
        text_lines = rest.split('\n')
    
    # Group lines into paragraphs
    paragraphs = []
    current_paragraph_words = []
    
    for line in text_lines:
        # Extract words from this line
        # A word is a maximal run of characters other than space and newline
        # Since we already split by newline, we just need to handle spaces
        words_in_line = []
        i = 0
        n = len(line)
        while i < n:
            if line[i] == ' ':
                i += 1
            else:
                j = i
                while j < n and line[j] != ' ':
                    j += 1
                words_in_line.append(line[i:j])
                i = j
        
        if words_in_line:
            # This line has words, so it belongs to a paragraph
            current_paragraph_words.extend(words_in_line)
        else:
            # This line has no words (empty or only spaces), so it separates paragraphs
            if current_paragraph_words:
                paragraphs.append(current_paragraph_words)
                current_paragraph_words = []
    
    # Don't forget the last paragraph
    if current_paragraph_words:
        paragraphs.append(current_paragraph_words)
    
    # If there are no words at all, print nothing
    if not paragraphs:
        return
    
    # Wrap each paragraph greedily
    wrapped_paragraphs = []
    
    for para_words in paragraphs:
        lines_out = []
        current_line = ""
        
        for word in para_words:
            # Handle words longer than W
            if len(word) > W:
                # If current line is not empty, finish it first
                if current_line:
                    lines_out.append(current_line)
                    current_line = ""
                
                # Cut the long word into pieces of exactly W characters
                pos = 0
                while pos < len(word):
                    piece = word[pos:pos+W]
                    if len(piece) == W:
                        lines_out.append(piece)
                        pos += W
                    else:
                        # Remainder shorter than W begins the next line
                        current_line = piece
                        pos += len(piece)
            else:
                # Word length <= W
                if not current_line:
                    # Start new line with this word
                    current_line = word
                else:
                    # Try to add to current line
                    candidate = current_line + " " + word
                    if len(candidate) <= W:
                        current_line = candidate
                    else:
                        # Start a new line
                        lines_out.append(current_line)
                        current_line = word
        
        # Add the last line if any
        if current_line:
            lines_out.append(current_line)
        
        wrapped_paragraphs.append(lines_out)
    
    # Print wrapped paragraphs with exactly one empty line between consecutive paragraphs
    output_parts = []
    for i, para_lines in enumerate(wrapped_paragraphs):
        output_parts.append('\n'.join(para_lines))
    
    result = '\n\n'.join(output_parts)
    if result:
        print(result)


if __name__ == '__main__':
    main()
