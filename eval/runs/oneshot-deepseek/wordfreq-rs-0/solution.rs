use std::io::{self, Read};
use std::collections::HashMap;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Split off first line for k
    let (k_line, text) = match input.find('\n') {
        Some(pos) => (&input[..pos], &input[pos + 1..]),
        None => (input.as_str(), ""),
    };

    let k: usize = k_line.trim().parse().unwrap_or(0);

    let mut counts: HashMap<Vec<u8>, u64> = HashMap::new();
    let mut current: Vec<u8> = Vec::new();

    for &b in text.as_bytes() {
        let c = match b {
            b'A'..=b'Z' => b + 32,
            b'a'..=b'z' | b'0'..=b'9' => b,
            _ => {
                if !current.is_empty() {
                    *counts.entry(std::mem::take(&mut current)).or_insert(0) += 1;
                }
                continue;
            }
        };
        current.push(c);
    }
    if !current.is_empty() {
        *counts.entry(current).or_insert(0) += 1;
    }

    let mut entries: Vec<(Vec<u8>, u64)> = counts.into_iter().collect();
    entries.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));

    let mut out = String::new();
    for (word, count) in entries.into_iter().take(k) {
        out.push_str(std::str::from_utf8(&word).unwrap());
        out.push(' ');
        out.push_str(&count.to_string());
        out.push('\n');
    }
    print!("{}", out);
}
