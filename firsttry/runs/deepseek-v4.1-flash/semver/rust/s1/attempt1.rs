use std::io::{self, BufRead, Write};

fn is_valid_identifier(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    if !s.chars().all(|c| c.is_ascii_alphanumeric() || c == '-') {
        return false;
    }
    if s.chars().all(|c| c.is_ascii_digit()) {
        if s.len() > 1 && s.starts_with('0') {
            return false;
        }
    }
    true
}

fn is_valid_numeric(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    if !s.chars().all(|c| c.is_ascii_digit()) {
        return false;
    }
    if s.len() > 1 && s.starts_with('0') {
        return false;
    }
    true
}

fn parse_version(line: &str) -> Option<(String, String, String, Option<String>, Option<String>)> {
    let (rest, build) = match line.find('+') {
        Some(idx) => (&line[..idx], Some(line[idx + 1..].to_string())),
        None => (line, None),
    };

    let (core, prerelease) = match rest.find('-') {
        Some(idx) => (&rest[..idx], Some(rest[idx + 1..].to_string())),
        None => (rest, None),
    };

    let parts: Vec<&str> = core.split('.').collect();
    if parts.len() != 3 {
        return None;
    }
    let (major, minor, patch) = (parts[0], parts[1], parts[2]);

    if !is_valid_numeric(major) || !is_valid_numeric(minor) || !is_valid_numeric(patch) {
        return None;
    }
    if major.len() > 30 || minor.len() > 30 || patch.len() > 30 {
        return None;
    }

    if let Some(pre) = &prerelease {
        let ids: Vec<&str> = pre.split('.').collect();
        for id in &ids {
            if !is_valid_identifier(id) {
                return None;
            }
        }
    }

    if let Some(b) = &build {
        let ids: Vec<&str> = b.split('.').collect();
        for id in &ids {
            if !is_valid_identifier(id) {
                return None;
            }
        }
    }

    Some((major.to_string(), minor.to_string(), patch.to_string(), prerelease, build))
}

fn compare_numeric_strings(a: &str, b: &str) -> std::cmp::Ordering {
    let a_trim = a.trim_start_matches('0');
    let b_trim = b.trim_start_matches('0');
    let a_eff = if a_trim.is_empty() { "0" } else { a_trim };
    let b_eff = if b_trim.is_empty() { "0" } else { b_trim };
    match a_eff.len().cmp(&b_eff.len()) {
        std::cmp::Ordering::Equal => a_eff.cmp(b_eff),
        other => other,
    }
}

fn compare_prerelease(a: &Option<String>, b: &Option<String>) -> std::cmp::Ordering {
    match (a, b) {
        (None, None) => std::cmp::Ordering::Equal,
        (None, Some(_)) => std::cmp::Ordering::Greater,
        (Some(_), None) => std::cmp::Ordering::Less,
        (Some(a_str), Some(b_str)) => {
            let a_ids: Vec<&str> = a_str.split('.').collect();
            let b_ids: Vec<&str> = b_str.split('.').collect();
            let min_len = a_ids.len().min(b_ids.len());
            for i in 0..min_len {
                let a_id = a_ids[i];
                let b_id = b_ids[i];
                let a_num = a_id.chars().all(|c| c.is_ascii_digit());
                let b_num = b_id.chars().all(|c| c.is_ascii_digit());
                let cmp = match (a_num, b_num) {
                    (true, true) => compare_numeric_strings(a_id, b_id),
                    (true, false) => std::cmp::Ordering::Less,
                    (false, true) => std::cmp::Ordering::Greater,
                    (false, false) => a_id.cmp(b_id),
                };
                if cmp != std::cmp::Ordering::Equal {
                    return cmp;
                }
            }
            a_ids.len().cmp(&b_ids.len())
        }
    }
}

fn compare_versions(
    a: &(String, String, String, Option<String>, Option<String>),
    b: &(String, String, String, Option<String>, Option<String>),
) -> std::cmp::Ordering {
    let cmp = compare_numeric_strings(&a.0, &b.0);
    if cmp != std::cmp::Ordering::Equal {
        return cmp;
    }
    let cmp = compare_numeric_strings(&a.1, &b.1);
    if cmp != std::cmp::Ordering::Equal {
        return cmp;
    }
    let cmp = compare_numeric_strings(&a.2, &b.2);
    if cmp != std::cmp::Ordering::Equal {
        return cmp;
    }
    compare_prerelease(&a.3, &b.3)
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = stdout.lock();

    let mut valid: Vec<(usize, String, (String, String, String, Option<String>, Option<String>))> = Vec::new();
    let mut invalid_count = 0usize;

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => {
                writeln!(out, "ERR").unwrap();
                return;
            }
        };
        if line.is_empty() {
            continue;
        }
        match parse_version(&line) {
            Some(parsed) => valid.push((valid.len(), line, parsed)),
            None => invalid_count += 1,
        }
    }

    valid.sort_by(|a, b| {
        let cmp = compare_versions(&a.2, &b.2);
        if cmp == std::cmp::Ordering::Equal {
            a.0.cmp(&b.0)
        } else {
            cmp
        }
    });

    for (_, line, _) in &valid {
        writeln!(out, "{}", line).unwrap();
    }
    writeln!(out, "invalid {}", invalid_count).unwrap();
}
