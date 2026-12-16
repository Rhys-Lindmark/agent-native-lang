use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut sum: i128 = 0;
    let mut max_prefix: i128 = 0;
    let mut current: i128 = 0;

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let x: i128 = line.parse().unwrap();
        sum += x;
        current += x;
        if current > max_prefix {
            max_prefix = current;
        }
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    writeln!(out, "{}", sum).unwrap();
    writeln!(out, "{}", max_prefix).unwrap();
}
