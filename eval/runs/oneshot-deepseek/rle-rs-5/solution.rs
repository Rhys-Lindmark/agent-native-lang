use std::io::{self, Read, Write};

fn encode(s: &str) -> String {
    let bytes = s.as_bytes();
    let mut out = String::new();
    let mut i = 0;
    while i < bytes.len() {
        let c = bytes[i];
        let mut count = 1;
        while i + count < bytes.len() && bytes[i + count] == c {
            count += 1;
        }
        out.push_str(&count.to_string());
        out.push(c as char);
        i += count;
    }
    out
}

fn decode(s: &str) -> Option<String> {
    let bytes = s.as_bytes();
    let mut out = String::new();
    let mut i = 0;
    while i < bytes.len() {
        // parse count
        if !bytes[i].is_ascii_digit() {
            return None;
        }
        if bytes[i] == b'0' {
            return None; // leading zero or zero count
        }
        let mut count: u64 = 0;
        while i < bytes.len() && bytes[i].is_ascii_digit() {
            count = count.checked_mul(10)?.checked_add((bytes[i] - b'0') as u64)?;
            i += 1;
        }
        if i >= bytes.len() {
            return None;
        }
        let c = bytes[i];
        if !c.is_ascii_alphabetic() {
            return None;
        }
        i += 1;
        // push count copies
        for _ in 0..count {
            out.push(c as char);
        }
    }
    Some(out)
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
        if bytes.len() >= 2 && bytes[1] == b' ' {
            let cmd = bytes[0];
            let rest = &line[2..];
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
                    let _ = writeln!(out, "ERR");
                }
            }
        } else {
            let _ = writeln!(out, "ERR");
        }
    }
}
