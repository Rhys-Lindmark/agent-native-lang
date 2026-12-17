use std::cmp::Ordering;
use std::io::{self, BufRead, Write};

#[derive(Clone)]
enum Ident {
    Num(Vec<u8>), // digits without leading zero (or "0")
    Alnum(String),
}

#[derive(Clone)]
struct Version {
    major: Vec<u8>,
    minor: Vec<u8>,
    patch: Vec<u8>,
    pre: Option<Vec<Ident>>,
    original: String,
}

fn is_digit(c: u8) -> bool {
    c.is_ascii_digit()
}

fn is_ident_char(c: u8) -> bool {
    c.is_ascii_alphanumeric() || c == b'-'
}

fn parse_number(s: &[u8]) -> Option<Vec<u8>> {
    if s.is_empty() {
        return None;
    }
    if s.len() > 30 {
        return None;
    }
    for &c in s {
        if !is_digit(c) {
            return None;
        }
    }
    if s.len() > 1 && s[0] == b'0' {
        return None;
    }
    Some(s.to_vec())
}

fn parse_identifiers(s: &[u8], prerelease: bool) -> Option<Vec<Ident>> {
    if s.is_empty() {
        return None;
    }
    let mut result = Vec::new();
    let mut start = 0;
    let bytes = s;
    for i in 0..=bytes.len() {
        if i == bytes.len() || bytes[i] == b'.' {
            let part = &bytes[start..i];
            if part.is_empty() {
                return None;
            }
            for &c in part {
                if !is_ident_char(c) {
                    return None;
                }
            }
            let all_digits = part.iter().all(|&c| is_digit(c));
            if all_digits {
                if prerelease && part.len() > 1 && part[0] == b'0' {
                    return None;
                }
                result.push(Ident::Num(part.to_vec()));
            } else {
                result.push(Ident::Alnum(String::from_utf8_lossy(part).into_owned()));
            }
            start = i + 1;
        }
    }
    Some(result)
}

fn parse_version(line: &str) -> Option<Version> {
    let bytes = line.as_bytes();
    let mut i = 0;
    let n = bytes.len();

    // parse major
    let start = i;
    while i < n && is_digit(bytes[i]) {
        i += 1;
    }
    if i == start || i >= n || bytes[i] != b'.' {
        return None;
    }
    let major = parse_number(&bytes[start..i])?;
    i += 1;

    // parse minor
    let start = i;
    while i < n && is_digit(bytes[i]) {
        i += 1;
    }
    if i == start || i >= n || bytes[i] != b'.' {
        return None;
    }
    let minor = parse_number(&bytes[start..i])?;
    i += 1;

    // parse patch
    let start = i;
    while i < n && is_digit(bytes[i]) {
        i += 1;
    }
    if i == start {
        return None;
    }
    let patch = parse_number(&bytes[start..i])?;

    let mut pre: Option<Vec<Ident>> = None;

    if i < n && bytes[i] == b'-' {
        i += 1;
        let start = i;
        while i < n && bytes[i] != b'+' {
            i += 1;
        }
        let pre_bytes = &bytes[start..i];
        pre = Some(parse_identifiers(pre_bytes, true)?);
    }

    if i < n && bytes[i] == b'+' {
        i += 1;
        let start = i;
        while i < n {
            i += 1;
        }
        let build_bytes = &bytes[start..i];
        parse_identifiers(build_bytes, false)?;
    }

    if i != n {
        return None;
    }

    Some(Version {
        major,
        minor,
        patch,
        pre,
        original: line.to_string(),
    })
}

fn cmp_num(a: &[u8], b: &[u8]) -> Ordering {
    if a.len() != b.len() {
        return a.len().cmp(&b.len());
    }
    a.cmp(b)
}

fn cmp_ident(a: &Ident, b: &Ident) -> Ordering {
    match (a, b) {
        (Ident::Num(x), Ident::Num(y)) => cmp_num(x, y),
        (Ident::Num(_), Ident::Alnum(_)) => Ordering::Less,
        (Ident::Alnum(_), Ident::Num(_)) => Ordering::Greater,
        (Ident::Alnum(x), Ident::Alnum(y)) => x.cmp(y),
    }
}

fn cmp_pre(a: &Option<Vec<Ident>>, b: &Option<Vec<Ident>>) -> Ordering {
    match (a, b) {
        (None, None) => Ordering::Equal,
        (None, Some(_)) => Ordering::Greater,
        (Some(_), None) => Ordering::Less,
        (Some(x), Some(y)) => {
            let min_len = x.len().min(y.len());
            for i in 0..min_len {
                let o = cmp_ident(&x[i], &y[i]);
                if o != Ordering::Equal {
                    return o;
                }
            }
            x.len().cmp(&y.len())
        }
    }
}

fn cmp_version(a: &Version, b: &Version) -> Ordering {
    let o = cmp_num(&a.major, &b.major);
    if o != Ordering::Equal {
        return o;
    }
    let o = cmp_num(&a.minor, &b.minor);
    if o != Ordering::Equal {
        return o;
    }
    let o = cmp_num(&a.patch, &b.patch);
    if o != Ordering::Equal {
        return o;
    }
    cmp_pre(&a.pre, &b.pre)
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut valid: Vec<Version> = Vec::new();
    let mut invalid = 0usize;

    for line_result in stdin.lock().lines() {
        let line = match line_result {
            Ok(l) => l,
            Err(_) => break,
        };
        if line.is_empty() {
            continue;
        }
        match parse_version(&line) {
            Some(v) => valid.push(v),
            None => invalid += 1,
        }
    }

    valid.sort_by(|a, b| cmp_version(a, b));

    for v in &valid {
        let _ = writeln!(out, "{}", v.original);
    }
    let _ = writeln!(out, "invalid {}", invalid);
}
