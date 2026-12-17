use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    // Read n from the first line
    let n: usize = match lines.next() {
        Some(Ok(line)) => match line.trim().parse() {
            Ok(val) => val,
            Err(_) => return,
        },
        _ => return,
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

    // Sort intervals by start point to facilitate merging
    intervals.sort_unstable_by_key(|k| k.0);

    let mut merged = Vec::new();
    if let Some(&(first_start, first_end)) = intervals.first() {
        let mut current_start = first_start;
        let mut current_end = first_end;

        for i in 1..intervals.len() {
            let (next_start, next_end) = intervals[i];
            
            // Intervals overlap or are adjacent if next_start <= current_end + 1
            // Example: [1, 2] and [3, 4] -> 3 <= 2 + 1 is true, merge to [1, 4]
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
    }

    // Use BufWriter for efficient output
    let stdout = io::stdout();
    let mut writer = io::BufWriter::new(stdout.lock());

    for (start, end) in merged {
        let _ = writeln!(writer, "{} {}", start, end);
    }
}
