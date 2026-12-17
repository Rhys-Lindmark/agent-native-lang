use std::collections::HashMap;
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut handle = stdin.lock();
    let mut line = String::new();

    // Read k from the first line
    if handle.read_line(&mut line).is_err() {
        println!("ERR");
        return;
    }
    let k: usize = match line.trim().parse() {
        Ok(num) => num,
        Err(_) => {
            println!("ERR");
            return;
        }
    };

    // Process the rest of the text
    let mut word_counts = HashMap::new();
    line.clear();

    loop {
        match handle.read_line(&mut line) {
            Ok(0) => break, // EOF
            Ok(_) => {
                let mut start = 0;
                while start < line.len() {
                    // Skip non-word characters
                    while start < line.len() && !is_word_char(line.as_bytes()[start]) {
                        start += 1;
                    }
                    if start >= line.len() {
                        break;
                    }

                    // Find the end of the word
                    let mut end = start;
                    while end < line.len() && is_word_char(line.as_bytes()[end]) {
                        end += 1;
                    }

                    // Extract and process the word
                    let word = &line[start..end].to_ascii_lowercase();
                    if !word.is_empty() {
                        *word_counts.entry(word.clone()).or_insert(0) += 1;
                    }

                    start = end;
                }
                line.clear();
            }
            Err(_) => {
                println!("ERR");
                return;
            }
        }
    }

    // Convert to a vector of tuples for sorting
    let mut word_counts_vec: Vec<(String, u32)> = word_counts
        .into_iter()
        .map(|(word, count)| (word, count))
        .collect();

    // Sort by count (descending) and then by word (ascending)
    word_counts_vec.sort_by(|a, b| {
        b.1.cmp(&a.1)
            .then_with(|| a.0.cmp(&b.0))
    });

    // Print up to k words
    for (word, count) in word_counts_vec.into_iter().take(k) {
        println!("{} {}", word, count);
    }
}

fn is_word_char(byte: u8) -> bool {
    matches!(byte, b'a'..=b'z' | b'0'..=b'9' | b'A'..=b'Z')
}
