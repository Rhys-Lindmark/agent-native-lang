use std::collections::HashMap;
use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        print_err();
        return;
    }

    match run(&input) {
        Some(out) => {
            let mut stdout = io::stdout();
            if stdout.write_all(out.as_bytes()).is_err() {
                print_err();
            }
        }
        None => print_err(),
    }
}

fn print_err() {
    let _ = io::stdout().write_all(b"ERR\n");
}

fn run(input: &str) -> Option<String> {
    let (g_name, v_name, rest) = parse_first_line(input)?;

    let mut records = parse_csv(rest)?;
    if records.is_empty() {
        return Some(String::new());
    }

    let header = records.remove(0);
    if header.is_empty() {
        return None;
    }

    let mut seen = std::collections::HashSet::new();
    for h in &header {
        if !seen.insert(h.as_str()) {
            return None;
        }
    }

    let g_idx = header.iter().position(|h| h == &g_name)?;
    let v_idx = header.iter().position(|h| h == &v_name)?;
    if g_idx == v_idx {
        return None;
    }

    let ncols = header.len();
    let mut sums: HashMap<String, i128> = HashMap::new();

    for rec in records {
        if rec.len() != ncols {
            return None;
        }
        let val = parse_int(&rec[v_idx])?;
        let key = rec[g_idx].clone();
        *sums.entry(key).or_insert(0) += val;
    }

    if sums.is_empty() {
        return Some(String::new());
    }

    let mut keys: Vec<_> = sums.keys().cloned().collect();
    keys.sort_by(|a, b| a.as_bytes().cmp(b.as_bytes()));

    let mut out = String::new();
    for k in keys {
        let v = sums.get(&k).unwrap();
        out.push_str(&k);
        out.push('\t');
        out.push_str(&v.to_string());
        out.push('\n');
    }
    Some(out)
}

fn parse_first_line(input: &str) -> Option<(String, String, &str)> {
    let nl = input.find('\n')?;
    let line = &input[..nl];
    let rest = &input[nl + 1..];
    let mut parts = line.split(' ');
    let g = parts.next()?;
    let v = parts.next()?;
    if parts.next().is_some() || g.is_empty() || v.is_empty() {
        return None;
    }
    Some((g.to_string(), v.to_string(), rest))
}

fn parse_csv(s: &str) -> Option<Vec<Vec<String>>> {
    let bytes = s.as_bytes();
    let mut records: Vec<Vec<String>> = Vec::new();
    let mut fields: Vec<String> = Vec::new();
    let mut field = String::new();
    let mut i = 0usize;
    let n = bytes.len();

    let mut at_field_start = true;
    let mut in_quotes = false;
    let mut quoted_field = false;
    let mut record_has_content = false;

    while i < n {
        let b = bytes[i];

        if in_quotes {
            if b == b'"' {
                if i + 1 < n && bytes[i + 1] == b'"' {
                    field.push('"');
                    record_has_content = true;
                    i += 2;
                } else {
                    in_quotes = false;
                    i += 1;
                    if i < n {
                        let next = bytes[i];
                        if next != b',' && next != b'\n' {
                            return None;
                        }
                    }
                }
            } else {
                field.push(b as char);
                record_has_content = true;
                i += 1;
            }
        } else {
            if at_field_start && b == b'"' {
                in_quotes = true;
                quoted_field = true;
                at_field_start = false;
                record_has_content = true;
                i += 1;
            } else if b == b'"' {
                return None;
            } else if b == b',' {
                fields.push(std::mem::take(&mut field));
                at_field_start = true;
                quoted_field = false;
                record_has_content = true;
                i += 1;
            } else if b == b'\n' {
                if !record_has_content && fields.is_empty() && field.is_empty() {
                    i += 1;
                    at_field_start = true;
                    quoted_field = false;
                    continue;
                }
                fields.push(std::mem::take(&mut field));
                records.push(std::mem::take(&mut fields));
                at_field_start = true;
                quoted_field = false;
                record_has_content = false;
                i += 1;
            } else {
                field.push(b as char);
                record_has_content = true;
                at_field_start = false;
                i += 1;
            }
            let _ = quoted_field;
        }
    }

    if in_quotes {
        return None;
    }

    if !field.is_empty() || !fields.is_empty() || record_has_content {
        fields.push(field);
        records.push(fields);
    }

    Some(records)
}

fn parse_int(s: &str) -> Option<i128> {
    let b = s.as_bytes();
    if b.is_empty() {
        return None;
    }
    let mut i = 0;
    let neg = if b[0] == b'-' {
        i = 1;
        true
    } else {
        false
    };
    if i >= b.len() {
        return None;
    }
    let mut val: i128 = 0;
    while i < b.len() {
        if !b[i].is_ascii_digit() {
            return None;
        }
        val = val.checked_mul(10)?.checked_add((b[i] - b'0') as i128)?;
        i += 1;
    }
    Some(if neg { -val } else { val })
}
