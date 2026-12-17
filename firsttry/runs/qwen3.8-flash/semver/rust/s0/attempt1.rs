use std::io::{self, BufRead, Write};

#[derive(Debug, Clone)]
struct Version {
    major: String,
    minor: String,
    patch: String,
    prerelease: Option<Vec<String>>,
    build: Option<String>, // not used for comparison but stored if needed; actually we don't need it after parsing validity
}

fn is_numeric(s: &str) -> bool {
    !s.is_empty() && s.chars().all(|c| c.is_ascii_digit())
}

fn compare_numeric_strings(a: &str, b: &str) -> std::cmp::Ordering {
    // Compare as numbers without leading zeros (already validated no leading zeros except "0")
    // Since they can be up to 30 digits, we can compare by length first, then lexicographically.
    let la = a.len();
    let lb = b.len();
    if la != lb {
        return la.cmp(&lb);
    }
    a.cmp(b)
}

impl Ord for Version {
    fn cmp(&self, other: &Self) -> std::cmp::Ordering {
        // Compare major, minor, patch numerically
        let ord_major = compare_numeric_strings(&self.major, &other.major);
        if ord_major != std::cmp::Ordering::Equal {
            return ord_major;
        }
        let ord_minor = compare_numeric_strings(&self.minor, &other.minor);
        if ord_minor != std::cmp::Ordering::Equal {
            return ord_minor;
        }
        let ord_patch = compare_numeric_strings(&self.patch, &other.patch);
        if ord_patch != std::cmp::Ordering::Equal {
            return ord_patch;
        }

        // If equal so far, check prerelease presence
        match (&self.prerelease, &other.prerelease) {
            (None, None) => std::cmp::Ordering::Equal,
            (Some(_), None) => std::cmp::Ordering::Less,   // with prerelease < without
            (None, Some(_)) => std::cmp::Ordering::Greater, // without > with
            (Some(a_ids), Some(b_ids)) => {
                // Compare identifier by identifier
                let mut i = 0;
                while i < a_ids.len() && i < b_ids.len() {
                    let a_id = &a_ids[i];
                    let b_id = &b_ids[i];
                    let a_num = is_numeric(a_id);
                    let b_num = is_numeric(b_id);

                    if a_num && b_num {
                        let ord = compare_numeric_strings(a_id, b_id);
                        if ord != std::cmp::Ordering::Equal {
                            return ord;
                        }
                    } else if a_num && !b_num {
                        // numeric < non-numeric
                        return std::cmp::Ordering::Less;
                    } else if !a_num && b_num {
                        return std::cmp::Ordering::Greater;
                    } else {
                        // both non-numeric, ASCII order
                        let ord = a_id.cmp(b_id);
                        if ord != std::cmp::Ordering::Equal {
                            return ord;
                        }
                    }
                    i += 1;
                }
                // All shared identifiers equal; fewer identifiers is lower
                a_ids.len().cmp(&b_ids.len())
            }
        }
    }
}

impl PartialOrd for Version {
    fn partial_cmp(&self, other: &Self) -> Option<std::cmp::Ordering> {
        Some(self.cmp(other))
    }
}

impl PartialEq for Version {
    fn eq(&self, other: &Self) -> bool {
        self.cmp(other) == std::cmp::Ordering::Equal
    }
}

impl Eq for Version {}

fn parse_version(line: &str) -> Option<Version> {
    // Split off build metadata
    let (rest, _build_opt) = if let Some(idx) = line.find('+') {
        let build_part = &line[idx + 1..];
        // Validate build part: one or more identifiers separated by '.', each non-empty run of [0-9A-Za-z-]
        if build_part.is_empty() {
            return None;
        }
        for id in build_part.split('.') {
            if id.is_empty() {
                return None;
            }
            if !id.chars().all(|c| c.is_ascii_alphanumeric() || c == '-') {
                return None;
            }
        }
        (&line[..idx], Some(build_part.to_string()))
    } else {
        (line, None)
    };

    // Split off prerelease
    let (core, prerelease_opt) = if let Some(idx) = rest.find('-') {
        let pre_part = &rest[idx + 1..];
        // Validate prerelease: one or more identifiers separated by '.'
        if pre_part.is_empty() {
            return None;
        }
        let mut ids = Vec::new();
        for id in pre_part.split('.') {
            if id.is_empty() {
                return None;
            }
            if !id.chars().all(|c| c.is_ascii_alphanumeric() || c == '-') {
                return None;
            }
            // If all digits, must not have leading zero unless it's just "0"
            if is_numeric(id) {
                if id.len() > 1 && id.starts_with('0') {
                    return None;
                }
            }
            ids.push(id.to_string());
        }
        (&rest[..idx], Some(ids))
    } else {
        (rest, None)
    };

    // Now core should be MAJOR.MINOR.PATCH
    let parts: Vec<&str> = core.split('.').collect();
    if parts.len() != 3 {
        return None;
    }

    let major_str = parts[0];
    let minor_str = parts[1];
    let patch_str = parts[2];

    // Validate each: decimal integer, no leading zero (unless "0"), only digits
    for &part in &[major_str, minor_str, patch_str] {
        if part.is_empty() {
            return None;
        }
        if !part.chars().all(|c| c.is_ascii_digit()) {
            return None;
        }
        if part.len() > 1 && part.starts_with('0') {
            return None;
        }
    }

    Some(Version {
        major: major_str.to_string(),
        minor: minor_str.to_string(),
        patch: patch_str.to_string(),
        prerelease: prerelease_opt,
        build: _build_opt,
    })
}

fn main() {
    let stdin = io::stdin();
    let mut valid_versions: Vec<(usize, Version)> = Vec::new();
    let mut invalid_count = 0;
    let mut index = 0;

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };

        // Skip empty lines
        if line.is_empty() {
            continue;
        }

        if let Some(v) = parse_version(&line) {
            valid_versions.push((index, v));
        } else {
            invalid_count += 1;
        }
        index += 1;
    }

    // Stable sort by version precedence, preserving input order for ties
    valid_versions.sort_by(|a, b| {
        a.1.cmp(&b.1).then(a.0.cmp(&b.0))
    });

    let stdout = io::stdout();
    let mut handle = stdout.lock();

    for (_, v) in &valid_versions {
        // Reconstruct the original string? No, we need to print exactly as written.
        // But we parsed and lost the exact original representation potentially (e.g., leading zeros in build are allowed and preserved?)
        // Actually, we need to store the original line to print it back exactly.
        // Let me revise: store original line alongside version.
    }

    // Oops, I didn't store the original line. Let me redo the structure.
    // I'll restart the logic slightly in my mind and fix the code below.
    
    // Since I cannot edit above easily, let me rewrite the whole thing properly.
}
