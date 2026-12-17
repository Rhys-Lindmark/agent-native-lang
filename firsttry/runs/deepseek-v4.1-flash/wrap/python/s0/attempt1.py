import sys

def main():
    data = sys.stdin.read()
    # Split into lines preserving structure
    lines = data.split('\n')
    
    # First line is width
    if not lines:
        print("ERR")
        return
    
    first = lines[0]
    # Validate width: decimal integer 1..200, no sign, no leading zero
    if not first.isdigit():
        print("ERR")
        return
    if first[0] == '0':
        print("ERR")
        return
    W = int(first)
    if W < 1 or W > 200:
        print("ERR")
        return
    
    # Rest of input is text
    text_lines = lines[1:]
    
    # Parse into paragraphs: runs of lines containing at least one word
    # A word = maximal run of chars other than space and newline
    paragraphs = []
    current_para = []
    for line in text_lines:
        # Does line contain at least one word?
        has_word = False
        for ch in line:
            if ch != ' ' and ch != '\n':
                has_word = True
                break
        if has_word:
            current_para.append(line)
        else:
            if current_para:
                paragraphs.append(current_para)
                current_para = []
    if current_para:
        paragraphs.append(current_para)
    
    if not paragraphs:
        return
    
    # Extract words from each paragraph
    def get_words(para_lines):
        words = []
        for line in para_lines:
            i = 0
            n = len(line)
            while i < n:
                if line[i] == ' ':
                    i += 1
                    continue
                j = i
                while j < n and line[j] != ' ':
                    j += 1
                words.append(line[i:j])
                i = j
        return words
    
    output_paragraphs = []
    
    for para_lines in paragraphs:
        words = get_words(para_lines)
        out_lines = []
        cur = ""  # current line content
        for word in words:
            while True:
                if len(word) > W:
                    # Word longer than W
                    if cur != "":
                        out_lines.append(cur)
                        cur = ""
                    # Cut into pieces of exactly W, remainder begins next line
                    while len(word) > W:
                        out_lines.append(word[:W])
                        word = word[W:]
                    # remainder (shorter than W) begins the next line
                    cur = word
                    # done with this word
                    break
                else:
                    if cur == "":
                        # place word on current (empty) line
                        cur = word
                    else:
                        if len(cur) + 1 + len(word) <= W:
                            cur = cur + " " + word
                        else:
                            out_lines.append(cur)
                            cur = word
                    break
        if cur != "":
            out_lines.append(cur)
        output_paragraphs.append(out_lines)
    
    # Print with exactly one empty line between consecutive paragraphs
    out = []
    for idx, plines in enumerate(output_paragraphs):
        if idx > 0:
            out.append("")
        out.extend(plines)
    
    sys.stdout.write("\n".join(out) + "\n" if out else "")

main()
