use std::io::{self, Read, Write};
use std::collections::HashMap;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Parse k from the first line.
    let (k_line, rest) = match input.find('\n') {
        Some(pos) => (&input[..pos], &input[pos + 1..]),
        None => (input.as_str(), ""),
    };

    let k: usize = k_line.trim().parse().unwrap_or(0);

    // Count words.
    let mut counts: HashMap<&str, u64> = HashMap::new();
    let bytes = rest.as_bytes();
    let mut i = 0;
    while i < bytes.len() {
        // Skip non-word characters.
        while i < bytes.len() && !is_word_byte(bytes[i]) {
            i += 1;
        }
        let start = i;
        while i < bytes.len() && is_word_byte(bytes[i]) {
            i += 1;
        }
        if start < i {
            let word = &rest[start..i];
            // Since word bytes are all ASCII [a-z0-9] after lowercasing,
            // we can safely work with the slice. But we need lowercase.
            // To avoid allocating per word when not needed, check if any uppercase.
            let has_upper = word.bytes().any(|b| b.is_ascii_uppercase());
            if has_upper {
                let lower: String = word
                    .bytes()
                    .map(|b| b.to_ascii_lowercase() as char)
                    .collect();
                // We need owned strings in the map for the lowered version.
                // Use a separate map keyed by String for simplicity.
                // But mixing &str and String keys is awkward; use String keys throughout.
                // We'll handle below.
                let _ = lower;
            }
            // Simpler approach: build a String key always.
        }
    }

    // Redo with String keys to handle lowercasing cleanly.
    let mut counts: HashMap<String, u64> = HashMap::new();
    let mut i = 0;
    while i < bytes.len() {
        while i < bytes.len() && !is_word_byte(bytes[i]) {
            i += 1;
        }
        let start = i;
        while i < bytes.len() && is_word_byte(bytes[i]) {
            i += 1;
        }
        if start < i {
            let slice = &rest[start..i];
            let word: String = slice
                .bytes()
                .map(|b| b.to_ascii_lowercase() as char)
                .collect();
            *counts.entry(word).or_insert(0) += 1;
        }
    }

    // Collect and sort.
    let mut entries: Vec<(String, u64)> = counts.into_iter().collect();
    entries.sort_by(|a, b| {
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for (word, count) in entries.into_iter().take(k) {
        writeln!(out, "{} {}", word, count).unwrap();
    }
}

#[inline]
fn is_word_byte(b: u8) -> bool {
    b.is_ascii_lowercase() || b.is_ascii_digit() || b.is_ascii_uppercase()
}
