use std::collections::HashMap;
use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    // Split into first line and the rest
    let mut lines = input.splitn(2, '\n');
    let k_str = match lines.next() {
        Some(s) => s.trim_end_matches('\r'),
        None => {
            println!("ERR");
            return;
        }
    };
    let text = lines.next().unwrap_or("");

    let k: usize = match k_str.parse::<usize>() {
        Ok(v) => v,
        Err(_) => {
            println!("ERR");
            return;
        }
    };

    // If k is 0, print nothing
    if k == 0 {
        return;
    }

    // Convert ASCII uppercase to lowercase
    let lower_text: String = text.chars().map(|c| {
        if c >= 'A' && c <= 'Z' {
            (c as u8 + 32) as char
        } else {
            c
        }
    }).collect();

    // Count words: maximal runs of [a-z0-9]
    let mut counts: HashMap<String, usize> = HashMap::new();
    let mut current_word = String::new();

    for ch in lower_text.chars() {
        if (ch >= 'a' && ch <= 'z') || (ch >= '0' && ch <= '9') {
            current_word.push(ch);
        } else {
            if !current_word.is_empty() {
                *counts.entry(current_word.clone()).or_insert(0) += 1;
                current_word.clear();
            }
        }
    }
    // Don't forget the last word if any
    if !current_word.is_empty() {
        *counts.entry(current_word).or_insert(0) += 1;
    }

    // Collect into vector for sorting
    let mut entries: Vec<(String, usize)> = counts.into_iter().collect();

    // Sort by count descending, then by word ascending (byte order)
    entries.sort_by(|a, b| {
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });

    // Print up to k entries
    for entry in entries.iter().take(k) {
        println!("{} {}", entry.0, entry.1);
    }
}
