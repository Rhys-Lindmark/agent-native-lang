import sys

def solve():
    # Read all input
    input_data = sys.stdin.read()
    if not input_data:
        return

    # Split input into lines to isolate the width W
    lines = input_data.splitlines()
    if not lines:
        return

    # Parse width W
    w_str = lines[0].strip()
    if not w_str:
        print("ERR")
        return
    
    # Validation: decimal integer 1-200, no sign, no leading zero
    if not w_str.isdigit() or (len(w_str) > 1 and w_str[0] == '0'):
        print("ERR")
        return
    
    try:
        W = int(w_str)
        if W < 1 or W > 200:
            print("ERR")
            return
    except ValueError:
        print("ERR")
        return

    # Process the remaining text
    text_lines = lines[1:]
    
    # Group lines into paragraphs
    paragraphs = []
    current_paragraph = []
    
    for line in text_lines:
        # A line is "empty" if it contains no words
        words_in_line = line.split()
        if words_in_line:
            current_paragraph.extend(words_in_line)
        else:
            if current_paragraph:
                paragraphs.append(current_paragraph)
                current_paragraph = []
    
    if current_paragraph:
        paragraphs.append(current_paragraph)

    # Wrap each paragraph
    output_paragraphs = []
    for paragraph in paragraphs:
        wrapped_lines = []
        current_line = ""
        
        for word in paragraph:
            # Handle words longer than W
            if len(word) > W:
                # If there is content in the current line, push it first
                if current_line:
                    wrapped_lines.append(current_line)
                    current_line = ""
                
                # Split the long word into chunks of exactly W
                for i in range(0, len(word), W):
                    chunk = word[i:i+W]
                    if len(chunk) == W:
                        wrapped_lines.append(chunk)
                    else:
                        # The remainder is shorter than W, it stays as current_line
                        current_line = chunk
            else:
                # Regular word wrapping logic
                if not current_line:
                    current_line = word
                else:
                    # Check if adding a space and the word exceeds W
                    if len(current_line) + 1 + len(word) <= W:
                        current_line += " " + word
                    else:
                        wrapped_lines.append(current_line)
                        current_line = word
        
        if current_line:
            wrapped_lines.append(current_line)
            
        output_paragraphs.append("\n".join(wrapped_lines))

    # Print paragraphs separated by exactly one empty line
    print("\n\n".join(output_paragraphs))

if __name__ == "__main__":
    solve()
