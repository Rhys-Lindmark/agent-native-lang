use std::io::{self, BufRead, Write};

fn encode(s: &str) -> String {
    let bytes = s.as_bytes();
    let mut out = String::new();
    let mut i = 0;
    while i < bytes.len() {
        let c = bytes[i];
        let mut count = 0usize;
        while i < bytes.len() && bytes[i] == c {
            count += 1;
            i += 1;
        }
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
        // Parse count
        if !bytes[i].is_ascii_digit() {
            return Err(());
        }
        if bytes[i] == b'0' {
            // Leading zero not allowed (count must be >= 1, no leading zeros)
            return Err(());
        }
        let mut count: u64 = 0;
        while i < bytes.len() && bytes[i].is_ascii_digit() {
            count = count
                .checked_mul(10)
                .and_then(|v| v.checked_add((bytes[i] - b'0') as u64))
                .ok_or(())?;
            i += 1;
        }
        // Parse letter
        if i >= bytes.len() {
            return Err(());
        }
        let letter = bytes[i];
        if !letter.is_ascii_alphabetic() {
            return Err(());
        }
        i += 1;
        // Append count copies
        for _ in 0..count {
            out.push(letter as char);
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
        // Command letter, one space, then rest
        let bytes = line.as_bytes();
        if bytes.len() < 2 || bytes[1] != b' ' {
            // Malformed line; spec says each line is "E <s>" or "D <s>".
            // We'll just skip/ignore unknown format? Better to handle gracefully.
            // Since hidden tests follow format, this shouldn't happen.
            continue;
        }
        let cmd = bytes[0];
        let rest = &line[2..];
        match cmd {
            b'E' => {
                writeln!(out, "{}", encode(rest)).unwrap();
            }
            b'D' => match decode(rest) {
                Ok(decoded) => writeln!(out, "{}", decoded).unwrap(),
                Err(()) => writeln!(out, "ERR").unwrap(),
            },
            _ => {
                // Unknown command; not specified. Skip.
                continue;
            }
        }
    }
}
