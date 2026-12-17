use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    // Read n
    let n_line = match lines.next() {
        Some(Ok(line)) => line,
        _ => return,
    };

    let n: usize = match n_line.trim().parse() {
        Ok(val) => val,
        Err(_) => return,
    };

    if n == 0 {
        return;
    }

    let mut intervals = Vec::with_capacity(n);

    for _ in 0..n {
        if let Some(Ok(line)) = lines.next() {
            let parts: Vec<i32> = line
                .split_whitespace()
                .filter_map(|s| s.parse().ok())
                .collect();
            if parts.len() == 2 {
                intervals.push((parts[0], parts[1]));
            }
        }
    }

    // 1. Sort intervals by start point
    intervals.sort_unstable_by_key(|k| k.0);

    if intervals.is_empty() {
        return;
    }

    // 2. Merge intervals
    // Two intervals [a, b] and [c, d] merge if they overlap or are adjacent.
    // Since they are sorted, we only need to check if current_start <= previous_end + 1.
    let mut merged = Vec::new();
    let (mut current_start, mut current_end) = intervals[0];

    for i in 1..intervals.len() {
        let (next_start, next_end) = intervals[i];
        
        // If the next interval starts at or before current_end + 1, they merge.
        if next_start <= current_end + 1 {
            if next_end > current_end {
                current_end = next_end;
            }
        } else {
            merged.push((current_start, current_end));
            current_start = next_start;
            current_end = next_end;
        }
    }
    merged.push((current_start, current_end));

    // 3. Print results
    for (s, e) in merged {
        println!("{} {}", s, e);
    }
}
