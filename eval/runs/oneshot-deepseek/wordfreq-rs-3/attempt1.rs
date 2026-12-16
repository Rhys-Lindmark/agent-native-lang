use std::collections::HashMap;
use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Split off the first line (k)
    let (first_line, rest) = match input.find('\n') {
        Some(pos) => (&input[..pos], &input[pos + 1..]),
        None => (input.as_str(), ""),
    };

    let k: usize = first_line.trim().parse().unwrap_or(0);

    let mut counts: HashMap<Vec<u8>, u64> = HashMap::new();
    let mut current: Vec<u8> = Vec::new();

    for &b in rest.as_bytes() {
        let lower = if b.is_ascii_uppercase() { b + 32 } else { b };
        if lower.is_ascii_lowercase() || lower.is_ascii_digit() {
            current.push(lower);
        } else {
            if !current.is_empty() {
                *counts.entry(std::mem::take(&mut current)).or_insert(0) += 1;
            }
        }
    }
    if !current.is_empty() {
        *counts.entry(current).or_insert(0) += 1;
    }

    let mut entries: Vec<(Vec<u8>, u64)> = counts.into_iter().collect();
    // Sort by count descending, then word ascending (byte order)
    entries.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));

    let mut out = String::new();
    for (word, count) in entries.into_iter().take(k) {
        // word bytes are all ASCII [a-z0-9], safe to convert
        let s = unsafe { std::str::from_utf8_unchecked(&word) };
        out.push_str(s);
        out.push(' ');
        out.push_str(&count.to_string());
        out.push('\n');
    }
    print!("{}", out);
}
