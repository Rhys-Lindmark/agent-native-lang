use std::io::{self, Read, Write};
use std::collections::HashMap;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut lines = input.splitn(2, '\n');
    let first = lines.next().unwrap_or("");
    let text = lines.next().unwrap_or("");

    let k: usize = first.trim().parse().unwrap_or(0);

    let mut counts: HashMap<String, usize> = HashMap::new();
    let mut current = String::new();

    for c in text.chars() {
        let is_word_char = c.is_ascii_lowercase() || c.is_ascii_uppercase() || c.is_ascii_digit();
        if is_word_char {
            current.push(c.to_ascii_lowercase());
        } else {
            if !current.is_empty() {
                *counts.entry(current.clone()).or_insert(0) += 1;
                current.clear();
            }
        }
    }
    if !current.is_empty() {
        *counts.entry(current).or_insert(0) += 1;
    }

    let mut entries: Vec<(String, usize)> = counts.into_iter().collect();
    entries.sort_by(|a, b| {
        if a.1 != b.1 {
            b.1.cmp(&a.1)
        } else {
            a.0.as_bytes().cmp(b.0.as_bytes())
        }
    });

    let stdout = io::stdout();
    let mut out = stdout.lock();
    for (word, count) in entries.into_iter().take(k) {
        writeln!(out, "{} {}", word, count).unwrap();
    }
}
