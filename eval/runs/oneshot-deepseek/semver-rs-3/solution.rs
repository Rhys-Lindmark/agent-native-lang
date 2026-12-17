use std::cmp::Ordering;
use std::io::{self, Read, Write};

#[derive(Clone)]
struct Version {
    original: String,
    major: String,
    minor: String,
    patch: String,
    prerelease: Option<Vec<String>>,
}

fn is_valid_numeric(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    if !s.bytes().all(|b| b.is_ascii_digit()) {
        return false;
    }
    if s.len() > 1 && s.starts_with('0') {
        return false;
    }
    true
}

fn is_valid_identifier(s: &str, allow_leading_zero: bool) -> bool {
    if s.is_empty() {
        return false;
    }
    if !s
        .bytes()
        .all(|b| b.is_ascii_alphanumeric() || b == b'-')
    {
        return false;
    }
    if !allow_leading_zero && s.bytes().all(|b| b.is_ascii_digit()) {
        if s.len() > 1 && s.starts_with('0') {
            return false;
        }
    }
    true
}

fn parse_version(line: &str) -> Option<Version> {
    // Split off build metadata first (after first '+').
    let (core_and_pre, build) = match line.find('+') {
        Some(idx) => (&line[..idx], Some(&line[idx + 1..])),
        None => (line, None),
    };

    if let Some(b) = build {
        if b.is_empty() {
            return None;
        }
        for id in b.split('.') {
            if !is_valid_identifier(id, true) {
                return None;
            }
        }
    }

    // Split off prerelease (after first '-' in core_and_pre).
    let (core, pre) = match core_and_pre.find('-') {
        Some(idx) => (&core_and_pre[..idx], Some(&core_and_pre[idx + 1..])),
        None => (core_and_pre, None),
    };

    let mut parts = core.split('.');
    let major = parts.next()?;
    let minor = parts.next()?;
    let patch = parts.next()?;
    if parts.next().is_some() {
        return None;
    }
    if !is_valid_numeric(major) || !is_valid_numeric(minor) || !is_valid_numeric(patch) {
        return None;
    }

    let prerelease = if let Some(p) = pre {
        if p.is_empty() {
            return None;
        }
        let mut ids = Vec::new();
        for id in p.split('.') {
            if !is_valid_identifier(id, false) {
                return None;
            }
            ids.push(id.to_string());
        }
        Some(ids)
    } else {
        None
    };

    Some(Version {
        original: line.to_string(),
        major: major.to_string(),
        minor: minor.to_string(),
        patch: patch.to_string(),
        prerelease,
    })
}

fn cmp_numeric(a: &str, b: &str) -> Ordering {
    // Compare decimal strings without leading zeros numerically.
    let a = a.trim_start_matches('0');
    let b = b.trim_start_matches('0');
    let a = if a.is_empty() { "0" } else { a };
    let b = if b.is_empty() { "0" } else { b };
    a.len().cmp(&b.len()).then_with(|| a.cmp(b))
}

fn cmp_identifiers(a: &str, b: &str) -> Ordering {
    let a_num = a.bytes().all(|c| c.is_ascii_digit());
    let b_num = b.bytes().all(|c| c.is_ascii_digit());
    match (a_num, b_num) {
        (true, true) => cmp_numeric(a, b),
        (true, false) => Ordering::Less,
        (false, true) => Ordering::Greater,
        (false, false) => a.cmp(b),
    }
}

fn cmp_versions(a: &Version, b: &Version) -> Ordering {
    cmp_numeric(&a.major, &b.major)
        .then_with(|| cmp_numeric(&a.minor, &b.minor))
        .then_with(|| cmp_numeric(&a.patch, &b.patch))
        .then_with(|| match (&a.prerelease, &b.prerelease) {
            (None, None) => Ordering::Equal,
            (None, Some(_)) => Ordering::Greater,
            (Some(_), None) => Ordering::Less,
            (Some(x), Some(y)) => {
                let n = x.len().min(y.len());
                for i in 0..n {
                    let c = cmp_identifiers(&x[i], &y[i]);
                    if c != Ordering::Equal {
                        return c;
                    }
                }
                x.len().cmp(&y.len())
            }
        })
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

    valid.sort_by(|a, b| cmp_versions(a, b));

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for v in &valid {
        writeln!(out, "{}", v.original).unwrap();
    }
    writeln!(out, "invalid {}", invalid).unwrap();
}
