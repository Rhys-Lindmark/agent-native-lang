use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    // Split first line as k
    let mut lines = input.splitn(2, '\n');
    let first = lines.next().unwrap_or("");
    let k: usize = match first.trim().parse() {
        Ok(v) => v,
        Err(_) => {
            println!("ERR");
            return;
        }
    };
    let text = lines.next().unwrap_or("");

    use std::collections::HashMap;
    let mut counts: HashMap<Vec<u8>, u64> = HashMap::new();

    let bytes = text.as_bytes();
    let mut i = 0;
    let n = bytes.len();
    while i < n {
        let b = bytes[i];
        if b.is_ascii_alphanumeric() {
            let start = i;
            while i < n && bytes[i].is_ascii_alphanumeric() {
                i += 1;
            }
            let mut word: Vec<u8> = bytes[start..i].to_vec();
            for c in word.iter_mut() {
                if c.is_ascii_uppercase() {
                    *c = c.to_ascii_lowercase();
                }
            }
            *counts.entry(word).or_insert(0) += 1;
        } else {
            i += 1;
        }
    }

    let mut entries: Vec<(Vec<u8>, u64)> = counts.into_iter().collect();
    entries.sort_by(|a, b| {
        b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0))
    });

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for (word, count) in entries.into_iter().take(k) {
        let _ = out.write_all(&word);
        let _ = write!(out, " {}\n", count);
    }
}
