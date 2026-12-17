use std::io::{self, Read, Write};
use std::cmp::Ordering;

#[derive(Clone, Debug)]
struct Version {
    major: String,
    minor: String,
    patch: String,
    pre: Option<Vec<String>>,
    original: String,
}

fn is_digits(s: &str) -> bool {
    !s.is_empty() && s.bytes().all(|b| b.is_ascii_digit())
}

fn valid_numeric_no_leading_zero(s: &str) -> bool {
    if !is_digits(s) {
        return false;
    }
    if s.len() > 1 && s.as_bytes()[0] == b'0' {
        return false;
    }
    true
}

fn valid_ident(s: &str) -> bool {
    !s.is_empty() && s.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-')
}

fn valid_pre_ident(s: &str) -> bool {
    if !valid_ident(s) {
        return false;
    }
    if is_digits(s) {
        if s.len() > 1 && s.as_bytes()[0] == b'0' {
            return false;
        }
    }
    true
}

fn parse_version(line: &str) -> Option<Version> {
    let bytes = line.as_bytes();
    // find '+'
    let mut build_start: Option<usize> = None;
    for (i, &b) in bytes.iter().enumerate() {
        if b == b'+' {
            build_start = Some(i);
            break;
        }
    }
    let (core_pre, build_part) = match build_start {
        Some(i) => (&line[..i], Some(&line[i + 1..])),
        None => (line, None),
    };
    if let Some(bp) = build_part {
        if bp.is_empty() {
            return None;
        }
        for id in bp.split('.') {
            if !valid_ident(id) {
                return None;
            }
        }
    }
    // find '-'
    let mut pre_start: Option<usize> = None;
    for (i, &b) in core_pre.as_bytes().iter().enumerate() {
        if b == b'-' {
            pre_start = Some(i);
            break;
        }
    }
    let (core, pre_part) = match pre_start {
        Some(i) => (&core_pre[..i], Some(&core_pre[i + 1..])),
        None => (core_pre, None),
    };
    let pre: Option<Vec<String>> = match pre_part {
        Some(pp) => {
            if pp.is_empty() {
                return None;
            }
            let mut ids = Vec::new();
            for id in pp.split('.') {
                if !valid_pre_ident(id) {
                    return None;
                }
                ids.push(id.to_string());
            }
            Some(ids)
        }
        None => None,
    };
    // parse core: MAJOR.MINOR.PATCH
    let parts: Vec<&str> = core.split('.').collect();
    if parts.len() != 3 {
        return None;
    }
    for p in &parts {
        if !valid_numeric_no_leading_zero(p) {
            return None;
        }
    }
    Some(Version {
        major: parts[0].to_string(),
        minor: parts[1].to_string(),
        patch: parts[2].to_string(),
        pre,
        original: line.to_string(),
    })
}

fn cmp_numeric_str(a: &str, b: &str) -> Ordering {
    // compare decimal strings without leading zeros (but could be "0")
    let a_trim = a.trim_start_matches('0');
    let b_trim = b.trim_start_matches('0');
    let a_trim = if a_trim.is_empty() { "0" } else { a_trim };
    let b_trim = if b_trim.is_empty() { "0" } else { b_trim };
    let la = a_trim.len();
    let lb = b_trim.len();
    if la != lb {
        return la.cmp(&lb);
    }
    a_trim.cmp(b_trim)
}

fn cmp_pre_ident(a: &str, b: &str) -> Ordering {
    let a_num = is_digits(a);
    let b_num = is_digits(b);
    match (a_num, b_num) {
        (true, true) => cmp_numeric_str(a, b),
        (true, false) => Ordering::Less,
        (false, true) => Ordering::Greater,
        (false, false) => a.as_bytes().cmp(b.as_bytes()),
    }
}

fn cmp_versions(a: &Version, b: &Version) -> Ordering {
    let c = cmp_numeric_str(&a.major, &b.major);
    if c != Ordering::Equal { return c; }
    let c = cmp_numeric_str(&a.minor, &b.minor);
    if c != Ordering::Equal { return c; }
    let c = cmp_numeric_str(&a.patch, &b.patch);
    if c != Ordering::Equal { return c; }
    match (&a.pre, &b.pre) {
        (None, None) => Ordering::Equal,
        (None, Some(_)) => Ordering::Greater,
        (Some(_), None) => Ordering::Less,
        (Some(pa), Some(pb)) => {
            let n = pa.len().min(pb.len());
            for i in 0..n {
                let c = cmp_pre_ident(&pa[i], &pb[i]);
                if c != Ordering::Equal {
                    return c;
                }
            }
            pa.len().cmp(&pb.len())
        }
    }
}

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }
    let mut valid: Vec<Version> = Vec::new();
    let mut invalid: u64 = 0;
    for line in input.split('\n') {
        let line = line.strip_suffix('\r').unwrap_or(line);
        if line.is_empty() {
            continue;
        }
        match parse_version(line) {
            Some(v) => valid.push(v),
            None => invalid += 1,
        }
    }
    valid.sort_by(|a, b| cmp_versions(a, b));
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for v in &valid {
        let _ = writeln!(out, "{}", v.original);
    }
    let _ = writeln!(out, "invalid {}", invalid);
    let _ = out.flush();
}
