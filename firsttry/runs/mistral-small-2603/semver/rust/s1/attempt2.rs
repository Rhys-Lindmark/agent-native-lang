use std::io::{self, BufRead};
use std::cmp::Ordering;

#[derive(Debug, Clone)]
struct Version {
    major: u32,
    minor: u32,
    patch: u32,
    prerelease: Option<Vec<PrereleaseId>>,
    build: Option<Vec<String>>,
    original: String,
}

#[derive(Debug, Clone, PartialEq)]
enum PrereleaseId {
    Numeric(u32),
    AlphaNumeric(String),
}

impl Version {
    fn parse(s: &str) -> Option<Self> {
        let mut parts = s.splitn(2, '+');
        let base = parts.next().unwrap();
        let build = parts.next();

        let mut base_parts = base.splitn(2, '-');
        let version_part = base_parts.next().unwrap();
        let prerelease = base_parts.next();

        let mut version_nums = version_part.split('.');
        let major = version_nums.next()?.parse::<u32>().ok()?;
        let minor = version_nums.next()?.parse::<u32>().ok()?;
        let patch = version_nums.next()?.parse::<u32>().ok()?;

        if version_nums.next().is_some() {
            return None;
        }

        // Validate version numbers (no leading zeros unless it's 0 itself)
        if version_part.split('.').any(|n| {
            n.len() > 1 && n.starts_with('0') && n.chars().all(|c| c.is_ascii_digit())
        }) {
            return None;
        }

        let prerelease = if let Some(pre) = prerelease {
            let ids: Vec<PrereleaseId> = pre.split('.')
                .map(|id| {
                    if id.is_empty() { return None; }
                    if id.chars().all(|c| c.is_ascii_digit()) {
                        if id.len() > 1 && id.starts_with('0') {
                            return None;
                        }
                        id.parse::<u32>().ok().map(PrereleaseId::Numeric)
                    } else {
                        Some(PrereleaseId::AlphaNumeric(id.to_string()))
                    }
                })
                .collect::<Option<Vec<_>>>()?;
            Some(ids)
        } else {
            None
        };

        // Validate build metadata
        if let Some(build_part) = build {
            let ids: Vec<String> = build_part.split('.').map(|s| s.to_string()).collect();
            if ids.iter().any(|id| id.is_empty()) {
                return None;
            }
        }

        Some(Version {
            major,
            minor,
            patch,
            prerelease,
            build: build.map(|b| b.split('.').map(|s| s.to_string()).collect()),
            original: s.to_string(),
        })
    }

    fn cmp(&self, other: &Version) -> Ordering {
        match self.major.cmp(&other.major) {
            Ordering::Equal => match self.minor.cmp(&other.minor) {
                Ordering::Equal => match self.patch.cmp(&other.patch) {
                    Ordering::Equal => {
                        match (&self.prerelease, &other.prerelease) {
                            (None, None) => Ordering::Equal,
                            (Some(_), None) => Ordering::Greater,  // Versions with prerelease are lower
                            (None, Some(_)) => Ordering::Less,
                            (Some(a), Some(b)) => {
                                for (a_id, b_id) in a.iter().zip(b.iter()) {
                                    match a_id.cmp(b_id) {
                                        Ordering::Equal => continue,
                                        ord => return ord,
                                    }
                                }
                                a.len().cmp(&b.len())
                            }
                        }
                    },
                    ord => ord,
                },
                ord => ord,
            },
            ord => ord,
        }
    }
}

impl PartialOrd for Version {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl PartialEq for Version {
    fn eq(&self, other: &Self) -> bool {
        self.cmp(other) == Ordering::Equal
    }
}

impl Eq for Version {}

impl Ord for Version {
    fn cmp(&self, other: &Self) -> Ordering {
        self.cmp(other)
    }
}

impl PrereleaseId {
    fn cmp(&self, other: &Self) -> Ordering {
        match (self, other) {
            (PrereleaseId::Numeric(a), PrereleaseId::Numeric(b)) => a.cmp(b),
            (PrereleaseId::Numeric(_), PrereleaseId::AlphaNumeric(_)) => Ordering::Less,
            (PrereleaseId::AlphaNumeric(_), PrereleaseId::Numeric(_)) => Ordering::Greater,
            (PrereleaseId::AlphaNumeric(a), PrereleaseId::AlphaNumeric(b)) => a.cmp(b),
        }
    }
}

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();

    let mut versions = Vec::new();
    let mut invalid_count = 0;
    let mut valid_lines = Vec::new();
    let mut original_indices = Vec::new();

    while let Some(Ok(line)) = lines.next() {
        if line.trim().is_empty() {
            continue;
        }

        if let Some(version) = Version::parse(&line) {
            versions.push(version);
            valid_lines.push(line);
            original_indices.push(valid_lines.len() - 1);
        } else {
            invalid_count += 1;
        }
    }

    // Sort versions while maintaining original order for equal versions
    versions.sort_by(|a, b| {
        let cmp = a.cmp(b);
        if cmp == Ordering::Equal {
            original_indices[versions.iter().position(|v| v == a).unwrap()]
                .cmp(&original_indices[versions.iter().position(|v| v == b).unwrap()])
        } else {
            cmp
        }
    });

    for version in versions {
        println!("{}", version.original);
    }

    println!("invalid {}", invalid_count);
}
