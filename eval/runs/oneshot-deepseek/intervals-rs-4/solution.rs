use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut iter = input.split_whitespace();

    let n: usize = match iter.next() {
        Some(s) => s.parse().unwrap(),
        None => 0,
    };

    let mut intervals: Vec<(i32, i32)> = Vec::with_capacity(n);
    for _ in 0..n {
        let a: i32 = iter.next().unwrap().parse().unwrap();
        let b: i32 = iter.next().unwrap().parse().unwrap();
        intervals.push((a, b));
    }

    intervals.sort_unstable();

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut i = 0;
    while i < intervals.len() {
        let (mut start, mut end) = intervals[i];
        i += 1;
        while i < intervals.len() && intervals[i].0 <= end.saturating_add(1) {
            if intervals[i].1 > end {
                end = intervals[i].1;
            }
            i += 1;
        }
        writeln!(out, "{} {}", start, end).unwrap();
        start = end;
    }
}
