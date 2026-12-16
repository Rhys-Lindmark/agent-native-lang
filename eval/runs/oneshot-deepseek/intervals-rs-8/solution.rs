use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut it = input.split_whitespace();

    let n: usize = match it.next() {
        Some(s) => s.parse().unwrap(),
        None => return,
    };

    let mut intervals: Vec<(i64, i64)> = Vec::with_capacity(n);
    for _ in 0..n {
        let a: i64 = it.next().unwrap().parse().unwrap();
        let b: i64 = it.next().unwrap().parse().unwrap();
        intervals.push((a, b));
    }

    if intervals.is_empty() {
        return;
    }

    intervals.sort_unstable();

    let mut out = String::new();
    let mut cur_start = intervals[0].0;
    let mut cur_end = intervals[0].1;

    for &(a, b) in &intervals[1..] {
        // Merge if overlapping or adjacent (a <= cur_end + 1)
        if a <= cur_end + 1 {
            if b > cur_end {
                cur_end = b;
            }
        } else {
            out.push_str(&format!("{} {}\n", cur_start, cur_end));
            cur_start = a;
            cur_end = b;
        }
    }
    out.push_str(&format!("{} {}\n", cur_start, cur_end));

    io::stdout().write_all(out.as_bytes()).unwrap();
}
