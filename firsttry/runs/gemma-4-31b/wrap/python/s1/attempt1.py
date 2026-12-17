import sys

def solve():
    # Read all input
    input_data = sys.stdin.read()
    if not input_data:
        return

    lines = input_data.splitlines()
    if not lines:
        return

    # Parse width W
    first_line = lines[0].strip()
    if not first_line:
        # The prompt says the first line is the width. 
        # If the first line is empty, it's invalid based on constraints.
        print("ERR")
        return

    # Width must be a decimal integer 1-200, no sign, no leading zero
    # Check if it consists only of digits
    if not first_line.isdigit():
        print("ERR")
        return
    
    # No leading zero unless the number is exactly "0" (but range is 1-200)
    if first_line.startswith('0'):
        print("ERR")
        return
    
    try:
        W = int(first_line)
        if W < 1 or W > 200:
            print("ERR")
            return
    except ValueError:
        print("ERR")
        return

    # Process the rest of the text as paragraphs
    # A paragraph is a run of lines containing at least one word.
    # Paragraphs are separated by lines containing no words.
    text_lines = lines[1:]
    paragraphs = []
    current_paragraph = []

    for line in text_lines:
        words = line.split()
        if words:
            current_paragraph.extend(words)
        else:
            if current_paragraph:
                paragraphs.append(current_paragraph)
                current_paragraph = []
    
    if current_paragraph:
        paragraphs.append(current_paragraph)

    # Word wrap logic
    output_paragraphs = []
    for paragraph in paragraphs:
        wrapped_lines = []
        current_line = ""
        
        for word in paragraph:
            # Case 1: Word is longer than W
            if len(word) > W:
                # If current line is not empty, push it to wrapped_lines first
                if current_line:
                    wrapped_lines.append(current_line)
                    current_line = ""
                
                # Split the long word into chunks of W
                for i in range(0, len(word), W):
                    chunk = word[i:i+W]
                    if len(chunk) == W:
                        wrapped_lines.append(chunk)
                    else:
                        # Last chunk is shorter than W, it stays as the current_line
                        current_line = chunk
            else:
                # Case 2: Word fits or needs new line
                # Check if it fits on the current line with a space
                if not current_line:
                    current_line = word
                elif len(current_line) + 1 + len(word) <= W:
                    current_line += " " + word
                else:
                    wrapped_lines.append(current_line)
                    current_line = word
        
        if current_line:
            wrapped_lines.append(current_line)
        
        output_paragraphs.append("\n".join(wrapped_lines))

    # Print paragraphs separated by one empty line
    print("\n\n".join(output_paragraphs))

if __name__ == "__main__":
    solve()

