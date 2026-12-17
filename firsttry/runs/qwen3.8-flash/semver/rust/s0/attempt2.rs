use std::io::{self, BufRead, Write};

#[derive(Debug, Clone)]
struct Version {
    major: String,
    minor: String,
    patch: String,
    prerelease: Option<Vec<String>>,
}

fn is_numeric(s: &str) -> bool {
    !s.is_empty() && s.chars().all(|c| c.is_ascii_digit())
}

fn compare_numeric_strings(a: &str, b: &str) -> std::cmp::Ordering {
    let la = a.len();
    let lb = b.len();
    if la != lb {
        return la.cmp(&lb);
    }
    a.cmp(b)
}

impl Ord for Version {
    fn cmp(&self, other: &Self) -> std::cmp::Ordering {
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

        match (&self.prerelease, &other.prerelease) {
            (None, None) => std::cmp::Ordering::Equal,
            (Some(_), None) => std::cmp::Ordering::Less,
            (None, Some(_)) => std::cmp::Ordering::Greater,
            (Some(a_ids), Some(b_ids)) => {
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
                        return std::cmp::Ordering::Less;
                    } else if !a_num && b_num {
                        return std::cmp::Ordering::Greater;
                    } else {
                        let ord = a_id.cmp(b_id);
                        if ord != std::cmp::Ordering::Equal {
                            return ord;
                        }
                    }
                    i += 1;
                }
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
    let rest = if let Some(idx) = line.find('+') {
        let build_part = &line[idx + 1..];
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
        &line[..idx]
    } else {
        line
    };

    // Split off prerelease
    let (core, prerelease_opt) = if let Some(idx) = rest.find('-') {
        let pre_part = &rest[idx + 1..];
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
    })
}

fn main() {
    let stdin = io::stdin();
    let mut valid_versions: Vec<(usize, String, Version)> = Vec::new();
    let mut invalid_count = 0;
    let mut index = 0;

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };

        if line.is_empty() {
            continue;
        }

        if let Some(v) = parse_version(&line) {
            valid_versions.push((index, line, v));
        } else {
            invalid_count += 1;
        }
        index += 1;
    }

    // Stable sort by version precedence, preserving input order for ties
    valid_versions.sort_by(|a, b| {
        a.2.cmp(&b.2).then(a.0.cmp(&b.0))
    });

    let stdout = io::stdout();
    let mut handle = stdout.lock();

    for (_, original_line, _) in &valid_versions {
        writeln!(handle, "{}", original_line).unwrap();
    }

    writeln!(handle, "invalid {}", invalid_count).unwrap();
}
