use std::cmp::Ordering;
use std::io::{self, BufRead, Write};

#[derive(Clone, Debug)]
enum Ident {
    Num(String), // canonical numeric string without leading zeros
    Alpha(String),
}

#[derive(Clone, Debug)]
struct Version<'a> {
    line: &'a str,
    major: String,
    minor: String,
    patch: String,
    pre: Option<Vec<Ident>>,
}

fn parse_numeric_canonical(s: &str) -> Option<String> {
    if s.is_empty() {
        return None;
    }
    if !s.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    if s.len() > 1 && s.starts_with('0') {
        return None;
    }
    Some(s.to_string())
}

fn is_ident_char(b: u8) -> bool {
    b.is_ascii_alphanumeric() || b == b'-'
}

fn parse_prerelease(s: &str) -> Option<Vec<Ident>> {
    if s.is_empty() {
        return None;
    }
    let mut out = Vec::new();
    for part in s.split('.') {
        if part.is_empty() {
            return None;
        }
        if !part.bytes().all(is_ident_char) {
            return None;
        }
        let all_digits = part.bytes().all(|b| b.is_ascii_digit());
        if all_digits {
            if part.len() > 1 && part.starts_with('0') {
                return None;
            }
            out.push(Ident::Num(part.to_string()));
        } else {
            out.push(Ident::Alpha(part.to_string()));
        }
    }
    Some(out)
}

fn parse_build(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    for part in s.split('.') {
        if part.is_empty() {
            return false;
        }
        if !part.bytes().all(is_ident_char) {
            return false;
        }
    }
    true
}

fn parse_version(line: &str) -> Option<Version<'_>> {
    // Find optional build after '+'
    let (core_and_pre, build_part) = match line.find('+') {
        Some(i) => (&line[..i], Some(&line[i + 1..])),
        None => (line, None),
    };
    if let Some(b) = build_part {
        if !parse_build(b) {
            return None;
        }
        // Ensure no other '+' in core_and_pre
        if core_and_pre.contains('+') {
            return None;
        }
    }

    // Find optional prerelease after '-'
    let (core, pre_part) = match core_and_pre.find('-') {
        Some(i) => (&core_and_pre[..i], Some(&core_and_pre[i + 1..])),
        None => (core_and_pre, None),
    };

    let pre = match pre_part {
        Some(p) => Some(parse_prerelease(p)?),
        None => None,
    };

    let mut parts = core.split('.');
    let major = parts.next()?;
    let minor = parts.next()?;
    let patch = parts.next()?;
    if parts.next().is_some() {
        return None;
    }

    let major = parse_numeric_canonical(major)?;
    let minor = parse_numeric_canonical(minor)?;
    let patch = parse_numeric_canonical(patch)?;

    Some(Version {
        line,
        major,
        minor,
        patch,
        pre,
    })
}

fn cmp_numeric_str(a: &str, b: &str) -> Ordering {
    // Both canonical (no leading zeros)
    a.len().cmp(&b.len()).then_with(|| a.cmp(b))
}

fn cmp_ident(a: &Ident, b: &Ident) -> Ordering {
    match (a, b) {
        (Ident::Num(x), Ident::Num(y)) => cmp_numeric_str(x, y),
        (Ident::Num(_), Ident::Alpha(_)) => Ordering::Less,
        (Ident::Alpha(_), Ident::Num(_)) => Ordering::Greater,
        (Ident::Alpha(x), Ident::Alpha(y)) => x.as_bytes().cmp(y.as_bytes()),
    }
}

fn cmp_version(a: &Version, b: &Version) -> Ordering {
    cmp_numeric_str(&a.major, &b.major)
        .then_with(|| cmp_numeric_str(&a.minor, &b.minor))
        .then_with(|| cmp_numeric_str(&a.patch, &b.patch))
        .then_with(|| match (&a.pre, &b.pre) {
            (None, None) => Ordering::Equal,
            (None, Some(_)) => Ordering::Greater,
            (Some(_), None) => Ordering::Less,
            (Some(pa), Some(pb)) => {
                let n = pa.len().min(pb.len());
                for i in 0..n {
                    let c = cmp_ident(&pa[i], &pb[i]);
                    if c != Ordering::Equal {
                        return c;
                    }
                }
                pa.len().cmp(&pb.len())
            }
        })
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    let mut versions: Vec<Version<'static>> = Vec::new();
    let mut invalid: usize = 0;

    // Read all lines into owned storage so Version can borrow from it.
    let mut lines: Vec<String> = Vec::new();
    for line_res in stdin.lock().lines() {
        let line = match line_res {
            Ok(l) => l,
            Err(_) => break,
        };
        // Strip trailing '\r' if present (Windows line endings)
        let line = if line.ends_with('\r') {
            line[..line.len() - 1].to_string()
        } else {
            line
        };
        lines.push(line);
    }

    // Now parse, using references into `lines` which lives long enough.
    let lines_ref: &'static Vec<String> = Box::leak(Box::new(lines));
    for line in lines_ref.iter() {
        if line.is_empty() {
            continue;
        }
        match parse_version(line.as_str()) {
            Some(v) => versions.push(v),
            None => invalid += 1,
        }
    }

    // Stable sort by precedence
    versions.sort_by(|a, b| cmp_version(a, b));

    for v in &versions {
        let _ = writeln!(out, "{}", v.line);
    }
    let _ = writeln!(out, "invalid {}", invalid);
}
