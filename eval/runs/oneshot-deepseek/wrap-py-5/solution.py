import sys


def main():
    data = sys.stdin.read()

    # Split first line from the rest
    if '\n' in data:
        first, rest = data.split('\n', 1)
    else:
        first, rest = data, ''

    # Validate width
    W_str = first
    if not (1 <= len(W_str) <= 3) or not W_str.isdigit():
        print("ERR")
        return
    if W_str[0] == '0':
        print("ERR")
        return
    W = int(W_str)
    if not (1 <= W <= 200):
        print("ERR")
        return

    # Split rest into lines
    lines = rest.split('\n')

    # Build paragraphs: a paragraph is a run of lines with at least one word
    paragraphs = []
    current_para = []
    for line in lines:
        words = line.split()
        if words:
            current_para.extend(words)
        else:
            if current_para:
                paragraphs.append(current_para)
                current_para = []
    if current_para:
        paragraphs.append(current_para)

    if not paragraphs:
        return

    output_lines = []

    for p_idx, words in enumerate(paragraphs):
        if p_idx > 0:
            output_lines.append('')

        cur_line = ''  # current line content (without trailing newline)

        for word in words:
            # Handle word longer than W
            if len(word) > W:
                # If current line is non-empty, flush it
                if cur_line:
                    output_lines.append(cur_line)
                    cur_line = ''
                # Cut word into pieces of exactly W, remainder begins next line
                full_pieces = len(word) // W
                remainder = len(word) % W
                # Output full pieces
                for i in range(full_pieces):
                    output_lines.append(word[i*W:(i+1)*W])
                if remainder:
                    cur_line = word[full_pieces*W:]
                # else cur_line stays ''
            else:
                if not cur_line:
                    cur_line = word
                elif len(cur_line) + 1 + len(word) <= W:
                    cur_line = cur_line + ' ' + word
                else:
                    output_lines.append(cur_line)
                    cur_line = word

        if cur_line:
            output_lines.append(cur_line)

    sys.stdout.write('\n'.join(output_lines) + '\n')


if __name__ == '__main__':
    main()
