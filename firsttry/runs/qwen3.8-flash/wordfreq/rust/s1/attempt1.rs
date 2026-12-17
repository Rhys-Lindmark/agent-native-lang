use std::collections::HashMap;
use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        return;
    }

    // Parse k from the first line
    let mut lines = input.lines();
    let first_line = match lines.next() {
        Some(l) => l.trim(),
        None => "",
    };

    let k: usize = match first_line.parse::<usize>() {
        Ok(v) => v,
        Err(_) => {
            println!("ERR");
            return;
        }
    };

    // The rest of the stdin is the text. We need to reconstruct it properly.
    // Since we used .lines(), we lost the exact structure but for word extraction
    // we just need all characters after the first line's newline.
    // Let's find the position after the first line in the original string.
    let rest_of_text = if let Some(pos) = input.find('\n') {
        &input[pos + 1..]
    } else if input.contains('\r') {
        // Handle \r\n or lone \r
        if let Some(pos) = input.find("\r\n") {
            &input[pos + 2..]
        } else if let Some(pos) = input.find('\r') {
            &input[pos + 1..]
        } else {
            ""
        }
    } else {
        ""
    };

    // Extract words: maximal runs of [a-z0-9] after lowercasing ASCII letters
    let mut word_counts: HashMap<String, u64> = HashMap::new();
    let mut current_word = String::new();

    for ch in rest_of_text.chars() {
        // Convert ASCII uppercase to lowercase
        let normalized = if ch.is_ascii_uppercase() {
            (ch as u8 + 32) as char
        } else {
            ch
        };

        // Check if it's a valid word character: [a-z0-9]
        if normalized.is_ascii_lowercase() || normalized.is_ascii_digit() {
            current_word.push(normalized);
        } else {
            if !current_word.is_empty() {
                *word_counts.entry(current_word.clone()).or_insert(0) += 1;
                current_word.clear();
            }
        }
    }
    // Don't forget the last word if any
    if !current_word.is_empty() {
        *word_counts.entry(current_word.clone()).or_insert(0) += 1;
    }

    // Collect into vec for sorting
    let mut entries: Vec<(String, u64)> = word_counts.into_iter().collect();

    // Sort by count descending, then by word ascending (byte order)
    entries.sort_by(|a, b| {
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });

    // Print up to k results
    for i in 0..k.min(entries.len()) {
        println!("{} {}", entries[i].0, entries[i].1);
    }
}
