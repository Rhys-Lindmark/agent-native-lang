use std::io::{self, Read, Write};

fn encode(s: &[u8]) -> Vec<u8> {
    let mut out = Vec::new();
    let mut i = 0;
    while i < s.len() {
        let c = s[i];
        let mut j = i + 1;
        while j < s.len() && s[j] == c {
            j += 1;
        }
        let count = j - i;
        let mut digits = Vec::new();
        let mut n = count;
        if n == 0 {
            digits.push(b'0');
        } else {
            while n > 0 {
                digits.push(b'0' + (n % 10) as u8);
                n /= 10;
            }
            digits.reverse();
        }
        out.extend_from_slice(&digits);
        out.push(c);
        i = j;
    }
    out
}

fn decode(s: &[u8]) -> Option<Vec<u8>> {
    let mut out = Vec::new();
    let mut i = 0;
    while i < s.len() {
        let start = i;
        while i < s.len() && s[i].is_ascii_digit() {
            i += 1;
        }
        if i == start {
            return None;
        }
        if s[start] == b'0' {
            return None;
        }
        let mut count: u64 = 0;
        for &d in &s[start..i] {
            count = count.checked_mul(10)?.checked_add((d - b'0') as u64)?;
            if count > 100_000_000 {
                return None;
            }
        }
        if i >= s.len() {
            return None;
        }
        let c = s[i];
        if !c.is_ascii_alphabetic() {
            return None;
        }
        i += 1;
        for _ in 0..count {
            out.push(c);
        }
    }
    Some(out)
}

fn main() {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).unwrap();
    let mut stdout = io::BufWriter::new(io::stdout());
    for line in input.split(|&b| b == b'\n') {
        let line = if line.last() == Some(&b'\r') {
            &line[..line.len() - 1]
        } else {
            line
        };
        if line.is_empty() {
            continue;
        }
        if line.len() < 2 || line[1] != b' ' {
            continue;
        }
        let cmd = line[0];
        let arg = &line[2..];
        match cmd {
            b'E' => {
                let enc = encode(arg);
                stdout.write_all(&enc).unwrap();
                stdout.write_all(b"\n").unwrap();
            }
            b'D' => {
                match decode(arg) {
                    Some(dec) => {
                        stdout.write_all(&dec).unwrap();
                        stdout.write_all(b"\n").unwrap();
                    }
                    None => {
                        stdout.write_all(b"ERR\n").unwrap();
                    }
                }
            }
            _ => {}
        }
    }
    stdout.flush().unwrap();
}
