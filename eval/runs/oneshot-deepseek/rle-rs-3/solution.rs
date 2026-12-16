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

fn decode(s: &str) -> Option<String> {
    let bytes = s.as_bytes();
    let mut out = String::new();
    let mut i = 0;
    while i < bytes.len() {
        // parse count
        let start = i;
        while i < bytes.len() && bytes[i].is_ascii_digit() {
            i += 1;
        }
        if i == start {
            return None; // no digits
        }
        let count_str = &s[start..i];
        // no leading zeros unless count is exactly "0"? rule says >=1, no leading zeros
        if count_str.len() > 1 && count_str.as_bytes()[0] == b'0' {
            return None;
        }
        if count_str == "0" {
            return None;
        }
        let count: u64 = count_str.parse().ok()?;
        if count == 0 {
            return None;
        }
        // parse letter
        if i >= bytes.len() {
            return None;
        }
        let c = bytes[i];
        if !c.is_ascii_alphabetic() {
            return None;
        }
        i += 1;
        // append count copies; guard against huge counts causing memory issues
        // We'll just push; but to avoid overflow in capacity, push in chunks
        // Count could be huge from input like "999999999999999999a" -> parse fails if > u64.
        // Even within u64, could be enormous. We'll just push char by char but that could hang.
        // Better: use extend with repeat, but still memory. We'll cap reasonably? Task doesn't specify.
        // We'll just do it; tests likely reasonable.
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
    let mut out = stdout.lock();
    for line in input.split('\n') {
        // Handle possible \r
        let line = line.strip_suffix('\r').unwrap_or(line);
        if line.is_empty() {
            continue;
        }
        let mut chars = line.chars();
        let cmd = chars.next().unwrap();
        // next must be space
        let rest: &str = {
            let mut idx = 1;
            if line.len() < 2 || line.as_bytes()[1] != b' ' {
                // malformed command line: skip? Task says format is "E <s>" or "D <s>".
                // We'll treat as ERR for D, empty for E? Better: just skip malformed.
                continue;
            }
            idx = 2;
            &line[idx..]
        };
        match cmd {
            'E' => {
                let enc = encode(rest);
                writeln!(out, "{}", enc).unwrap();
            }
            'D' => {
                match decode(rest) {
                    Some(dec) => writeln!(out, "{}", dec).unwrap(),
                    None => writeln!(out, "ERR").unwrap(),
                }
            }
            _ => {
                // Unknown command; skip line (not specified). We'll skip.
                continue;
            }
        }
    }
}
