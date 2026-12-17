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
        let count = j - i;
        out.push_str(&count.to_string());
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
        // parse count
        if !bytes[i].is_ascii_digit() {
            return Err(());
        }
        if bytes[i] == b'0' {
            return Err(());
        }
        let mut count: u64 = 0;
        while i < bytes.len() && bytes[i].is_ascii_digit() {
            let d = (bytes[i] - b'0') as u64;
            count = count.checked_mul(10).ok_or(())?;
            count = count.checked_add(d).ok_or(())?;
            i += 1;
        }
        if i >= bytes.len() {
            return Err(());
        }
        let c = bytes[i];
        if !c.is_ascii_alphabetic() {
            return Err(());
        }
        i += 1;
        // push count times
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
        let mut chars = line.chars();
        let cmd = match chars.next() {
            Some(c) => c,
            None => continue,
        };
        let rest = chars.as_str();
        // rest should start with a space
        let arg = if let Some(stripped) = rest.strip_prefix(' ') {
            stripped
        } else {
            // malformed command line; treat as ERR for D, empty for E? 
            // Task says format is `E <s>` or `D <s>`. If not, we still handle gracefully.
            // We'll treat missing space as empty arg.
            ""
        };
        match cmd {
            'E' => {
                let encoded = encode(arg);
                writeln!(out, "{}", encoded).unwrap();
            }
            'D' => match decode(arg) {
                Ok(decoded) => {
                    writeln!(out, "{}", decoded).unwrap();
                }
                Err(_) => {
                    writeln!(out, "ERR").unwrap();
                }
            },
            _ => {
                // Unknown command: skip? Task doesn't specify. We'll skip.
                continue;
            }
        }
    }
}
