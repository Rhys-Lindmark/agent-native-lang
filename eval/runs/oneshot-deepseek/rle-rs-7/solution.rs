use std::io::{self, Read, Write};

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
        // parse count
        if !bytes[i].is_ascii_digit() {
            return Err(());
        }
        if bytes[i] == b'0' {
            // leading zero or zero count -> invalid
            return Err(());
        }
        let start = i;
        while i < bytes.len() && bytes[i].is_ascii_digit() {
            i += 1;
        }
        let count_str = std::str::from_utf8(&bytes[start..i]).map_err(|_| ())?;
        let count: usize = count_str.parse().map_err(|_| ())?;
        if i >= bytes.len() {
            return Err(());
        }
        let c = bytes[i];
        if !c.is_ascii_alphabetic() {
            return Err(());
        }
        i += 1;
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
        if line.len() >= 2 && line.as_bytes()[1] == b' ' {
            let cmd = line.as_bytes()[0];
            let rest = &line[2..];
            match cmd {
                b'E' => {
                    writeln!(out, "{}", encode(rest)).unwrap();
                }
                b'D' => match decode(rest) {
                    Ok(s) => writeln!(out, "{}", s).unwrap(),
                    Err(_) => writeln!(out, "ERR").unwrap(),
                },
                _ => {
                    // not specified; treat as invalid
                    writeln!(out, "ERR").unwrap();
                }
            }
        } else {
            // malformed line: not empty, but no "X " prefix
            writeln!(out, "ERR").unwrap();
        }
    }
}
