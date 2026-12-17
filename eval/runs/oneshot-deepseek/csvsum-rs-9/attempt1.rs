use std::io::{self, Read};
use std::collections::BTreeMap;

fn parse_csv(input: &str, g: &str, v: &str) -> Result<Option<String>, ()> {
    let bytes = input.as_bytes();
    let n = bytes.len();
    let mut pos = 0;

    // Parse all records as Vec<Vec<String>>
    let mut records: Vec<Vec<String>> = Vec::new();

    loop {
        // Check if we're at end
        if pos >= n {
            break;
        }

        // Parse one record
        let mut fields: Vec<String> = Vec::new();
        let mut record_is_empty_line = false;

        // Handle empty line: if at pos we have '\n' immediately
        if bytes[pos] == b'\n' {
            // Empty line - skip
            pos += 1;
            continue;
        }

        loop {
            // Parse one field starting at pos
            let mut field = String::new();
            if pos < n && bytes[pos] == b'"' {
                // Quoted field
                pos += 1; // skip opening quote
                loop {
                    if pos >= n {
                        return Err(()); // unclosed quote
                    }
                    if bytes[pos] == b'"' {
                        if pos + 1 < n && bytes[pos + 1] == b'"' {
                            field.push('"');
                            pos += 2;
                        } else {
                            pos += 1; // skip closing quote
                            break;
                        }
                    } else {
                        // any char including newline
                        let ch = input[pos..].chars().next().unwrap();
                        field.push(ch);
                        pos += ch.len_utf8();
                    }
                }
                // After closing quote, must be comma, newline, or EOF
                if pos < n && bytes[pos] != b',' && bytes[pos] != b'\n' {
                    return Err(());
                }
            } else {
                // Unquoted field
                while pos < n && bytes[pos] != b',' && bytes[pos] != b'\n' {
                    if bytes[pos] == b'"' {
                        return Err(()); // quote in unquoted field
                    }
                    let ch = input[pos..].chars().next().unwrap();
                    field.push(ch);
                    pos += ch.len_utf8();
                }
            }

            fields.push(field);

            if pos >= n {
                break;
            }
            if bytes[pos] == b',' {
                pos += 1;
                // continue to next field
            } else if bytes[pos] == b'\n' {
                pos += 1;
                break;
            }
        }

        records.push(fields);
    }

    if records.is_empty() {
        return Ok(None);
    }

    // First record is header
    let header = &records[0];
    // Check distinct
    {
        let mut seen = std::collections::HashSet::new();
        for h in header {
            if !seen.insert(h.clone()) {
                return Err(());
            }
        }
    }

    let g_idx = header.iter().position(|h| h == g).ok_or(())?;
    let v_idx = header.iter().position(|h| h == v).ok_or(())?;

    let mut sums: BTreeMap<String, i128> = BTreeMap::new();

    for rec in &records[1..] {
        if rec.len() != header.len() {
            return Err(());
        }
        let val_str = &rec[v_idx];
        let val = parse_int(val_str).ok_or(())?;
        let key = rec[g_idx].clone();
        *sums.entry(key).or_insert(0) += val;
    }

    if sums.is_empty() {
        return Ok(None);
    }

    let mut out = String::new();
    for (k, v) in sums {
        out.push_str(&k);
        out.push('\t');
        out.push_str(&v.to_string());
        out.push('\n');
    }
    Ok(Some(out))
}

fn parse_int(s: &str) -> Option<i128> {
    let b = s.as_bytes();
    if b.is_empty() {
        return None;
    }
    let mut i = 0;
    let neg = if b[0] == b'-' {
        i = 1;
        if b.len() == 1 {
            return None;
        }
        true
    } else {
        false
    };
    let mut val: i128 = 0;
    while i < b.len() {
        let c = b[i];
        if !c.is_ascii_digit() {
            return None;
        }
        val = val.checked_mul(10)?.checked_add((c - b'0') as i128)?;
        i += 1;
    }
    Some(if neg { -val } else { val })
}

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    // First line: G V
    let first_nl = input.find('\n');
    let (first_line, rest) = match first_nl {
        Some(i) => (&input[..i], &input[i + 1..]),
        None => (input.as_str(), ""),
    };

    // Parse G and V from first line
    let parts: Vec<&str> = first_line.split(' ').collect();
    if parts.len() != 2 || parts[0].is_empty() || parts[1].is_empty() {
        println!("ERR");
        return;
    }
    let g = parts[0];
    let v = parts[1];

    match parse_csv(rest, g, v) {
        Ok(Some(out)) => print!("{}", out),
        Ok(None) => {}
        Err(()) => println!("ERR"),
    }
}
