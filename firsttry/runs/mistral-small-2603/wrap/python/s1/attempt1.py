import sys

def main():
    data = sys.stdin.read().splitlines()
    if not data:
        return

    try:
        width = int(data[0].strip())
    except ValueError:
        print("ERR")
        return

    if width < 1 or width > 200:
        print("ERR")
        return

    lines = data[1:]
    paragraphs = []
    current_paragraph = []

    for line in lines:
        stripped = line.strip()
        if stripped:
            # This line has at least one word
            current_paragraph.append(line)
        else:
            # This line is empty or only spaces -> paragraph separator
            if current_paragraph:
                paragraphs.append(current_paragraph)
                current_paragraph = []

    # Don't forget the last paragraph if it exists
    if current_paragraph:
        paragraphs.append(current_paragraph)

    output_lines = []
    for i, paragraph in enumerate(paragraphs):
        if i > 0:
            output_lines.append("")  # One empty line between paragraphs

        current_line = ""
        for line in paragraph:
            words = line.split()
            for word in words:
                # Handle case where word is longer than width
                if len(word) > width:
                    # If current line is not empty, we need to start a new line
                    if current_line:
                        output_lines.append(current_line)
                        current_line = ""

                    # Split the word into chunks of size width
                    start = 0
                    while start < len(word):
                        chunk = word[start:start + width]
                        output_lines.append(chunk)
                        start += width
                        current_line = ""  # After a chunk, we start fresh
                else:
                    # Check if we can add this word to current line
                    if current_line:
                        # Check if adding this word would exceed the width
                        if len(current_line) + 1 + len(word) <= width:
                            current_line += " " + word
                        else:
                            output_lines.append(current_line)
                            current_line = word
                    else:
                        current_line = word

        # Don't forget the last line of the paragraph
        if current_line:
            output_lines.append(current_line)

    # Print all output lines
    for line in output_lines:
        print(line)

if __name__ == "__main__":
    main()
