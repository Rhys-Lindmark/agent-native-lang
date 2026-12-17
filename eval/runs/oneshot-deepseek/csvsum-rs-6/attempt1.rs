use std::collections::BTreeMap;
use std::io::{self, Read, Write};

fn parse_csv(input: &str) -> Result<Vec<Vec<String>>, ()> {
    let bytes = input.as_bytes();
    let n = bytes.len();
    let mut records: Vec<Vec<String>> = Vec::new();
    let mut i = 0;

    while i < n {
        // Check for empty line (single empty field) -> skip
        // A record is empty line if bytes[i] == '\n'
        if bytes[i] == b'\n' {
            i += 1;
            continue;
        }

        let mut fields: Vec<String> = Vec::new();
        let mut record_done = false;

        loop {
            // Parse one field starting at i
            let mut field = String::new();
            if i < n && bytes[i] == b'"' {
                // Quoted field
                i += 1; // skip opening quote
                loop {
                    if i >= n {
                        return Err(()); // unclosed quote
                    }
                    if bytes[i] == b'"' {
                        if i + 1 < n && bytes[i + 1] == b'"' {
                            field.push('"');
                            i += 2;
                        } else {
                            i += 1; // closing quote
                            break;
                        }
                    } else {
                        // include any byte (including newline, comma)
                        // We need to handle UTF-8 properly. Let's push chars.
                        // Since input is &str, we can get char at position.
                        let ch = input[i..].chars().next().unwrap();
                        field.push(ch);
                        i += ch.len_utf8();
                    }
                }
                // After closing quote, must be comma, newline, or end
                if i < n {
                    if bytes[i] == b',' {
                        // ok
                    } else if bytes[i] == b'\n' {
                        // ok
                    } else {
                        return Err(());
                    }
                }
            } else {
                // Unquoted field: read until comma or newline or end
                loop {
                    if i >= n {
                        break;
                    }
                    let b = bytes[i];
                    if b == b',' || b == b'\n' {
                        break;
                    }
                    if b == b'"' {
                        return Err(()); // quote inside unquoted field
                    }
                    let ch = input[i..].chars().next().unwrap();
                    field.push(ch);
                    i += ch.len_utf8();
                }
            }

            fields.push(field);

            if i >= n {
                record_done = true;
                break;
            }
            if bytes[i] == b',' {
                i += 1;
                // continue to next field
            } else if bytes[i] == b'\n' {
                i += 1;
                record_done = true;
                break;
            } else {
                // Should not happen given checks above
                return Err(());
            }
        }

        if record_done {
            records.push(fields);
        }
    }

    Ok(records)
}

fn is_valid_integer(s: &str) -> bool {
    let b = s.as_bytes();
    if b.is_empty() {
        return false;
    }
    let mut start = 0;
    if b[0] == b'-' {
        if b.len() == 1 {
            return false;
        }
        start = 1;
    }
    for &c in &b[start..] {
        if !c.is_ascii_digit() {
            return false;
        }
    }
    true
}

fn parse_integer(s: &str) -> i64 {
    s.parse::<i64>().unwrap()
}

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    // Read first line: G V
    let first_newline = input.find('\n');
    let (first_line, rest) = match first_newline {
        Some(pos) => (&input[..pos], &input[pos + 1..]),
        None => (input.as_str(), ""),
    };

    let parts: Vec<&str> = first_line.split(' ').collect();
    if parts.len() != 2 || parts[0].is_empty() || parts[1].is_empty() {
        println!("ERR");
        return;
    }
    let g_name = parts[0];
    let v_name = parts[1];

    let records = match parse_csv(rest) {
        Ok(r) => r,
        Err(_) => {
            println!("ERR");
            return;
        }
    };

    if records.is_empty() {
        println!("ERR");
        return;
    }

    let header = &records[0];
    // Check distinct
    {
        let mut seen = std::collections::HashSet::new();
        for h in header {
            if !seen.insert(h.as_str()) {
                println!("ERR");
                return;
            }
        }
    }

    let g_idx = match header.iter().position(|h| h == g_name) {
        Some(i) => i,
        None => {
            println!("ERR");
            return;
        }
    };
    let v_idx = match header.iter().position(|h| h == v_name) {
        Some(i) => i,
        None => {
            println!("ERR");
            return;
        }
    };

    let num_cols = header.len();
    let mut sums: BTreeMap<String, i64> = BTreeMap::new();

    for rec in &records[1..] {
        if rec.len() != num_cols {
            println!("ERR");
            return;
        }
        let v_str = &rec[v_idx];
        if !is_valid_integer(v_str) {
            println!("ERR");
            return;
        }
        let v = parse_integer(v_str);
        let g = rec[g_idx].clone();
        *sums.entry(g).or_insert(0) += v;
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for (g, s) in &sums {
        let _ = writeln!(out, "{}\t{}", g, s);
    }
}
