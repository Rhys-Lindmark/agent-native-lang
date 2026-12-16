import sys
import re
from collections import Counter

def main():
    data = sys.stdin.read()
    if not data:
        return
    lines = data.split('\n', 1)
    try:
        k = int(lines[0].strip())
    except (ValueError, IndexError):
        k = 0
    text = lines[1] if len(lines) > 1 else ''
    
    text = text.lower()
    words = re.findall(r'[a-z0-9]+', text)
    counts = Counter(words)
    
    items = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
    
    out = []
    for word, count in items[:k]:
        out.append(f"{word} {count}")
    sys.stdout.write('\n'.join(out))
    if out:
        sys.stdout.write('\n')

if __name__ == '__main__':
    main()
