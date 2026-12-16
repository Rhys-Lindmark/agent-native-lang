use std::io::{self, Read};
use std::collections::HashMap;

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Split first line as k
    let mut lines = input.splitn(2, '\n');
    let first_line = lines.next().unwrap_or("");
    let k: usize = first_line.trim().parse().unwrap_or(0);
    let text = lines.next().unwrap_or("");

    let mut counts: HashMap<Vec<u8>, usize> = HashMap::new();
    let mut current: Vec<u8> = Vec::new();

    for &b in text.as_bytes() {
        let c = if b.is_ascii_uppercase() { b + 32 } else { b };
        if (b'a'..=b'z').contains(&c) || (b'0'..=b'9').contains(&c) {
            current.push(c);
        } else {
            if !current.is_empty() {
                *counts.entry(std::mem::take(&mut current)).or_insert(0) += 1;
            }
        }
    }
    if !current.is_empty() {
        *counts.entry(current).or_insert(0) += 1;
    }

    let mut entries: Vec<(Vec<u8>, usize)> = counts.into_iter().collect();
    entries.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));

    let mut out = String::new();
    for (word, count) in entries.into_iter().take(k) {
        out.push_str(std::str::from_utf8(&word).unwrap());
        out.push(' ');
        out.push_str(&count.to_string());
        out.push('\n');
    }
    print!("{}", out);
}
