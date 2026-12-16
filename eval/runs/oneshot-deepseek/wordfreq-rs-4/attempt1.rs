use std::io::{self, Read};
use std::collections::HashMap;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Split off first line for k
    let (first_line, rest) = match input.find('\n') {
        Some(pos) => (&input[..pos], &input[pos + 1..]),
        None => (input.as_str(), ""),
    };

    let k: usize = first_line.trim().parse().unwrap_or(0);

    let mut counts: HashMap<String, usize> = HashMap::new();
    let mut current = String::new();

    for ch in rest.chars() {
        let is_word_char = ch.is_ascii_alphanumeric();
        if is_word_char {
            current.push(ch.to_ascii_lowercase());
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
