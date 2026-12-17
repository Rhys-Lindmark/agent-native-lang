use std::cmp::Ordering;
use std::io::{self, Read, Write};

#[derive(Clone, PartialEq, Eq)]
enum PreId {
    Num(Vec<u8>), // normalized numeric string without leading zeros (or "0")
    Alnum(String),
}

#[derive(Clone)]
struct Version {
    line: String,
    major: Vec<u8>,
    minor: Vec<u8>,
    patch: Vec<u8>,
    pre: Option<Vec<PreId>>,
}

fn is_alnum_dash(c: u8) -> bool {
    c.is_ascii_alphanumeric() || c == b'-'
}

fn parse_num(s: &[u8]) -> Option<Vec<u8>> {
    if s.is_empty() {
        return None;
    }
    if s.len() > 1 && s[0] == b'0' {
        return None;
    }
    for &c in s {
        if !c.is_ascii_digit() {
            return None;
        }
    }
    Some(s.to_vec())
}

fn parse_identifiers(s: &[u8], check_leading_zero: bool) -> Option<Vec<PreId>> {
    if s.is_empty() {
        return None;
    }
    let mut result = Vec::new();
    for part in s.split(|&c| c == b'.') {
        if part.is_empty() {
            return None;
        }
        for &c in part {
            if !is_alnum_dash(c) {
                return None;
            }
        }
        let all_digits = part.iter().all(|c| c.is_ascii_digit());
        if all_digits {
            if check_leading_zero && part.len() > 1 && part[0] == b'0' {
                return None;
            }
            result.push(PreId::Num(part.to_vec()));
        } else {
            result.push(PreId::Alnum(String::from_utf8(part.to_vec()).unwrap()));
        }
    }
    Some(result)
}

fn parse_version(line: &str) -> Option<Version> {
    let bytes = line.as_bytes();
    // Find '+' for build
    let (main_part, build_part) = match bytes.iter().position(|&c| c == b'+') {
        Some(pos) => (&bytes[..pos], Some(&bytes[pos + 1..])),
        None => (bytes, None),
    };
    if let Some(b) = build_part {
        if parse_identifiers(b, false).is_none() {
            return None;
        }
    }
    // Find '-' for prerelease
    let (core, pre_part) = match main_part.iter().position(|&c| c == b'-') {
        Some(pos) => (&main_part[..pos], Some(&main_part[pos + 1..])),
        None => (main_part, None),
    };
    let pre = if let Some(p) = pre_part {
        Some(parse_identifiers(p, true)?)
    } else {
        None
    };
    // Core: MAJOR.MINOR.PATCH
    let parts: Vec<&[u8]> = core.split(|&c| c == b'.').collect();
    if parts.len() != 3 {
        return None;
    }
    let major = parse_num(parts[0])?;
    let minor = parse_num(parts[1])?;
    let patch = parse_num(parts[2])?;
    Some(Version {
        line: line.to_string(),
        major,
        minor,
        patch,
        pre,
    })
}

fn cmp_num_str(a: &[u8], b: &[u8]) -> Ordering {
    if a.len() != b.len() {
        return a.len().cmp(&b.len());
    }
    a.cmp(b)
}

fn cmp_pre_id(a: &PreId, b: &PreId) -> Ordering {
    match (a, b) {
        (PreId::Num(x), PreId::Num(y)) => cmp_num_str(x, y),
        (PreId::Num(_), PreId::Alnum(_)) => Ordering::Less,
        (PreId::Alnum(_), PreId::Num(_)) => Ordering::Greater,
        (PreId::Alnum(x), PreId::Alnum(y)) => x.as_bytes().cmp(y.as_bytes()),
    }
}

fn cmp_version(a: &Version, b: &Version) -> Ordering {
    let c = cmp_num_str(&a.major, &b.major);
    if c != Ordering::Equal {
        return c;
    }
    let c = cmp_num_str(&a.minor, &b.minor);
    if c != Ordering::Equal {
        return c;
    }
    let c = cmp_num_str(&a.patch, &b.patch);
    if c != Ordering::Equal {
        return c;
    }
    match (&a.pre, &b.pre) {
        (None, None) => Ordering::Equal,
        (None, Some(_)) => Ordering::Greater,
        (Some(_), None) => Ordering::Less,
        (Some(x), Some(y)) => {
            let n = x.len().min(y.len());
            for i in 0..n {
                let c = cmp_pre_id(&x[i], &y[i]);
                if c != Ordering::Equal {
                    return c;
                }
            }
            x.len().cmp(&y.len())
        }
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut valid: Vec<Version> = Vec::new();
    let mut invalid = 0usize;
    for line in input.split('\n') {
        let line = line.strip_suffix('\r').unwrap_or(line);
        if line.is_empty() {
            continue;
        }
        match parse_version(line) {
            Some(v) => valid.push(v),
            None => invalid += 1,
        }
    }
    valid.sort_by(cmp_version);
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for v in &valid {
        writeln!(out, "{}", v.line).unwrap();
    }
    writeln!(out, "invalid {}", invalid).unwrap();
}
