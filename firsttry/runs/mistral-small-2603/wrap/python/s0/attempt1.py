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
    para_start = 0
    for i in range(len(output_lines)):
        if i > para_start:
            print(output_lines[i])
        else:
            print(output_lines[i])
            para_start = i + 1
            while para_start < len(output_lines) and output_lines[para_start] != '':
                print(output_lines[para_start])
                para_start += 1
            if para_start < len(output_lines):
                print()

if __name__ == "__main__":
    main()
