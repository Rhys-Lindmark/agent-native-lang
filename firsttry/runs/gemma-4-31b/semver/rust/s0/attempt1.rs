use std::cmp::Ordering;
use std::io::{self, BufRead};

#[derive(Debug, PartialEq, Eq)]
enum Identifier {
    Numeric(u128),
    Alphanumeric(String),
}

#[derive(Debug, PartialEq, Eq)]
struct SemVer {
    major: u128,
    minor: u128,
    patch: u128,
    prerelease: Vec<Identifier>,
    original: String,
}

fn is_digit(c: char) -> bool {
    c.is_ascii_digit()
}

fn parse_numeric(s: &str) -> Option<u128> {
    if s.is_empty() { return None; }
    if s.len() > 1 && s.starts_with('0') { return None; }
    s.parse::<u128>().ok()
}

fn parse_version(line: &str) -> Option<SemVer> {
    if line.is_empty() { return None; }

    // Split build metadata
    let (base_pre, build) = match line.find('+') {
        Some(idx) => {
            let b = &line[idx + 1..];
            if b.is_empty() { return None; }
            // Validate build identifiers
            for part in b.split('.') {
                if part.is_empty() || !part.chars().all(|c| c.is_ascii_alphanumeric() || c == '-') {
                    return None;
                }
            }
            (&line[..idx], b)
        }
        None => (line, ""),
    };

    // Split prerelease
    let (base, pre) = match base_pre.find('-') {
        Some(idx) => {
            let p = &base_pre[idx + 1..];
            if p.is_empty() { return None; }
            (&base_pre[..idx], p)
        }
        None => (base_pre, ""),
    };

    // Parse MAJOR.MINOR.PATCH
    let parts: Vec<&str> = base.split('.').collect();
    if parts.len() != 3 { return None; }
    
    let major = parse_numeric(parts[0])?;
    let minor = parse_numeric(parts[1])?;
    let patch = parse_numeric(parts[2])?;

    // Parse PRERELEASE
    let mut prerelease_ids = Vec::new();
    if !pre.is_empty() {
        for part in pre.split('.') {
            if part.is_empty() { return None; }
            if !part.chars().all(|c| c.is_ascii_alphanumeric() || c == '-') {
                return None;
            }
            if let Some(n) = parse_numeric(part) {
                prerelease_ids.push(Identifier::Numeric(n));
            } else {
                prerelease_ids.push(Identifier::Alphanumeric(part.to_string()));
            }
        }
    }

    Some(SemVer {
        major,
        minor,
        patch,
        prerelease: prerelease_ids,
        original: line.to_string(),
    })
}

impl PartialOrd for SemVer {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for SemVer {
    fn cmp(&self, other: &Self) -> Ordering {
        let res = self.major.cmp(&other.major)
            .then(self.minor.cmp(&other.minor))
            .then(self.patch.cmp(&other.patch));
        
        if res != Ordering::Equal { return res; }

        match (self.prerelease.is_empty(), other.prerelease.is_empty()) {
            (true, true) => Ordering::Equal,
            (true, false) => Ordering::Greater,
            (false, true) => Ordering::Less,
            (false, false) => {
                let len = std::cmp::min(self.prerelease.len(), other.prerelease.len());
                for i in 0..len {
                    let cmp = match (&self.prerelease[i], &other.prerelease[i]) {
                        (Identifier::Numeric(a), Identifier::Numeric(b)) => a.cmp(b),
                        (Identifier::Alphanumeric(a), Identifier::Alphanumeric(b)) => a.cmp(b),
                        (Identifier::Numeric(_), Identifier::Alphanumeric(_)) => Ordering::Less,
                        (Identifier::Alphanumeric(_), Identifier::Numeric(_)) => Ordering::Greater,
                    };
                    if cmp != Ordering::Equal { return cmp; }
                }
                self.prerelease.len().cmp(&other.prerelease.len())
            }
        }
    }
}

fn main() {
    let stdin = io::stdin();
    let lines = stdin.lock().lines();
    let mut valid_versions = Vec::new();
    let mut invalid_count = 0;

    for line_res in lines {
        let line = match line_res {
            Ok(l) => l,
            Err(_) => continue,
        };
        if line.trim().is_empty() && line.is_empty() { continue; }
        if line.is_empty() { continue; }

        match parse_version(&line) {
            Some(v) => valid_versions.push(v),
            None => {
                // Check if it was actually an empty line (whitespace only)
                if !line.trim().is_empty() || !line.is_empty() {
                    invalid_count += 1;
                }
            }
        }
    }

    // Stable sort to preserve input order for equal precedence
    valid_versions.sort_by(|a, b| a.cmp(b));

    for v in valid_versions {
        println!("{}", v.original);
    }
    println!("invalid {}", invalid_count);
}
