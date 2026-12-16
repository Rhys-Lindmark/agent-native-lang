use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut sum: i128 = 0;
    let mut prefix: i128 = 0;
    let mut max_prefix: i128 = 0;

    for line in input.lines() {
        let line = line.trim();
        if line.is_empty() {
            continue;
        }
        let x: i128 = line.parse().unwrap();
        sum += x;
        prefix += x;
        if prefix > max_prefix {
            max_prefix = prefix;
        }
    }

    let stdout = io::stdout();
    let mut out = stdout.lock();
    writeln!(out, "{}", sum).unwrap();
    writeln!(out, "{}", max_prefix).unwrap();
}
