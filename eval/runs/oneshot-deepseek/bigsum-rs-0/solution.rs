use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut total: i128 = 0;
    let mut running: i128 = 0;
    let mut max_prefix: i128 = 0;

    for line in input.lines() {
        let t = line.trim();
        if t.is_empty() {
            continue;
        }
        let x: i128 = t.parse().unwrap();
        total += x;
        running += x;
        if running > max_prefix {
            max_prefix = running;
        }
    }

    let mut out = String::new();
    out.push_str(&total.to_string());
    out.push('\n');
    out.push_str(&max_prefix.to_string());
    out.push('\n');
    io::stdout().write_all(out.as_bytes()).unwrap();
}
