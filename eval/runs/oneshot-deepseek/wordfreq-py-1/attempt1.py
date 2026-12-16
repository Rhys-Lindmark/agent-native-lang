import sys
import re

def main():
    data = sys.stdin.buffer.read().decode('utf-8', errors='replace')
    lines = data.split('\n', 1)
    if len(lines) == 0:
        return
    k_line = lines[0].strip()
    if k_line == '':
        k = 0
    else:
        try:
            k = int(k_line)
        except ValueError:
            k = 0
    text = lines[1] if len(lines) > 1 else ''
    
    # convert A-Z to lowercase, then find runs of [a-z0-9]
    # We must be careful: non-ASCII letters separate words.
    counts = {}
    current = []
    for ch in text:
        if 'A' <= ch <= 'Z':
            current.append(ch.lower())
        elif 'a' <= ch <= 'z' or '0' <= ch <= '9':
            current.append(ch)
        else:
            if current:
                w = ''.join(current)
                counts[w] = counts.get(w, 0) + 1
                current = []
    if current:
        w = ''.join(current)
        counts[w] = counts.get(w, 0) + 1
    
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    out = []
    for w, c in items[:k]:
        out.append(f"{w} {c}")
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

main()
