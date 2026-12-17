use std::cmp::Ordering;
use std::io::{self, Read, Write};

#[derive(Debug, Clone)]
enum PreId {
    Numeric(String),
    Alpha(String),
}

#[derive(Debug, Clone)]
struct Version {
    major: String,
    minor: String,
    patch: String,
    prerelease: Option<Vec<PreId>>,
    original: String,
}

fn is_digit(b: u8) -> bool {
    b.is_ascii_digit()
}

fn is_ident_char(b: u8) -> bool {
    b.is_ascii_alphanumeric() || b == b'-'
}

fn valid_numeric_core(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    let bytes = s.as_bytes();
    if bytes.len() > 1 && bytes[0] == b'0' {
        return false;
    }
    bytes.iter().all(|&b| is_digit(b))
}

fn valid_prerelease(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    for part in s.split('.') {
        if part.is_empty() {
            return false;
        }
        let bytes = part.as_bytes();
        if !bytes.iter().all(|&b| is_ident_char(b)) {
            return false;
        }
        if bytes.iter().all(|&b| is_digit(b)) {
            if bytes.len() > 1 && bytes[0] == b'0' {
                return false;
            }
        }
    }
    true
}

fn valid_build(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    for part in s.split('.') {
        if part.is_empty() {
            return false;
        }
        if !part.as_bytes().iter().all(|&b| is_ident_char(b)) {
            return false;
        }
    }
    true
}

fn parse_version(line: &str) -> Option<Version> {
    if line.is_empty() {
        return None;
    }
    // No spaces allowed anywhere
    if line.bytes().any(|b| b == b' ' || b == b'\t') {
        return None;
    }

    // Split build metadata at first '+'
    let (without_build, build_part) = match line.find('+') {
        Some(idx) => (&line[..idx], Some(&line[idx + 1..])),
        None => (line, None),
    };

    if let Some(b) = build_part {
        if !valid_build(b) {
            return None;
        }
    }

    // Split prerelease at first '-'
    let (core, pre_part) = match without_build.find('-') {
        Some(idx) => (&without_build[..idx], Some(&without_build[idx + 1..])),
        None => (without_build, None),
    };

    let prerelease = if let Some(p) = pre_part {
        if !valid_prerelease(p) {
            return None;
        }
        let ids: Vec<PreId> = p
            .split('.')
            .map(|part| {
                if part.bytes().all(|b| is_digit(b)) {
                    PreId::Numeric(part.to_string())
                } else {
                    PreId::Alpha(part.to_string())
                }
            })
            .collect();
        Some(ids)
    } else {
        None
    };

    // Core: MAJOR.MINOR.PATCH
    let parts: Vec<&str> = core.split('.').collect();
    if parts.len() != 3 {
        return None;
    }
    if !valid_numeric_core(parts[0])
        || !valid_numeric_core(parts[1])
        || !valid_numeric_core(parts[2])
    {
        return None;
    }
    // Up to 30 digits
    if parts[0].len() > 30 || parts[1].len() > 30 || parts[2].len() > 30 {
        return None;
    }

    Some(Version {
        major: parts[0].to_string(),
        minor: parts[1].to_string(),
        patch: parts[2].to_string(),
        prerelease,
        original: line.to_string(),
    })
}

fn cmp_numeric_str(a: &str, b: &str) -> Ordering {
    // No leading zeros (except "0"), so compare length then lexicographically.
    a.len().cmp(&b.len()).then_with(|| a.cmp(b))
}

fn cmp_pre_id(a: &PreId, b: &PreId) -> Ordering {
    match (a, b) {
        (PreId::Numeric(x), PreId::Numeric(y)) => cmp_numeric_str(x, y),
        (PreId::Alpha(x), PreId::Alpha(y)) => x.as_bytes().cmp(y.as_bytes()),
        (PreId::Numeric(_), PreId::Alpha(_)) => Ordering::Less,
        (PreId::Alpha(_), PreId::Numeric(_)) => Ordering::Greater,
    }
}

fn cmp_version(a: &Version, b: &Version) -> Ordering {
    cmp_numeric_str(&a.major, &b.major)
        .then_with(|| cmp_numeric_str(&a.minor, &b.minor))
        .then_with(|| cmp_numeric_str(&a.patch, &b.patch))
        .then_with(|| match (&a.prerelease, &b.prerelease) {
            (None, None) => Ordering::Equal,
            (None, Some(_)) => Ordering::Greater,
            (Some(_), None) => Ordering::Less,
            (Some(pa), Some(pb)) => {
                for (x, y) in pa.iter().zip(pb.iter()) {
                    let c = cmp_pre_id(x, y);
                    if c != Ordering::Equal {
                        return c;
                    }
                }
                pa.len().cmp(&pb.len())
            }
        })
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut valid: Vec<Version> = Vec::new();
    let mut invalid_count: usize = 0;

    for raw_line in input.split('\n') {
        // Trim trailing '\r' for CRLF inputs
        let line = raw_line.strip_suffix('\r').unwrap_or(raw_line);
        if line.is_empty() {
            continue;
        }
        match parse_version(line) {
            Some(v) => valid.push(v),
            None => invalid_count += 1,
        }
    }

    // Stable sort preserves input order for equal precedence
    valid.sort_by(|a, b| cmp_version(a, b));

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for v in &valid {
        writeln!(out, "{}", v.original).unwrap();
    }
    writeln!(out, "invalid {}", invalid_count).unwrap();
}
