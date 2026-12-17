use std::cmp::Ordering;
use std::io::{self, BufRead};

#[derive(PartialEq, Eq)]
enum Identifier {
    Numeric(Vec<u8>), // Store as bytes to handle up to 30 digits
    Alphanumeric(String),
}

impl Identifier {
    fn parse(s: &str) -> Option<Self> {
        if s.is_empty() { return None; }
        if s.chars().all(|c| c.is_ascii_digit()) {
            if s.len() > 1 && s.starts_with('0') { return None; }
            Some(Identifier::Numeric(s.as_bytes().to_vec()))
        } else {
            if s.chars().all(|c| c.is_ascii_alphanumeric() || c == '-') {
                Some(Identifier::Alphanumeric(s.to_string()))
            } else {
                None
            }
        }
    }
}

impl Ord for Identifier {
    fn cmp(&self, other: &Self) -> Ordering {
        match (self, other) {
            (Identifier::Numeric(a), Identifier::Numeric(b)) => {
                if a.len() != b.len() {
                    a.len().cmp(&b.len())
                } else {
                    a.cmp(b)
                }
            }
            (Identifier::Alphanumeric(a), Identifier::Alphanumeric(b)) => a.cmp(b),
            (Identifier::Numeric(_), Identifier::Alphanumeric(_)) => Ordering::Less,
            (Identifier::Alphanumeric(_), Identifier::Numeric(_)) => Ordering::Greater,
        }
    }
}

impl PartialOrd for Identifier {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

#[derive(Eq)]
struct SemVer {
    major: Vec<u8>,
    minor: Vec<u8>,
    patch: Vec<u8>,
    prerelease: Vec<Identifier>,
    original: String,
    index: usize,
}

impl SemVer {
    fn parse_num(s: &str) -> Option<Vec<u8>> {
        if s.is_empty() { return None; }
        if s.len() > 1 && s.starts_with('0') { return None; }
        if s.chars().all(|c| c.is_ascii_digit()) {
            Some(s.as_bytes().to_vec())
        } else {
            None
        }
    }

    fn compare_nums(a: &[u8], b: &[u8]) -> Ordering {
        if a.len() != b.len() {
            a.len().cmp(&b.len())
        } else {
            a.cmp(b)
        }
    }
}

impl PartialEq for SemVer {
    fn eq(&self, other: &Self) -> bool {
        self.cmp(other) == Ordering::Equal
    }
}

impl Eq {}

impl PartialOrd for SemVer {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for SemVer {
    fn cmp(&self, other: &Self) -> Ordering {
        let res = SemVer::compare_nums(&self.major, &other.major)
            .then(SemVer::compare_nums(&self.minor, &other.minor))
            .then(SemVer::compare_nums(&self.patch, &other.patch));
        
        if res != Ordering::Equal { return res; }

        match (self.prerelease.is_empty(), other.prerelease.is_empty()) {
            (true, true) => Ordering::Equal,
            (true, false) => Ordering::Greater,
            (false, true) => Ordering::Less,
            (false, false) => {
                let len = std::cmp::min(self.prerelease.len(), other.prerelease.len());
                for i in 0..len {
                    let c = self.prerelease[i].cmp(&other.prerelease[i]);
                    if c != Ordering::Equal { return c; }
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
    let mut global_idx = 0;

    for line_result in lines {
        let line = match line_result {
            Ok(l) => l,
            Err(_) => break,
        };
        if line.trim_end().is_empty() && line.is_empty() { continue; }
        if line.is_empty() { continue; }

        global_idx += 1;
        if let Some(sv) = parse_semver(&line, global_idx) {
            valid_versions.push(sv);
        } else {
            invalid_count += 1;
        }
    }

    // Stable sort by precedence, then by original input order
    valid_versions.sort_by(|a, b| a.cmp(b).then(a.index.cmp(&b.index)));

    for sv in valid_versions {
        println!("{}", sv.original);
    }
    println!("invalid {}", invalid_count);
}

fn parse_semver(s: &str, idx: usize) -> Option<SemVer> {
    let (main_part, build_part) = match s.split_once('+') {
        Some((m, b)) => {
            if b.is_empty() { return None; }
            if !b.chars().all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '.') { return None; }
            if b.split('.').any(|part| part.is_empty()) { return None; }
            (m, b)
        }
        None => (s, ""),
    };

    let (version_part, pre_part) = match main_part.split_once('-') {
        Some((v, p)) => {
            if p.is_empty() { return None; }
            if !p.chars().all(|c| c.is_ascii_alphanumeric() || c == '-' || c == '.') { return None; }
            if p.split('.').any(|part| part.is_empty()) { return None; }
            (v, p)
        }
        None => (main_part, ""),
    };

    let v_parts: Vec<&str> = version_part.split('.').collect();
    if v_parts.len() != 3 { return None; }

    let major = SemVer::parse_num(v_parts[0])?;
    let minor = SemVer::parse_num(v_parts[1])?;
    let patch = SemVer::parse_num(v_parts[2])?;

    let mut prerelease = Vec::new();
    if !pre_part.is_empty() {
        for part in pre_part.split('.') {
            prerelease.push(Identifier::parse(part)?);
        }
    }

    Some(SemVer {
        major,
        minor,
        patch,
        prerelease,
        original: s.to_string(),
        index: idx,
    })
}
