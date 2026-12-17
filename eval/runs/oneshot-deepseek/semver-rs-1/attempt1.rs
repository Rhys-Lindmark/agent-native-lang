use std::io::{self, Read, Write};
use std::cmp::Ordering;

#[derive(Debug, Clone)]
struct Version {
    major: String,
    minor: String,
    patch: String,
    prerelease: Option<Vec<String>>,
    original: String,
    index: usize,
}

fn parse_number(s: &str) -> Option<String> {
    if s.is_empty() {
        return None;
    }
    if !s.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    if s.len() > 1 && s.starts_with('0') {
        return None;
    }
    if s.len() > 30 {
        return None;
    }
    Some(s.to_string())
}

fn parse_identifiers(s: &str, allow_leading_zero: bool) -> Option<Vec<String>> {
    if s.is_empty() {
        return None;
    }
    let parts: Vec<&str> = s.split('.').collect();
    let mut result = Vec::new();
    for p in parts {
        if p.is_empty() {
            return None;
        }
        if !p.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-') {
            return None;
        }
        if !allow_leading_zero && p.bytes().all(|b| b.is_ascii_digit()) {
            if p.len() > 1 && p.starts_with('0') {
                return None;
            }
        }
        result.push(p.to_string());
    }
    Some(result)
}

fn parse_line(line: &str, index: usize) -> Option<Version> {
    let s = line;
    // Find build part: '+' - only one allowed
    let plus_pos = s.find('+');
    let (before_build, build_part) = match plus_pos {
        Some(p) => (&s[..p], Some(&s[p + 1..])),
        None => (s, None),
    };
    // Validate build
    if let Some(b) = build_part {
        parse_identifiers(b, true)?;
    }
    // Find prerelease: first '-' after core
    let dash_pos = before_build.find('-');
    let (core, pre_part) = match dash_pos {
        Some(p) => (&before_build[..p], Some(&before_build[p + 1..])),
        None => (before_build, None),
    };
    // Validate prerelease
    let prerelease = if let Some(p) = pre_part {
        Some(parse_identifiers(p, false)?)
    } else {
        None
    };
    // Parse core: MAJOR.MINOR.PATCH
    let core_parts: Vec<&str> = core.split('.').collect();
    if core_parts.len() != 3 {
        return None;
    }
    let major = parse_number(core_parts[0])?;
    let minor = parse_number(core_parts[1])?;
    let patch = parse_number(core_parts[2])?;
    Some(Version {
        major,
        minor,
        patch,
        prerelease,
        original: line.to_string(),
        index,
    })
}

fn cmp_numeric_str(a: &str, b: &str) -> Ordering {
    // compare decimal strings numerically (no leading zeros guaranteed)
    if a.len() != b.len() {
        return a.len().cmp(&b.len());
    }
    a.cmp(b)
}

fn cmp_prerelease(a: &Option<Vec<String>>, b: &Option<Vec<String>>) -> Ordering {
    match (a, b) {
        (None, None) => Ordering::Equal,
        (None, Some(_)) => Ordering::Greater,
        (Some(_), None) => Ordering::Less,
        (Some(x), Some(y)) => {
            let mut i = 0;
            loop {
                if i >= x.len() && i >= y.len() {
                    return Ordering::Equal;
                }
                if i >= x.len() {
                    return Ordering::Less;
                }
                if i >= y.len() {
                    return Ordering::Greater;
                }
                let xi = &x[i];
                let yi = &y[i];
                let xn = xi.bytes().all(|b| b.is_ascii_digit());
                let yn = yi.bytes().all(|b| b.is_ascii_digit());
                let ord = match (xn, yn) {
                    (true, true) => cmp_numeric_str(xi, yi),
                    (true, false) => Ordering::Less,
                    (false, true) => Ordering::Greater,
                    (false, false) => xi.as_bytes().cmp(yi.as_bytes()),
                };
                if ord != Ordering::Equal {
                    return ord;
                }
                i += 1;
            }
        }
    }
}

fn cmp_version(a: &Version, b: &Version) -> Ordering {
    let o = cmp_numeric_str(&a.major, &b.major);
    if o != Ordering::Equal { return o; }
    let o = cmp_numeric_str(&a.minor, &b.minor);
    if o != Ordering::Equal { return o; }
    let o = cmp_numeric_str(&a.patch, &b.patch);
    if o != Ordering::Equal { return o; }
    cmp_prerelease(&a.prerelease, &b.prerelease)
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();
    let mut valid: Vec<Version> = Vec::new();
    let mut invalid = 0usize;
    let mut idx = 0usize;
    for line in input.split('\n') {
        let line = line.strip_suffix('\r').unwrap_or(line);
        if line.is_empty() {
            continue;
        }
        match parse_line(line, idx) {
            Some(v) => valid.push(v),
            None => invalid += 1,
        }
        idx += 1;
    }
    valid.sort_by(|a, b| {
        let o = cmp_version(a, b);
        if o == Ordering::Equal { a.index.cmp(&b.index) } else { o }
    });
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for v in &valid {
        writeln!(out, "{}", v.original).unwrap();
    }
    writeln!(out, "invalid {}", invalid).unwrap();
}
