import sys

def main():
    data = sys.stdin.read()
    lines = data.split('\n')
    # Remove trailing empty line artifact from final newline
    if lines and lines[-1] == '':
        lines.pop()
    
    if not lines:
        print("ERR")
        return
    
    first = lines[0]
    # Validate width
    if not (first.isdigit() and first.isascii()):
        print("ERR")
        return
    # No leading zero unless it's just "0"? width 1..200, no leading zero
    if len(first) > 1 and first[0] == '0':
        print("ERR")
        return
    W = int(first)
    if W < 1 or W > 200:
        print("ERR")
        return
    
    # Parse paragraphs from remaining lines
    rest = lines[1:]
    paragraphs = []
    current = []
    for line in rest:
        # does line contain at least one word?
        # word = maximal run of non-space, non-newline chars
        words_in_line = line.split()
        if words_in_line:
            current.extend(words_in_line)
        else:
            if current:
                paragraphs.append(current)
                current = []
    if current:
        paragraphs.append(current)
    
    if not paragraphs:
        return
    
    out_lines = []
    for p_idx, words in enumerate(paragraphs):
        if p_idx > 0:
            out_lines.append('')
        
        cur = ''  # current line content
        for word in words:
            if len(word) > W:
                # long word
                if cur != '':
                    out_lines.append(cur)
                    cur = ''
                # cut into pieces of exactly W
                i = 0
                L = len(word)
                while L - i > W:
                    out_lines.append(word[i:i+W])
                    i += W
                # remainder
                rem = word[i:]
                # rem length < W (could be 0? if L multiple of W, rem empty)
                if rem == '':
                    cur = ''
                else:
                    cur = rem
                # Note: if rem empty, cur stays empty, next word can start fresh line
            else:
                if cur == '':
                    cur = word
                elif len(cur) + 1 + len(word) <= W:
                    cur = cur + ' ' + word
                else:
                    out_lines.append(cur)
                    cur = word
        if cur != '':
            out_lines.append(cur)
    
    sys.stdout.write('\n'.join(out_lines) + '\n')

if __name__ == '__main__':
    main()
