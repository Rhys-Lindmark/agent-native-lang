use std::collections::HashMap;
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines().map(|l| l.unwrap());

    let k_line = lines.next().expect("");
    let k = match k_line.trim().parse::<usize>() {
        Ok(n) if n <= 1000 => n,
        _ => {
            println!("ERR");
            return;
        }
    };

    let mut word_counts: HashMap<Vec<u8>, usize> = HashMap::new();

    for line in lines {
        let mut word = Vec::new();
        for b in line.bytes() {
            match b {
                b'A'..=b'Z' => word.push(b.to_ascii_lowercase()),
                b'a'..=b'z' | b'0'..=b'9' => word.push(b),
                _ => {
                    if !word.is_empty() {
                        *word_counts.entry(word).or_insert(0) += 1;
                        word = Vec::new();
                    }
                }
            }
        }
        if !word.is_empty() {
            *word_counts.entry(word).or_insert(0) += 1;
        }
    }

    let mut mut_counts: Vec<(Vec<u8>, usize)> = word_counts.into_iter().collect();
    mut_counts.sort_by(|a, b| {
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });

    let print_count = k.min(mut_counts.len());
    for (word, count) in mut_counts.into_iter().take(print_count) {
        println!("{} {}", String::from_utf8_lossy(&word), count);
    }
}
