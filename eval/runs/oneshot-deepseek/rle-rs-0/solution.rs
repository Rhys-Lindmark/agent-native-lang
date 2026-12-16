use std::io::{self, Read, Write};

fn encode(s: &str) -> String {
    let mut out = String::new();
    let bytes = s.as_bytes();
    let mut i = 0;
    while i < bytes.len() {
        let c = bytes[i];
        let mut j = i;
        while j < bytes.len() && bytes[j] == c {
            j += 1;
        }
        out.push_str(&(j - i).to_string());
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
        // parse count: digits, first digit 1-9, then 0-9
        let start = i;
        if !bytes[i].is_ascii_digit() {
            return None;
        }
        if bytes[i] == b'0' {
            return None;
        }
        i += 1;
        while i < bytes.len() && bytes[i].is_ascii_digit() {
            i += 1;
        }
        let count_str = &s[start..i];
        let count: u64 = count_str.parse().ok()?;
        // letter
        if i >= bytes.len() {
            return None;
        }
        let letter = bytes[i];
        if !letter.is_ascii_alphabetic() {
            return None;
        }
        i += 1;
        // build
        for _ in 0..count {
            out.push(letter as char);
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
        // Handle possible trailing \r
        let line = line.strip_suffix('\r').unwrap_or(line);
        if line.is_empty() {
            continue;
        }
        if line.len() >= 2 && (line.as_bytes()[1] == b' ') {
            let cmd = line.as_bytes()[0];
            let rest = &line[2..];
            match cmd {
                b'E' => {
                    writeln!(out, "{}", encode(rest)).unwrap();
                }
                b'D' => match decode(rest) {
                    Some(decoded) => writeln!(out, "{}", decoded).unwrap(),
                    None => writeln!(out, "ERR").unwrap(),
                },
                _ => {
                    // Not specified; treat as invalid command, skip or ERR?
                    // Task says each input line is E or D. Skip otherwise.
                }
            }
        }
    }
}
