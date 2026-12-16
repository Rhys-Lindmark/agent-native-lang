use std::io::{self, Read};
use std::collections::HashMap;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Split first line as k
    let mut lines = input.splitn(2, '\n');
    let first_line = lines.next().unwrap_or("");
    let k: usize = first_line.trim().parse().unwrap_or(0);
    let rest = lines.next().unwrap_or("");

    // Count words
    let mut counts: HashMap<&str, usize> = HashMap::new();
    let bytes = rest.as_bytes();
    let mut start: Option<usize> = None;
    for i in 0..=bytes.len() {
        let is_word_char = i < bytes.len() && {
            let b = bytes[i];
            b.is_ascii_lowercase() || b.is_ascii_digit() || b.is_ascii_uppercase()
        };
        if is_word_char {
            if start.is_none() {
                start = Some(i);
            }
        } else if let Some(s) = start {
            // We need lowercase; but rest is a str, and ASCII uppercase needs lowering.
            // We'll store owned lowercased String to be safe.
            let word = rest[s..i].to_ascii_lowercase();
            // Since we want &str keys, we can't easily use owned here with lifetimes.
            // Instead, use owned Strings.
            let _ = word;
            start = None;
        }
    }

    // Redo with owned Strings for simplicity
    let mut counts: HashMap<String, usize> = HashMap::new();
    let mut start: Option<usize> = None;
    for i in 0..=bytes.len() {
        let is_word_char = i < bytes.len() && {
            let b = bytes[i];
            b.is_ascii_alphanumeric()
        };
        if is_word_char {
            if start.is_none() {
                start = Some(i);
            }
        } else if let Some(s) = start {
            let word = rest[s..i].to_ascii_lowercase();
            *counts.entry(word).or_insert(0) += 1;
            start = None;
        }
    }

    // Collect and sort
    let mut entries: Vec<(String, usize)> = counts.into_iter().collect();
    entries.sort_by(|a, b| {
        b.1.cmp(&a.1).then_with(|| a.0.as_bytes().cmp(b.0.as_bytes()))
    });

    let mut out = String::new();
    for (word, count) in entries.into_iter().take(k) {
        out.push_str(&word);
        out.push(' ');
        out.push_str(&count.to_string());
        out.push('\n');
    }
    print!("{}", out);
}
