use std::cmp::Ordering;
use std::io::{self, BufRead};

#[derive(Debug, Clone)]
struct Version {
    major: u32,
    minor: u32,
    patch: u32,
    prerelease: Option<Vec<Identifier>>,
    original: String,
}

#[derive(Debug, Clone, PartialEq, Eq)]
enum Identifier {
    Numeric(u32),
    Alphanumeric(String),
}

impl Identifier {
    fn parse(s: &str) -> Option<Self> {
        if s.is_empty() {
            return None;
        }
        if s.chars().all(|c| c.is_ascii_digit()) {
            if s.len() > 1 && s.starts_with('0') {
                return None;
            }
            s.parse::<u32>().ok().map(Identifier::Numeric)
        } else {
            Some(Identifier::Alphanumeric(s.to_string()))
        }
    }
}

impl PartialOrd for Identifier {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for Identifier {
    fn cmp(&self, other: &Self) -> Ordering {
        match (self, other) {
            (Identifier::Numeric(a), Identifier::Numeric(b)) => a.cmp(b),
            (Identifier::Numeric(_), Identifier::Alphanumeric(_)) => Ordering::Less,
            (Identifier::Alphanumeric(_), Identifier::Numeric(_)) => Ordering::Greater,
            (Identifier::Alphanumeric(a), Identifier::Alphanumeric(b)) => a.cmp(b),
        }
    }
}

fn parse_version(line: &str) -> Option<Version> {
    let line = line.trim();
    if line.is_empty() {
        return None;
    }

    let mut parts = line.splitn(2, '+');
    let main_part = parts.next().unwrap();
    let build_part = parts.next();

    // Split main part into version and prerelease
    let mut version_parts = main_part.splitn(2, '-');
    let version_str = version_parts.next().unwrap();
    let prerelease_str = version_parts.next();

    // Parse version numbers
    let mut version_numbers = version_str.split('.');
    let major_str = version_numbers.next()?;
    let minor_str = version_numbers.next()?;
    let patch_str = version_numbers.next()?;
    if version_numbers.next().is_some() {
        return None; // Too many version numbers
    }

    // Check for leading zeros
    if (major_str.len() > 1 && major_str.starts_with('0'))
        || (minor_str.len() > 1 && minor_str.starts_with('0'))
        || (patch_str.len() > 1 && patch_str.starts_with('0'))
    {
        return None;
    }

    let major = major_str.parse::<u32>().ok()?;
    let minor = minor_str.parse::<u32>().ok()?;
    let patch = patch_str.parse::<u32>().ok()?;

    // Parse prerelease
    let prerelease = if let Some(pr_str) = prerelease_str {
        let mut identifiers = Vec::new();
        for id in pr_str.split('.') {
            if id.is_empty() {
                return None;
            }
            if let Some(identifier) = Identifier::parse(id) {
                identifiers.push(identifier);
            } else {
                return None;
            }
        }
        if identifiers.is_empty() {
            None
        } else {
            Some(identifiers)
        }
    } else {
        None
    };

    // Validate build part (we don't use it for comparison)
    if let Some(build) = build_part {
        for id in build.split('.') {
            if id.is_empty() {
                return None;
            }
        }
    }

    Some(Version {
        major,
        minor,
        patch,
        prerelease,
        original: line.to_string(),
    })
}

fn main() {
    let stdin = io::stdin();
    let lines = stdin.lock().lines().map_while(Result::ok);

    let mut valid_versions = Vec::new();
    let mut invalid_count = 0;

    for line in lines {
        if let Some(version) = parse_version(&line) {
            valid_versions.push(version);
        } else {
            invalid_count += 1;
        }
    }

    valid_versions.sort_by(|a, b| {
        match a.major.cmp(&b.major) {
            Ordering::Equal => match a.minor.cmp(&b.minor) {
                Ordering::Equal => match a.patch.cmp(&b.patch) {
                    Ordering::Equal => {
                        match (&a.prerelease, &b.prerelease) {
                            (Some(_), None) => Ordering::Less,
                            (None, Some(_)) => Ordering::Greater,
                            (Some(a_ids), Some(b_ids)) => {
                                a_ids.cmp(b_ids)
                            }
                            (None, None) => Ordering::Equal,
                        }
                    }
                    other => other,
                },
                other => other,
            },
            other => other,
        }
    });

    for version in valid_versions {
        println!("{}", version.original);
    }
    println!("invalid {}", invalid_count);
}
