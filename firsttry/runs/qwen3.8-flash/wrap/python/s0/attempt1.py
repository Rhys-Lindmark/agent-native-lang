import sys

def main():
    data = sys.stdin.read()
    
    # Split into lines, preserving structure
    if not data:
        return
    
    lines = data.split('\n')
    
    # First line is the width W
    if len(lines) == 0:
        print("ERR")
        return
    
    first_line = lines[0]
    
    # Validate W: decimal integer from 1 to 200, no sign, no leading zero
    try:
        # Check for empty string
        if not first_line:
            raise ValueError
        
        # Check that all characters are digits
        if not first_line.isdigit():
            raise ValueError
        
        # Check no leading zero (unless it's just "0", but 0 is not in range 1-200)
        if len(first_line) > 1 and first_line[0] == '0':
            raise ValueError
        
        W = int(first_line)
        
        if W < 1 or W > 200:
            raise ValueError
            
    except ValueError:
        print("ERR")
        return
    
    # The rest of the input is text (lines[1:])
    text_lines = lines[1:]
    
    # Parse paragraphs: a paragraph is a run of lines that contain at least one word.
    # Paragraphs are separated by one or more lines with no words (empty or only spaces).
    # A word is a maximal run of characters other than space and newline.
    
    paragraphs = []
    current_paragraph_words = []
    
    for line in text_lines:
        # Extract words from this line
        # Words are maximal runs of non-space, non-newline characters
        # Since we split by \n already, there are no newlines within lines
        words_in_line = []
        i = 0
        n = len(line)
        while i < n:
            # Skip spaces
            while i < n and line[i] == ' ':
                i += 1
            if i >= n:
                break
            # Collect word
            start = i
            while i < n and line[i] != ' ':
                i += 1
            words_in_line.append(line[start:i])
        
        if words_in_line:
            current_paragraph_words.extend(words_in_line)
        else:
            # This line has no words - it's a separator
            if current_paragraph_words:
                paragraphs.append(current_paragraph_words)
                current_paragraph_words = []
            # Empty lines between separators don't create new paragraphs
    
    # Don't forget the last paragraph
    if current_paragraph_words:
        paragraphs.append(current_paragraph_words)
    
    # If no words at all, print nothing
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
                # Start a new line with this word unless current line is empty
                if current_line:
                    lines_out.append(current_line)
                    current_line = ""
                
                # Cut the long word into pieces of exactly W characters
                idx = 0
                while idx < len(word):
                    piece = word[idx:idx+W]
                    idx += W
                    if idx <= len(word):
                        lines_out.append(piece)
                
                # The remainder (if any, shorter than W) begins the next line
                # But since we cut into exact W pieces, the last piece might be shorter
                # Actually, let me re-read: "cut into pieces of exactly W characters, each on its own line; 
                # the remainder (if any, shorter than W) begins the next line"
                # So if word length is not multiple of W, the last piece is shorter and becomes current_line
                # Let me redo this properly
                
                # Redo: reset and handle correctly
                # Remove the last appended piece if it was added as full line
                # Actually let me rewrite the logic more carefully
                
                pass  # Will fix below
        
        # Let me restart the wrapping logic more carefully
        
    # Restart wrapping logic
    wrapped_paragraphs = []
    
    for para_words in paragraphs:
        output_lines = []
        current_line = ""
        
        for word in para_words:
            if len(word) > W:
                # If current line has content, flush it first
                if current_line:
                    output_lines.append(current_line)
                    current_line = ""
                
                # Process the long word
                remaining = word
                while len(remaining) > W:
                    # Take exactly W chars, put on its own line
                    output_lines.append(remaining[:W])
                    remaining = remaining[W:]
                
                # Now remaining is <= W, set as current line start
                current_line = remaining
            else:
                # Normal word handling
                if current_line == "":
                    current_line = word
                else:
                    # Try adding with single space
                    candidate = current_line + " " + word
                    if len(candidate) <= W:
                        current_line = candidate
                    else:
                        # Start new line with this word
                        output_lines.append(current_line)
                        current_line = word
        
        # Flush remaining current line
        if current_line:
            output_lines.append(current_line)
        
        wrapped_paragraphs.append(output_lines)
    
    # Print wrapped paragraphs with exactly one empty line between consecutive paragraphs
    for i, para_lines in enumerate(wrapped_paragraphs):
        for line in para_lines:
            print(line)
        if i < len(wrapped_paragraphs) - 1:
            print()  # Empty line between paragraphs

if __name__ == "__main__":
    main()
