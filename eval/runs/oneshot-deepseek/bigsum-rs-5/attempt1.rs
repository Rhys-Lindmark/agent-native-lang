use std::io::{self, Read};

fn parse_int(s: &str) -> i128 {
    // s is a valid integer string, possibly with leading '-'
    let bytes = s.as_bytes();
    let mut i = 0;
    let neg = bytes[0] == b'-';
    if neg { i = 1; }
    let mut v: i128 = 0;
    while i < bytes.len() {
        v = v * 10 + (bytes[i] - b'0') as i128;
        i += 1;
    }
    if neg { -v } else { v }
}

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
        let x = parse_int(t);
        total += x;
        running += x;
        if running > max_prefix {
            max_prefix = running;
        }
    }

    println!("{}", total);
    println!("{}", max_prefix);
}
