use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let mut stdout = io::stdout();

    let mut lines = stdin.lock().lines();
    
    // Read n
    let line = match lines.next() {
        Some(Ok(l)) => l,
        _ => return,
    };
    
    let n: usize = match line.trim().parse() {
        Ok(v) => v,
        Err(_) => {
            let _ = writeln!(stdout, "ERR");
            return;
        }
    };

    if n == 0 {
        return;
    }

    let mut intervals: Vec<(i32, i32)> = Vec::with_capacity(n);

    for (i, line_result) in lines.enumerate() {
        if i >= n {
            break;
        }
        let line = match line_result {
            Ok(l) => l,
            Err(_) => {
                let _ = writeln!(stdout, "ERR");
                return;
            }
        };
        
        let parts: Vec<&str> = line.split_whitespace().collect();
        if parts.len() != 2 {
            let _ = writeln!(stdout, "ERR");
            return;
        }
        
        let a: i32 = match parts[0].parse() {
            Ok(v) => v,
            Err(_) => {
                let _ = writeln!(stdout, "ERR");
                return;
            }
        };
        let b: i32 = match parts[1].parse() {
            Ok(v) => v,
            Err(_) => {
                let _ = writeln!(stdout, "ERR");
                return;
            }
        };
        
        if a > b {
            let _ = writeln!(stdout, "ERR");
            return;
        }
        
        intervals.push((a, b));
    }

    // Sort by start, then by end
    intervals.sort_unstable_by(|x, y| {
        x.0.cmp(&y.0).then(x.1.cmp(&y.1))
    });

    // Merge
    let mut merged: Vec<(i32, i32)> = Vec::new();
    if !intervals.is_empty() {
        let mut current_start = intervals[0].0;
        let mut current_end = intervals[0].1;

        for &(a, b) in &intervals[1..] {
            // Check if adjacent or overlapping
            // Two intervals [s1, e1] and [s2, e2] with s1 <= s2 are adjacent/overlapping
            // if s2 <= e1 + 1
            if a <= current_end.saturating_add(1) {
                if b > current_end {
                    current_end = b;
                }
            } else {
                merged.push((current_start, current_end));
                current_start = a;
                current_end = b;
            }
        }
        merged.push((current_start, current_end));
    }

    // Output
    for (start, end) in merged {
        let _ = writeln!(stdout, "{} {}", start, end);
    }
}
