use std::io::{self, Read, Write};
use std::cmp::Ordering;

#[derive(Clone)]
enum PreId {
    Num(String), // canonical digits without leading zeros (except "0")
    Alpha(String),
}

#[derive(Clone)]
struct Version {
    major: String,
    minor: String,
    patch: String,
    pre: Option<Vec<PreId>>,
    original: String,
    index: usize,
}

fn is_ident_char(c: u8) -> bool {
    c.is_ascii_alphanumeric() || c == b'-'
}

fn parse_numeric_no_leading_zero(s: &str) -> Option<String> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    for &b in bytes {
        if !b.is_ascii_digit() {
            return None;
        }
    }
    if bytes.len() > 1 && bytes[0] == b'0' {
        return None;
    }
    Some(s.to_string())
}

fn parse_identifiers(s: &str, allow_leading_zero: bool) -> Option<Vec<String>> {
    if s.is_empty() {
        return None;
    }
    let mut result = Vec::new();
    for part in s.split('.') {
        if part.is_empty() {
            return None;
        }
        let bytes = part.as_bytes();
        let mut all_digits = true;
        for &b in bytes {
            if !is_ident_char(b) {
                return None;
            }
            if !b.is_ascii_digit() {
                all_digits = false;
            }
        }
        if all_digits && !allow_leading_zero {
            if bytes.len() > 1 && bytes[0] == b'0' {
                return None;
            }
        }
        result.push(part.to_string());
    }
    Some(result)
}

fn parse_version(line: &str, index: usize) -> Option<Version> {
    // Find '+' for build
    let (before_build, build_part) = match line.find('+') {
        Some(pos) => {
            let b = &line[pos+1..];
            // build must be valid
            parse_identifiers(b, true)?;
            (&line[..pos], Some(b))
        }
        None => (line, None),
    };
    let _ = build_part;

    // Find '-' for prerelease - careful: '-' can appear in identifiers.
    // The first '-' after the patch part. But prerelease identifiers can contain '-'.
    // Structure: MAJOR.MINOR.PATCH[-PRERELEASE]
    // We need to find the version core first: MAJOR.MINOR.PATCH, then optional '-' followed by prerelease.
    // But '-' could be ambiguous? MAJOR.MINOR.PATCH are digits only, so first '-' after patch marks prerelease start.
    // Actually prerelease identifiers can contain '-', but the first '-' separates patch from prerelease.
    // So find first '-' in before_build. But careful: it must come after the patch.
    let (core, pre_part) = match before_build.find('-') {
        Some(pos) => {
            let p = &before_build[pos+1..];
            (&before_build[..pos], Some(p))
        }
        None => (before_build, None),
    };

    // Parse core: MAJOR.MINOR.PATCH
    let parts: Vec<&str> = core.split('.').collect();
    if parts.len() != 3 {
        return None;
    }
    let major = parse_numeric_no_leading_zero(parts[0])?;
    let minor = parse_numeric_no_leading_zero(parts[1])?;
    let patch = parse_numeric_no_leading_zero(parts[2])?;

    // Parse prerelease
    let pre = match pre_part {
        Some(p) => {
            let ids = parse_identifiers(p, false)?;
            let mut pre_ids = Vec::new();
            for id in ids {
                let bytes = id.as_bytes();
                let mut all_digits = true;
                for &b in bytes {
                    if !b.is_ascii_digit() {
                        all_digits = false;
                        break;
                    }
                }
                if all_digits {
                    // numeric identifier: canonical form (strip leading zeros, but no leading zeros allowed anyway except "0")
                    pre_ids.push(PreId::Num(id));
                } else {
                    pre_ids.push(PreId::Alpha(id));
                }
            }
            Some(pre_ids)
        }
        None => None,
    };

    Some(Version {
        major,
        minor,
        patch,
        pre,
        original: line.to_string(),
        index,
    })
}

fn cmp_numeric_str(a: &str, b: &str) -> Ordering {
    // compare decimal strings without leading zeros
    if a.len() != b.len() {
        return a.len().cmp(&b.len());
    }
    a.cmp(b)
}

fn cmp_pre_id(a: &PreId, b: &PreId) -> Ordering {
    match (a, b) {
        (PreId::Num(x), PreId::Num(y)) => cmp_numeric_str(x, y),
        (PreId::Alpha(x), PreId::Alpha(y)) => x.as_bytes().cmp(y.as_bytes()),
        (PreId::Num(_), PreId::Alpha(_)) => Ordering::Less,
        (PreId::Alpha(_), PreId::Num(_)) => Ordering::Greater,
    }
}

fn cmp_versions(a: &Version, b: &Version) -> Ordering {
    let c = cmp_numeric_str(&a.major, &b.major);
    if c != Ordering::Equal { return c; }
    let c = cmp_numeric_str(&a.minor, &b.minor);
    if c != Ordering::Equal { return c; }
    let c = cmp_numeric_str(&a.patch, &b.patch);
    if c != Ordering::Equal { return c; }

    match (&a.pre, &b.pre) {
        (None, None) => Ordering::Equal,
        (None, Some(_)) => Ordering::Greater,
        (Some(_), None) => Ordering::Less,
        (Some(x), Some(y)) => {
            let min_len = x.len().min(y.len());
            for i in 0..min_len {
                let c = cmp_pre_id(&x[i], &y[i]);
                if c != Ordering::Equal { return c; }
            }
            x.len().cmp(&y.len())
        }
    }
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut valid: Vec<Version> = Vec::new();
    let mut invalid_count: usize = 0;
    let mut index = 0;

    for line in input.split('\n') {
        // Handle possible \r\n
        let line = line.strip_suffix('\r').unwrap_or(line);
        if line.is_empty() {
            continue;
        }
        match parse_version(line, index) {
            Some(v) => valid.push(v),
            None => invalid_count += 1,
        }
        index += 1;
    }

    valid.sort_by(|a, b| {
        let c = cmp_versions(a, b);
        if c != Ordering::Equal { c } else { a.index.cmp(&b.index) }
    });

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for v in &valid {
        writeln!(out, "{}", v.original).unwrap();
    }
    writeln!(out, "invalid {}", invalid_count).unwrap();
}
