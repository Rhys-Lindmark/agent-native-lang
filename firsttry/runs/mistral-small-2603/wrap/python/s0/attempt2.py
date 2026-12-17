import sys

def main():
    lines = sys.stdin.read().splitlines()
    if not lines:
        return

    try:
        W = int(lines[0])
        if W < 1 or W > 200:
            print("ERR")
            return
    except ValueError:
        print("ERR")
        return

    if len(lines) < 2:
        return

    words = []
    current_para = []
    in_para = False

    for line in lines[1:]:
        if line.strip() == "":
            if in_para:
                words.append(current_para)
                current_para = []
                in_para = False
        else:
            in_para = True
            current_para.extend(line.split())

    if in_para:
        words.append(current_para)

    if not words:
        return

    output_lines = []
    for para in words:
        current_line = []
        for word in para:
            if not current_line:
                if len(word) <= W:
                    current_line.append(word)
                else:
                    # Handle word longer than W
                    start = 0
                    while start < len(word):
                        end = start + W
                        chunk = word[start:end]
                        output_lines.append(chunk)
                        start = end
                    current_line = []
            else:
                if len(' '.join(current_line)) + 1 + len(word) <= W:
                    current_line.append(word)
                else:
                    output_lines.append(' '.join(current_line))
                    if len(word) <= W:
                        current_line = [word]
                    else:
                        start = 0
                        while start < len(word):
                            end = start + W
                            chunk = word[start:end]
                            output_lines.append(chunk)
                            start = end
                        current_line = []
        if current_line:
            output_lines.append(' '.join(current_line))

    # Print with exactly one empty line between paragraphs
    if output_lines:
        print(output_lines[0])
        for line in output_lines[1:]:
            if line == '':
                # This shouldn't happen as we don't add empty lines in output_lines
                continue
            # Check if this line starts a new paragraph
            # (We can't easily tell, so we'll just add one empty line between any two paragraphs)
            # Instead, we'll track paragraphs during the wrapping phase
            print(line)
            # The original code didn't properly track paragraphs, so we'll need to modify the approach

    # Correct approach: track paragraphs during wrapping
    # Let's redo the output generation with proper paragraph separation
    output_lines = []
    first_para = True
    for para in words:
        if not first_para:
            output_lines.append('')  # Empty line between paragraphs
        first_para = False

        current_line = []
        for word in para:
            if not current_line:
                if len(word) <= W:
                    current_line.append(word)
                else:
                    # Handle word longer than W
                    start = 0
                    while start < len(word):
                        end = start + W
                        chunk = word[start:end]
                        output_lines.append(chunk)
                        start = end
                    current_line = []
            else:
                if len(' '.join(current_line)) + 1 + len(word) <= W:
                    current_line.append(word)
                else:
                    output_lines.append(' '.join(current_line))
                    if len(word) <= W:
                        current_line = [word]
                    else:
                        start = 0
                        while start < len(word):
                            end = start + W
                            chunk = word[start:end]
                            output_lines.append(chunk)
                            start = end
                        current_line = []
        if current_line:
            output_lines.append(' '.join(current_line))

    # Print all output lines
    print('\n'.join(output_lines))

if __name__ == "__main__":
    main()
