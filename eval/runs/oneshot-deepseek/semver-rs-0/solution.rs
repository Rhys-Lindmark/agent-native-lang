use std::cmp::Ordering;
use std::io::{self, Read, Write};

#[derive(Clone)]
enum PreId {
    Num(Vec<u8>),   // normalized numeric string (no leading zeros, "0" is "0")
    Alpha(String),
}

#[derive(Clone)]
struct Version {
    original: String,
    major: Vec<u8>,
    minor: Vec<u8>,
    patch: Vec<u8>,
    prerelease: Option<Vec<PreId>>,
}

fn parse_numeric(s: &str) -> Option<Vec<u8>> {
    if s.is_empty() {
        return None;
    }
    for b in s.bytes() {
        if !b.is_ascii_digit() {
            return None;
        }
    }
    if s.len() > 1 && s.as_bytes()[0] == b'0' {
        return None;
    }
    if s.len() > 30 {
        return None;
    }
    Some(s.as_bytes().to_vec())
}

fn parse_prerelease(s: &str) -> Option<Vec<PreId>> {
    if s.is_empty() {
        return None;
    }
    let mut result = Vec::new();
    for part in s.split('.') {
        if part.is_empty() {
            return None;
        }
        let mut all_digits = true;
        for b in part.bytes() {
            if !(b.is_ascii_digit() || b.is_ascii_alphabetic() || b == b'-') {
                return None;
            }
            if !b.is_ascii_digit() {
                all_digits = false;
            }
        }
        if all_digits {
            // numeric identifier, no leading zero unless it's exactly "0"
            if part.len() > 1 && part.as_bytes()[0] == b'0' {
                return None;
            }
            result.push(PreId::Num(part.as_bytes().to_vec()));
        } else {
            result.push(PreId::Alpha(part.to_string()));
        }
    }
    Some(result)
}

fn parse_build(s: &str) -> Option<()> {
    if s.is_empty() {
        return None;
    }
    for part in s.split('.') {
        if part.is_empty() {
            return None;
        }
        for b in part.bytes() {
            if !(b.is_ascii_digit() || b.is_ascii_alphabetic() || b == b'-') {
                return None;
            }
        }
    }
    Some(())
}

fn parse_version(line: &str) -> Option<Version> {
    // Split off build first (after '+')
    let (rest, build) = match line.find('+') {
        Some(i) => (&line[..i], Some(&line[i + 1..])),
        None => (line, None),
    };
    if let Some(b) = build {
        parse_build(b)?;
    }
    // Split off prerelease (after first '-')
    let (core, pre) = match rest.find('-') {
        Some(i) => (&rest[..i], Some(&rest[i + 1..])),
        None => (rest, None),
    };
    let prerelease = match pre {
        Some(p) => Some(parse_prerelease(p)?),
        None => None,
    };
    // core must be MAJOR.MINOR.PATCH
    let mut it = core.split('.');
    let major_s = it.next()?;
    let minor_s = it.next()?;
    let patch_s = it.next()?;
    if it.next().is_some() {
        return None;
    }
    let major = parse_numeric(major_s)?;
    let minor = parse_numeric(minor_s)?;
    let patch = parse_numeric(patch_s)?;
    Some(Version {
        original: line.to_string(),
        major,
        minor,
        patch,
        prerelease,
    })
}

fn cmp_numeric(a: &[u8], b: &[u8]) -> Ordering {
    // Compare by length then lexicographically (since no leading zeros)
    if a.len() != b.len() {
        return a.len().cmp(&b.len());
    }
    a.cmp(b)
}

fn cmp_prerelease(a: &Option<Vec<PreId>>, b: &Option<Vec<PreId>>) -> Ordering {
    match (a, b) {
        (None, None) => Ordering::Equal,
        (None, Some(_)) => Ordering::Greater,
        (Some(_), None) => Ordering::Less,
        (Some(va), Some(vb)) => {
            let mut i = 0;
            loop {
                match (va.get(i), vb.get(i)) {
                    (None, None) => return Ordering::Equal,
                    (None, Some(_)) => return Ordering::Less,
                    (Some(_), None) => return Ordering::Greater,
                    (Some(x), Some(y)) => {
                        let ord = match (x, y) {
                            (PreId::Num(nx), PreId::Num(ny)) => cmp_numeric(nx, ny),
                            (PreId::Num(_), PreId::Alpha(_)) => Ordering::Less,
                            (PreId::Alpha(_), PreId::Num(_)) => Ordering::Greater,
                            (PreId::Alpha(sx), PreId::Alpha(sy)) => sx.as_bytes().cmp(sy.as_bytes()),
                        };
                        if ord != Ordering::Equal {
                            return ord;
                        }
                    }
                }
                i += 1;
            }
        }
    }
}

fn cmp_version(a: &Version, b: &Version) -> Ordering {
    cmp_numeric(&a.major, &b.major)
        .then_with(|| cmp_numeric(&a.minor, &b.minor))
        .then_with(|| cmp_numeric(&a.patch, &b.patch))
        .then_with(|| cmp_prerelease(&a.prerelease, &b.prerelease))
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

    // Stable sort by precedence
    valid.sort_by(|a, b| cmp_version(a, b));

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for v in &valid {
        writeln!(out, "{}", v.original).unwrap();
    }
    writeln!(out, "invalid {}", invalid).unwrap();
}
