use std::io::{self, Read, Write};

fn encode(s: &str) -> String {
    let bytes = s.as_bytes();
    let mut out = String::new();
    let mut i = 0;
    while i < bytes.len() {
        let c = bytes[i];
        let mut j = i + 1;
        while j < bytes.len() && bytes[j] == c {
            j += 1;
        }
        out.push_str(&(j - i).to_string());
        out.push(c as char);
        i = j;
    }
    out
}

fn decode(s: &str) -> Result<String, ()> {
    let bytes = s.as_bytes();
    let mut out = String::new();
    let mut i = 0;
    while i < bytes.len() {
        let start = i;
        while i < bytes.len() && bytes[i].is_ascii_digit() {
            i += 1;
        }
        if i == start {
            return Err(());
        }
        // no leading zeros
        if bytes[start] == b'0' {
            return Err(());
        }
        // parse count
        let mut count: u64 = 0;
        for &b in &bytes[start..i] {
            count = count.checked_mul(10).ok_or(())?;
            count = count.checked_add((b - b'0') as u64).ok_or(())?;
        }
        // must have a letter
        if i >= bytes.len() {
            return Err(());
        }
        let c = bytes[i];
        if !c.is_ascii_alphabetic() {
            return Err(());
        }
        i += 1;
        // guard against absurd allocations
        let total = out.len() as u64 + count;
        if total > (1u64 << 32) {
            return Err(());
        }
        for _ in 0..count {
            out.push(c as char);
        }
    }
    Ok(out)
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in input.split('\n') {
        let line = line.strip_suffix('\r').unwrap_or(line);
        if line.is_empty() {
            continue;
        }
        let bytes = line.as_bytes();
        if bytes.len() < 2 || bytes[1] != b' ' {
            if bytes[0] == b'E' && bytes.len() == 1 {
                // "E" with no space: treat as invalid? Task says format is `E <s>`.
                // Skip malformed lines silently? We'll treat as invalid command.
                writeln!(out, "ERR").unwrap();
            } else if bytes[0] == b'D' && bytes.len() == 1 {
                writeln!(out, "ERR").unwrap();
            } else {
                writeln!(out, "ERR").unwrap();
            }
            continue;
        }
        let cmd = bytes[0];
        let rest = &line[2..];
        match cmd {
            b'E' => {
                // validate: only ascii letters
                if rest.bytes().all(|b| b.is_ascii_alphabetic()) {
                    writeln!(out, "{}", encode(rest)).unwrap();
                } else {
                    writeln!(out, "ERR").unwrap();
                }
            }
            b'D' => match decode(rest) {
                Ok(s) => writeln!(out, "{}", s).unwrap(),
                Err(()) => writeln!(out, "ERR").unwrap(),
            },
            _ => {
                writeln!(out, "ERR").unwrap();
            }
        }
    }
}
