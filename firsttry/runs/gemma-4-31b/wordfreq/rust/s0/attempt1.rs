use std::collections::BTreeMap;
use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    if let Err(_) = io::stdin().read_to_string(&mut input) {
        return;
    }

    let mut lines = input.lines();
    
    // Read k from the first line
    let k: usize = match lines.next() {
        Some(line) => line.trim().parse().unwrap_or(0),
        None => 0,
    };

    if k == 0 {
        return;
    }

    // Map to store word counts
    let mut counts: BTreeMap<String, usize> = BTreeMap::new();

    // Process the remaining text
    for line in lines {
        let mut current_word = String::new();
        for c in line.chars() {
            if c.is_ascii_alphanumeric() {
                // Convert A-Z to a-z, keep 0-9
                current_word.push(c.to_ascii_lowercase());
            } else {
                if !current_word.is_empty() {
                    *counts.entry(current_word.clone()).or_insert(0) += 1;
                    current_word.clear();
                }
            }
        }
        // Handle word at end of line
        if !current_word.is_empty() {
            *counts.entry(current_word).or_insert(0) += 1;
        }
    }

    // Convert BTreeMap to a Vector for sorting
    // BTreeMap already sorts by key (word) ascending.
    let mut word_list: Vec<(String, usize)> = counts.into_iter().collect();

    // Sort by count descending, then by word ascending (byte order)
    // Since we used BTreeMap, the words are already sorted ascending.
    // stable sort preserves the existing word order for equal counts.
    word_list.sort_by(|a, b| {
        b.1.cmp(&a.1) // Descending count
            .then_with(|| a.0.cmp(&b.0)) // Ascending word
    });

    // Print top k
    let limit = std::cmp::min(k, word_list.len());
    for i in 0..limit {
        println!("{} {}", word_list[i].0, word_list[i].1);
    }
}
