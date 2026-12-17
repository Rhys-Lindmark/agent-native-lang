use std::io::{self, Read, Write};
use std::collections::HashMap;

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    // Split first line for k, rest is text
    let mut lines = input.splitn(2, '\n');
    let first_line = lines.next().unwrap_or("");
    let text = lines.next().unwrap_or("");

    let k: usize = match first_line.trim().parse::<usize>() {
        Ok(v) if v <= 1000 => v,
        _ => {
            println!("ERR");
            return;
        }
    };

    let mut counts: HashMap<Vec<u8>, u64> = HashMap::new();
    let bytes = text.as_bytes();
    let mut i = 0;
    let n = bytes.len();
    while i < n {
        // skip separators
        while i < n && !is_word_char(bytes[i]) {
            i += 1;
        }
        if i >= n {
            break;
        }
        let start = i;
        while i < n && is_word_char(bytes[i]) {
            i += 1;
        }
        let mut word: Vec<u8> = bytes[start..i].to_vec();
        for b in word.iter_mut() {
            if *b >= b'A' && *b <= b'Z' {
                *b = *b - b'A' + b'a';
            }
        }
        *counts.entry(word).or_insert(0) += 1;
    }

    let mut entries: Vec<(Vec<u8>, u64)> = counts.into_iter().collect();
    entries.sort_by(|a, b| {
        if a.1 != b.1 {
            b.1.cmp(&a.1)
        } else {
            a.0.cmp(&b.0)
        }
    });

    let stdout = io::stdout();
    let mut out = stdout.lock();
    for (word, count) in entries.iter().take(k) {
        let _ = out.write_all(word);
        let _ = out.write_all(b" ");
        let _ = out.write_all(count.to_string().as_bytes());
        let _ = out.write_all(b"\n");
    }
}

fn is_word_char(b: u8) -> bool {
    (b >= b'a' && b <= b'z') || (b >= b'A' && b <= b'Z') || (b >= b'0' && b <= b'9')
}
