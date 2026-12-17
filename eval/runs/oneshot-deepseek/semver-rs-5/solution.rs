use std::io::{self, Read, Write};
use std::cmp::Ordering;

#[derive(Clone)]
struct Version {
    major: String,
    minor: String,
    patch: String,
    prerelease: Option<Vec<String>>,
    raw: String,
    index: usize,
}

fn is_valid_numeric(s: &str, allow_leading_zero: bool) -> bool {
    if s.is_empty() {
        return false;
    }
    for c in s.chars() {
        if !c.is_ascii_digit() {
            return false;
        }
    }
    if !allow_leading_zero && s.len() > 1 && s.starts_with('0') {
        return false;
    }
    true
}

fn is_valid_identifier(s: &str, allow_leading_zero: bool) -> bool {
    if s.is_empty() {
        return false;
    }
    for c in s.chars() {
        if !(c.is_ascii_alphanumeric() || c == '-') {
            return false;
        }
    }
    // If all digits, check leading zero rule
    if s.chars().all(|c| c.is_ascii_digit()) {
        if !allow_leading_zero && s.len() > 1 && s.starts_with('0') {
            return false;
        }
    }
    true
}

fn parse_version(line: &str, index: usize) -> Option<Version> {
    // Must be exactly MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]
    // No spaces allowed anywhere
    if line.is_empty() {
        return None;
    }
    for c in line.chars() {
        if c == ' ' || c == '\t' || c == '\n' || c == '\r' {
            return None;
        }
    }

    // Find build part
    let (core_pre, build_part) = match line.find('+') {
        Some(pos) => {
            let build = &line[pos + 1..];
            // Build must be valid: one or more identifiers separated by '.'
            if build.is_empty() {
                return None;
            }
            for id in build.split('.') {
                if !is_valid_identifier(id, true) {
                    return None;
                }
            }
            (&line[..pos], Some(build))
        }
        None => (line, None),
    };

    // Find prerelease part
    let (core, pre_part) = match core_pre.find('-') {
        Some(pos) => {
            let pre = &core_pre[pos + 1..];
            if pre.is_empty() {
                return None;
            }
            for id in pre.split('.') {
                if !is_valid_identifier(id, false) {
                    return None;
                }
            }
            (&core_pre[..pos], Some(pre))
        }
        None => (core_pre, None),
    };

    // Parse core: MAJOR.MINOR.PATCH
    let parts: Vec<&str> = core.split('.').collect();
    if parts.len() != 3 {
        return None;
    }
    for p in &parts {
        if !is_valid_numeric(p, false) {
            return None;
        }
        if p.len() > 30 {
            return None;
        }
    }

    let prerelease = pre_part.map(|p| p.split('.').map(|s| s.to_string()).collect());

    Some(Version {
        major: parts[0].to_string(),
        minor: parts[1].to_string(),
        patch: parts[2].to_string(),
        prerelease,
        raw: line.to_string(),
        index,
    })
}

fn cmp_numeric_str(a: &str, b: &str) -> Ordering {
    // Compare two decimal strings without leading zeros numerically
    let a_trim = a.trim_start_matches('0');
    let b_trim = b.trim_start_matches('0');
    let a_eff = if a_trim.is_empty() { "0" } else { a_trim };
    let b_eff = if b_trim.is_empty() { "0" } else { b_trim };
    match a_eff.len().cmp(&b_eff.len()) {
        Ordering::Equal => a_eff.cmp(b_eff),
        other => other,
    }
}

fn cmp_prerelease_id(a: &str, b: &str) -> Ordering {
    let a_num = a.chars().all(|c| c.is_ascii_digit());
    let b_num = b.chars().all(|c| c.is_ascii_digit());
    match (a_num, b_num) {
        (true, true) => cmp_numeric_str(a, b),
        (true, false) => Ordering::Less,
        (false, true) => Ordering::Greater,
        (false, false) => a.as_bytes().cmp(b.as_bytes()),
    }
}

fn cmp_prerelease(a: &Option<Vec<String>>, b: &Option<Vec<String>>) -> Ordering {
    match (a, b) {
        (None, None) => Ordering::Equal,
        (None, Some(_)) => Ordering::Greater,
        (Some(_), None) => Ordering::Less,
        (Some(av), Some(bv)) => {
            let min_len = av.len().min(bv.len());
            for i in 0..min_len {
                match cmp_prerelease_id(&av[i], &bv[i]) {
                    Ordering::Equal => continue,
                    other => return other,
                }
            }
            av.len().cmp(&bv.len())
        }
    }
}

fn compare_versions(a: &Version, b: &Version) -> Ordering {
    match cmp_numeric_str(&a.major, &b.major) {
        Ordering::Equal => {}
        other => return other,
    }
    match cmp_numeric_str(&a.minor, &b.minor) {
        Ordering::Equal => {}
        other => return other,
    }
    match cmp_numeric_str(&a.patch, &b.patch) {
        Ordering::Equal => {}
        other => return other,
    }
    cmp_prerelease(&a.prerelease, &b.prerelease)
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    let mut valid: Vec<Version> = Vec::new();
    let mut invalid_count = 0usize;

    for (idx, line) in input.split('\n').enumerate() {
        // Handle possible \r at end (Windows line endings)
        let line = line.strip_suffix('\r').unwrap_or(line);
        if line.is_empty() {
            continue;
        }
        match parse_version(line, idx) {
            Some(v) => valid.push(v),
            None => invalid_count += 1,
        }
    }

    valid.sort_by(|a, b| {
        match compare_versions(a, b) {
            Ordering::Equal => a.index.cmp(&b.index),
            other => other,
        }
    });

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for v in &valid {
        writeln!(out, "{}", v.raw).unwrap();
    }
    writeln!(out, "invalid {}", invalid_count).unwrap();
}
