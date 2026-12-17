import sys

def main():
    data = sys.stdin.read().split()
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
        next_start, next_end = intervals[i]
        # Merge if overlapping or adjacent
        # Adjacent means next_start <= current_end + 1
        if next_start <= current_end + 1:
            current_end = max(current_end, next_end)
        else:
            merged.append((current_start, current_end))
            current_start = next_start
            current_end = next_end
    
    merged.append((current_start, current_end))
    
    output_lines = []
    for start, end in merged:
        output_lines.append(f"{start} {end}")
    
    print("\n".join(output_lines))

if __name__ == "__main__":
    main()
