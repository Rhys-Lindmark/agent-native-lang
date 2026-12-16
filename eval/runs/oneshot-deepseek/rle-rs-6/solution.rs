use std::io::{self, BufRead, Write};

fn encode(s: &[u8]) -> String {
    let mut out = String::new();
    let mut i = 0;
    while i < s.len() {
        let c = s[i];
        let mut j = i + 1;
        while j < s.len() && s[j] == c {
            j += 1;
        }
        let count = j - i;
        out.push_str(&count.to_string());
        out.push(c as char);
        i = j;
    }
    out
}

fn decode(s: &[u8]) -> Option<String> {
    let mut out = String::new();
    let mut i = 0;
    while i < s.len() {
        // parse count
        let start = i;
        while i < s.len() && s[i].is_ascii_digit() {
            i += 1;
        }
        if i == start {
            return None; // no digits
        }
        // no leading zeros
        if s[start] == b'0' {
            return None;
        }
        // count must be >= 1 (first digit is nonzero so it's >= 1)
        if i >= s.len() {
            return None; // missing letter
        }
        let letter = s[i];
        if !letter.is_ascii_alphabetic() {
            return None;
        }
        i += 1;
        // parse count into usize, guarding overflow
        let mut count: usize = 0;
        for &d in &s[start..i - 1] {
            let digit = (d - b'0') as usize;
            count = count.checked_mul(10)?.checked_add(digit)?;
        }
        // cap to avoid huge allocations; bound by reasonable limit
        // If count is enormous, we can't allocate; treat as ERR only if overflow,
        // otherwise we must produce output. To stay safe, cap at a large value.
        // But task requires correctness; use checked and limit.
        if count > 100_000_000 {
            return None;
        }
        for _ in 0..count {
            out.push(letter as char);
        }
    }
    Some(out)
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };
        if line.is_empty() {
            continue;
        }
        let bytes = line.as_bytes();
        if bytes.len() < 2 || bytes[1] != b' ' {
            // malformed command line; per spec only E/D exist, but be safe
            continue;
        }
        let cmd = bytes[0];
        let rest = &bytes[2..];
        match cmd {
            b'E' => {
                let enc = encode(rest);
                let _ = writeln!(out, "{}", enc);
            }
            b'D' => {
                match decode(rest) {
                    Some(dec) => {
                        let _ = writeln!(out, "{}", dec);
                    }
                    None => {
                        let _ = writeln!(out, "ERR");
                    }
                }
            }
            _ => {
                // unknown command: skip
                continue;
            }
        }
    }
}
