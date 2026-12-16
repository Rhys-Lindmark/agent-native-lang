use std::collections::HashMap;
use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Split off the first line as k.
    let (first_line, rest) = match input.find('\n') {
        Some(idx) => (&input[..idx], &input[idx + 1..]),
        None => (&input[..], ""),
    };

    let k: usize = first_line.trim().parse().unwrap_or(0);

    let mut counts: HashMap<Vec<u8>, usize> = HashMap::new();
    let mut current: Vec<u8> = Vec::new();

    for &b in rest.as_bytes() {
        let is_word_char = b.is_ascii_lowercase() || b.is_ascii_digit();
        if is_word_char {
            current.push(b);
        } else if b.is_ascii_uppercase() {
            current.push(b.to_ascii_lowercase());
        } else {
            if !current.is_empty() {
                *counts.entry(std::mem::take(&mut current)).or_insert(0) += 1;
            }
        }
    }
    if !current.is_empty() {
        *counts.entry(current).or_insert(0) += 1;
    }

    let mut entries: Vec<(Vec<u8>, usize)> = counts.into_iter().collect();
    entries.sort_by(|a, b| {
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for (word, count) in entries.into_iter().take(k) {
        out.write_all(&word).unwrap();
        out.write_all(b" ").unwrap();
        out.write_all(count.to_string().as_bytes()).unwrap();
        out.write_all(b"\n").unwrap();
    }
}
