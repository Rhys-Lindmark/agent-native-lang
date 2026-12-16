use std::io::{self, BufRead, Write};

fn encode(s: &str) -> String {
    let bytes = s.as_bytes();
    let mut out = String::new();
    let mut i = 0;
    while i < bytes.len() {
        let c = bytes[i];
        let start = i;
        while i < bytes.len() && bytes[i] == c {
            i += 1;
        }
        let count = i - start;
        out.push_str(&count.to_string());
        out.push(c as char);
    }
    out
}

fn decode(s: &str) -> Result<String, ()> {
    let bytes = s.as_bytes();
    let mut out = String::new();
    let mut i = 0;
    while i < bytes.len() {
        // Parse count: must start with digit 1-9, then digits
        if !bytes[i].is_ascii_digit() {
            return Err(());
        }
        if bytes[i] == b'0' {
            return Err(());
        }
        let start = i;
        while i < bytes.len() && bytes[i].is_ascii_digit() {
            i += 1;
        }
        let count_str = std::str::from_utf8(&bytes[start..i]).map_err(|_| ())?;
        let count: u64 = count_str.parse().map_err(|_| ())?;
        if i >= bytes.len() {
            return Err(());
        }
        let c = bytes[i];
        if !c.is_ascii_alphabetic() {
            return Err(());
        }
        i += 1;
        // Append count copies
        let ch = c as char;
        // Guard against absurd sizes? Task doesn't require, but to avoid OOM we just try.
        for _ in 0..count {
            out.push(ch);
        }
    }
    Ok(out)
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
        if line.len() >= 2 && line.as_bytes()[1] == b' ' {
            let cmd = line.as_bytes()[0];
            let rest = &line[2..];
            match cmd {
                b'E' => {
                    // Validate: only letters allowed? Task says input s contains only letters.
                    // We'll assume valid per task, but be safe: if invalid, still encode? Task says contains only letters.
                    let encoded = encode(rest);
                    let _ = writeln!(out, "{}", encoded);
                }
                b'D' => {
                    match decode(rest) {
                        Ok(decoded) => {
                            let _ = writeln!(out, "{}", decoded);
                        }
                        Err(_) => {
                            let _ = writeln!(out, "ERR");
                        }
                    }
                }
                _ => {
                    // Unknown command: task doesn't specify. Treat as ERR? Or skip?
                    // Task says each input line is `E <s>` or `D <s>`. Assume well-formed.
                    // For safety, print ERR.
                    let _ = writeln!(out, "ERR");
                }
            }
        } else {
            // Line not matching format: skip or ERR? Task says skip completely empty lines only.
            // Assume well-formed input; but handle gracefully with ERR.
            let _ = writeln!(out, "ERR");
        }
    }
}
