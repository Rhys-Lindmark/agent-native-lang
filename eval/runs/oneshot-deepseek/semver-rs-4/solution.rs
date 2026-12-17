use std::io::{self, Read, Write};
use std::cmp::Ordering;

#[derive(Clone)]
struct Version {
    original: String,
    major: Vec<u8>, // digits as bytes, no leading zero
    minor: Vec<u8>,
    patch: Vec<u8>,
    prerelease: Option<Vec<Ident>>,
}

#[derive(Clone)]
enum Ident {
    Numeric(Vec<u8>),
    Alnum(String),
}

fn parse_num(s: &[u8]) -> Option<Vec<u8>> {
    if s.is_empty() {
        return None;
    }
    for &b in s {
        if !b.is_ascii_digit() {
            return None;
        }
    }
    if s.len() > 1 && s[0] == b'0' {
        return None;
    }
    Some(s.to_vec())
}

fn is_ident_char(b: u8) -> bool {
    b.is_ascii_alphanumeric() || b == b'-'
}

fn parse_ident(s: &[u8], is_prerelease: bool) -> Option<Ident> {
    if s.is_empty() {
        return None;
    }
    let mut all_digits = true;
    for &b in s {
        if !is_ident_char(b) {
            return None;
        }
        if !b.is_ascii_digit() {
            all_digits = false;
        }
    }
    if all_digits {
        if is_prerelease && s.len() > 1 && s[0] == b'0' {
            return None;
        }
        Some(Ident::Numeric(s.to_vec()))
    } else {
        Some(Ident::Alnum(String::from_utf8(s.to_vec()).unwrap()))
    }
}

fn parse_idents(s: &[u8], is_prerelease: bool) -> Option<Vec<Ident>> {
    let mut result = Vec::new();
    let mut start = 0;
    for i in 0..=s.len() {
        if i == s.len() || s[i] == b'.' {
            let part = &s[start..i];
            let id = parse_ident(part, is_prerelease)?;
            result.push(id);
            start = i + 1;
        }
    }
    Some(result)
}

fn parse_version(line: &str) -> Option<Version> {
    let bytes = line.as_bytes();
    // Find end of core (before - or +)
    let mut i = 0;
    let mut core_end = bytes.len();
    while i < bytes.len() {
        if bytes[i] == b'-' || bytes[i] == b'+' {
            core_end = i;
            break;
        }
        i += 1;
    }
    let core = &bytes[..core_end];
    // Split core by '.'
    let mut parts: Vec<&[u8]> = Vec::new();
    let mut start = 0;
    for j in 0..=core.len() {
        if j == core.len() || core[j] == b'.' {
            parts.push(&core[start..j]);
            start = j + 1;
        }
    }
    if parts.len() != 3 {
        return None;
    }
    let major = parse_num(parts[0])?;
    let minor = parse_num(parts[1])?;
    let patch = parse_num(parts[2])?;

    let mut rest = &bytes[core_end..];
    let mut prerelease: Option<Vec<Ident>> = None;
    if !rest.is_empty() && rest[0] == b'-' {
        rest = &rest[1..];
        // find '+' or end
        let mut pre_end = rest.len();
        for (k, &b) in rest.iter().enumerate() {
            if b == b'+' {
                pre_end = k;
                break;
            }
        }
        let pre = &rest[..pre_end];
        prerelease = Some(parse_idents(pre, true)?);
        rest = &rest[pre_end..];
    }
    if !rest.is_empty() && rest[0] == b'+' {
        rest = &rest[1..];
        parse_idents(rest, false)?;
        rest = &rest[rest.len()..];
    }
    if !rest.is_empty() {
        return None;
    }

    Some(Version {
        original: line.to_string(),
        major,
        minor,
        patch,
        prerelease,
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
        (Ident::Numeric(x), Ident::Numeric(y)) => cmp_num(x, y),
        (Ident::Numeric(_), Ident::Alnum(_)) => Ordering::Less,
        (Ident::Alnum(_), Ident::Numeric(_)) => Ordering::Greater,
        (Ident::Alnum(x), Ident::Alnum(y)) => x.as_bytes().cmp(y.as_bytes()),
    }
}

fn cmp_prerelease(a: &Option<Vec<Ident>>, b: &Option<Vec<Ident>>) -> Ordering {
    match (a, b) {
        (None, None) => Ordering::Equal,
        (None, Some(_)) => Ordering::Greater,
        (Some(_), None) => Ordering::Less,
        (Some(x), Some(y)) => {
            let n = x.len().min(y.len());
            for i in 0..n {
                let c = cmp_ident(&x[i], &y[i]);
                if c != Ordering::Equal {
                    return c;
                }
            }
            x.len().cmp(&y.len())
        }
    }
}

fn cmp_version(a: &Version, b: &Version) -> Ordering {
    let c = cmp_num(&a.major, &b.major);
    if c != Ordering::Equal {
        return c;
    }
    let c = cmp_num(&a.minor, &b.minor);
    if c != Ordering::Equal {
        return c;
    }
    let c = cmp_num(&a.patch, &b.patch);
    if c != Ordering::Equal {
        return c;
    }
    cmp_prerelease(&a.prerelease, &b.prerelease)
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut valid: Vec<Version> = Vec::new();
    let mut invalid = 0usize;

    for line in input.lines() {
        if line.is_empty() {
            continue;
        }
        match parse_version(line) {
            Some(v) => valid.push(v),
            None => invalid += 1,
        }
    }

    valid.sort_by(|a, b| cmp_version(a, b));

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for v in &valid {
        writeln!(out, "{}", v.original).unwrap();
    }
    writeln!(out, "invalid {}", invalid).unwrap();
}
