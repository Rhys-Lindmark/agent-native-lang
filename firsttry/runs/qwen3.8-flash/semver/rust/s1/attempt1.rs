use std::io::{self, BufRead, Write};

#[derive(Clone, Debug)]
struct Version {
    major: Vec<u8>,
    minor: Vec<u8>,
    patch: Vec<u8>,
    prerelease: Option<Vec<PrereleaseId>>,
    build: Option<String>,
}

#[derive(Clone, Debug)]
enum PrereleaseId {
    Numeric(Vec<u8>),
    Alphanumeric(String),
}

fn is_valid_number(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    // All characters must be digits
    for c in s.chars() {
        if !c.is_ascii_digit() {
            return false;
        }
    }
    // No leading zero unless the number is exactly "0"
    if s.len() > 1 && s.starts_with('0') {
        return false;
    }
    true
}

fn parse_prerelease_id(s: &str) -> Option<PrereleaseId> {
    if s.is_empty() {
        return None;
    }
    let all_digits = s.chars().all(|c| c.is_ascii_digit());
    if all_digits {
        // Numeric identifier: no leading zero unless it's just "0"
        if s.len() > 1 && s.starts_with('0') {
            return None;
        }
        Some(PrereleaseId::Numeric(s.as_bytes().to_vec()))
    } else {
        // Alphanumeric identifier: non-empty run of [0-9A-Za-z-]
        for c in s.chars() {
            if !(c.is_ascii_alphanumeric() || c == '-') {
                return None;
            }
        }
        Some(PrereleaseId::Alphanumeric(s.to_string()))
    }
}

fn parse_version(line: &str) -> Option<Version> {
    // Split off build metadata first (if present)
    let (rest, build) = if let Some(pos) = line.find('+') {
        (&line[..pos], Some(&line[pos + 1..]))
    } else {
        (line, None)
    };

    // Validate build metadata
    let build_str = match build {
        Some(b) => {
            if b.is_empty() {
                return None;
            }
            // Build identifiers: one or more separated by '.', each non-empty run of [0-9A-Za-z-]
            for id in b.split('.') {
                if id.is_empty() {
                    return None;
                }
                for c in id.chars() {
                    if !(c.is_ascii_alphanumeric() || c == '-') {
                        return None;
                    }
                }
            }
            Some(b.to_string())
        }
        None => None,
    };

    // Now rest should be MAJOR.MINOR.PATCH[-PRERELEASE]
    // Find the last '-' that separates prerelease. But careful: MAJOR.MINOR.PATCH can't contain '-'.
    // The format is: core version optionally followed by -prerelease
    // We need to split on the first '-' after the three dot-separated numbers? Actually, prerelease starts with '-' and then contains dots.
    // Let's find the position of '-' that starts prerelease. It must come after at least two dots.
    
    let mut hyphen_pos = None;
    for (i, c) in rest.char_indices() {
        if c == '-' {
            hyphen_pos = Some(i);
            break;
        }
    }

    let (core_part, pre_part) = match hyphen_pos {
        Some(pos) => (&rest[..pos], Some(&rest[pos + 1..])),
        None => (rest, None),
    };

    // Parse core part: MAJOR.MINOR.PATCH
    let parts: Vec<&str> = core_part.split('.').collect();
    if parts.len() != 3 {
        return None;
    }
    let (major_s, minor_s, patch_s) = (parts[0], parts[1], parts[2]);
    if !is_valid_number(major_s) || !is_valid_number(minor_s) || !is_valid_number(patch_s) {
        return None;
    }

    // Parse prerelease
    let prerelease_ids = match pre_part {
        Some(p) => {
            if p.is_empty() {
                return None;
            }
            let ids: Vec<PrereleaseId> = p.split('.').map(|id| parse_prerelease_id(id)).collect::<Option<Vec<_>>>()?;
            if ids.is_empty() {
                return None;
            }
            Some(ids)
        }
        None => None,
    };

    Some(Version {
        major: major_s.as_bytes().to_vec(),
        minor: minor_s.as_bytes().to_vec(),
        patch: patch_s.as_bytes().to_vec(),
        prerelease: prerelease_ids,
        build: build_str,
    })
}

/// Compare two numeric strings (as byte vectors) numerically.
/// They have no leading zeros (except possibly "0").
fn cmp_numeric(a: &[u8], b: &[u8]) -> std::cmp::Ordering {
    // Remove leading zeros for comparison purposes — but our validation ensures no leading zeros except "0" itself.
    // So we can compare by length first, then lexicographically.
    if a.len() != b.len() {
        return a.len().cmp(&b.len());
    }
    a.cmp(b)
}

fn cmp_prerelease_id(a: &PrereleaseId, b: &PrereleaseId) -> std::cmp::Ordering {
    use std::cmp::Ordering;
    match (a, b) {
        (PrereleaseId::Numeric(na), PrereleaseId::Numeric(nb)) => {
            cmp_numeric(na, nb)
        }
        (PrereleaseId::Numeric(_), PrereleaseId::Alphanumeric(_)) => {
            Ordering::Less
        }
        (PrereleaseId::Alphanumeric(_), PrereleaseId::Numeric(_)) => {
            Ordering::Greater
        }
        (PrereleaseId::Alphanumeric(sa), PrereleaseId::Alphanumeric(sb)) => {
            sa.as_bytes().cmp(sb.as_bytes())
        }
    }
}

fn cmp_versions(a: &Version, b: &Version) -> std::cmp::Ordering {
    use std::cmp::Ordering;
    // Compare MAJOR
    let ord = cmp_numeric(&a.major, &b.major);
    if ord != Ordering::Equal {
        return ord;
    }
    // Compare MINOR
    let ord = cmp_numeric(&a.minor, &b.minor);
    if ord != Ordering::Equal {
        return ord;
    }
    // Compare PATCH
    let ord = cmp_numeric(&a.patch, &b.patch);
    if ord != Ordering::Equal {
        return ord;
    }
    // Compare prerelease
    match (&a.prerelease, &b.prerelease) {
        (None, None) => Ordering::Equal,
        (Some(_), None) => Ordering::Less,
        (None, Some(_)) => Ordering::Greater,
        (Some(pa), Some(pb)) => {
            let len_a = pa.len();
            let len_b = pb.len();
            let min_len = len_a.min(len_b);
            for i in 0..min_len {
                let ord = cmp_prerelease_id(&pa[i], &pb[i]);
                if ord != Ordering::Equal {
                    return ord;
                }
            }
            len_a.cmp(&len_b)
        }
    }
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut writer = stdout.lock();

    let mut valid_lines: Vec<(String, Version)> = Vec::new();
    let mut invalid_count = 0usize;

    for line_result in stdin.lock().lines() {
        let line = match line_result {
            Ok(l) => l,
            Err(_) => continue,
        };
        if line.is_empty() {
            continue;
        }
        match parse_version(&line) {
            Some(v) => valid_lines.push((line.clone(), v)),
            None => invalid_count += 1,
        }
    }

    // Stable sort by precedence
    valid_lines.sort_by(|a, b| cmp_versions(&a.1, &b.1));

    for (original_line, _) in &valid_lines {
        writeln!(writer, "{}", original_line).unwrap();
    }
    writeln!(writer, "invalid {}", invalid_count).unwrap();
}
