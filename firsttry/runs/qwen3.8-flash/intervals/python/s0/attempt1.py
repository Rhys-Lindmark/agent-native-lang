import sys

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    
    n = int(data[0])
    if n == 0:
        return
    
    intervals = []
    idx = 1
    for i in range(n):
        a = int(data[idx])
        b = int(data[idx + 1])
        idx += 2
        intervals.append((a, b))
    
    # Sort by start, then by end
    intervals.sort(key=lambda x: (x[0], x[1]))
    
    merged = []
    current_start, current_end = intervals[0]
    
    for i in range(1, len(intervals)):
        s, e = intervals[i]
        # Merge if overlapping or adjacent (s <= current_end + 1)
        if s <= current_end + 1:
            if e > current_end:
                current_end = e
        else:
            merged.append((current_start, current_end))
            current_start, current_end = s, e
    
    merged.append((current_start, current_end))
    
    out_lines = []
    for a, b in merged:
        out_lines.append(f"{a} {b}")
    
    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")

if __name__ == "__main__":
    main()
