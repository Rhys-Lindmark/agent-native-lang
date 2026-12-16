use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Split into first line (k) and the rest.
    let mut lines = input.splitn(2, '\n');
    let first_line = lines.next().unwrap_or("");
    let k: usize = first_line.trim().parse().unwrap_or(0);
    let rest = lines.next().unwrap_or("");

    // Count words.
    use std::collections::HashMap;
    let mut counts: HashMap<Vec<u8>, u64> = HashMap::new();

    let bytes = rest.as_bytes();
    let mut current: Vec<u8> = Vec::new();

    let mut flush = |current: &mut Vec<u8>, counts: &mut HashMap<Vec<u8>, u64>| {
        if !current.is_empty() {
            *counts.entry(current.clone()).or_insert(0) += 1;
            current.clear();
        }
    };

    for &b in bytes {
        let is_word_char = (b >= b'a' && b <= b'z') || (b >= b'0' && b <= b'9')
            || (b >= b'A' && b <= b'Z');
        if is_word_char {
            let lower = if b >= b'A' && b <= b'Z' { b + 32 } else { b };
            current.push(lower);
        } else {
            flush(&mut current, &mut counts);
        }
    }
    flush(&mut current, &mut counts);

    // Collect and sort.
    let mut entries: Vec<(Vec<u8>, u64)> = counts.into_iter().collect();
    entries.sort_by(|a, b| {
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });

    // Output.
    let mut out = String::new();
    for (word, count) in entries.into_iter().take(k) {
        out.push_str(&String::from_utf8_lossy(&word));
        out.push(' ');
        out.push_str(&count.to_string());
        out.push('\n');
    }
    print!("{}", out);
}
