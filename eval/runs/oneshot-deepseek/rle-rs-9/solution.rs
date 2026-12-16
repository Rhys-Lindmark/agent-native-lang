use std::io::{self, BufRead, Write};

fn encode(s: &str) -> String {
    let bytes = s.as_bytes();
    let mut out = String::new();
    let mut i = 0;
    while i < bytes.len() {
        let c = bytes[i];
        let mut j = i;
        while j < bytes.len() && bytes[j] == c {
            j += 1;
        }
        let count = j - i;
        out.push_str(&count.to_string());
        out.push(c as char);
        i = j;
    }
    out
}

fn decode(s: &str) -> Option<String> {
    let bytes = s.as_bytes();
    let mut out = String::new();
    let mut i = 0;
    while i < bytes.len() {
        // must have at least one digit
        if !bytes[i].is_ascii_digit() {
            return None;
        }
        // no leading zero
        if bytes[i] == b'0' {
            return None;
        }
        let start = i;
        while i < bytes.len() && bytes[i].is_ascii_digit() {
            i += 1;
        }
        let count_str = std::str::from_utf8(&bytes[start..i]).ok()?;
        let count: usize = count_str.parse().ok()?;
        // must have a letter next
        if i >= bytes.len() {
            return None;
        }
        let c = bytes[i];
        if !c.is_ascii_alphabetic() {
            return None;
        }
        i += 1;
        for _ in 0..count {
            out.push(c as char);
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
        let mut chars = line.chars();
        let cmd = match chars.next() {
            Some(c) => c,
            None => continue,
        };
        let rest = chars.as_str();
        let arg = if rest.starts_with(' ') { &rest[1..] } else { "" };
        // Actually we need to handle: command letter, one space, then rest.
        // If line doesn't match that format, treat accordingly.
        match cmd {
            'E' => {
                let result = encode(arg);
                let _ = writeln!(out, "{}", result);
            }
            'D' => {
                match decode(arg) {
                    Some(s) => {
                        let _ = writeln!(out, "{}", s);
                    }
                    None => {
                        let _ = writeln!(out, "ERR");
                    }
                }
            }
            _ => {
                // Not specified; but shouldn't occur in tests. Output ERR for safety on D-like? Just skip.
                let _ = writeln!(out, "ERR");
            }
        }
    }
}
