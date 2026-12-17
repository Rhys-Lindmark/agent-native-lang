use std::collections::BTreeMap;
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
            let _ = stdout.write_all(out.as_bytes());
        }
        None => print_err(),
    }
}

fn print_err() {
    let mut stdout = io::stdout();
    let _ = stdout.write_all(b"ERR\n");
}

#[derive(Debug)]
enum CsvError {
    Invalid,
}

fn parse_csv(input: &str) -> Result<Vec<Vec<String>>, CsvError> {
    let bytes = input.as_bytes();
    let mut records: Vec<Vec<String>> = Vec::new();
    let mut fields: Vec<String> = Vec::new();
    let mut field = String::new();
    let mut i = 0usize;
    let n = bytes.len();

    // We need to know if we're at the start of a record to skip empty lines.
    // An empty line is a record consisting of a single empty field.
    let mut at_record_start = true;

    loop {
        if i >= n {
            // End of input.
            if at_record_start && fields.is_empty() && field.is_empty() {
                // Nothing pending.
                break;
            }
            // Finish current field/record.
            if at_record_start && fields.is_empty() && field.is_empty() {
                break;
            }
            fields.push(field.clone());
            field.clear();
            // Validate record: skip if single empty field
            if !(fields.len() == 1 && fields[0].is_empty()) {
                records.push(std::mem::take(&mut fields));
            } else {
                fields.clear();
            }
            break;
        }

        let c = bytes[i];

        if at_record_start {
            // Beginning of a record: check for empty line (newline immediately).
            if c == b'\n' {
                // Empty record (single empty field) -> skip.
                i += 1;
                // stay at_record_start = true
                continue;
            }
            at_record_start = false;
        }

        if c == b'"' {
            // Quoted field must start at beginning of field (field empty).
            if !field.is_empty() {
                return Err(CsvError::Invalid);
            }
            i += 1;
            // Parse quoted content.
            loop {
                if i >= n {
                    return Err(CsvError::Invalid);
                }
                let qc = bytes[i];
                if qc == b'"' {
                    if i + 1 < n && bytes[i + 1] == b'"' {
                        field.push('"');
                        i += 2;
                    } else {
                        // Closing quote.
                        i += 1;
                        // Must be followed by comma, newline, or EOF.
                        if i >= n {
                            // EOF: finish field and record.
                            fields.push(field.clone());
                            field.clear();
                            if !(fields.len() == 1 && fields[0].is_empty()) {
                                records.push(std::mem::take(&mut fields));
                            } else {
                                fields.clear();
                            }
                            at_record_start = true;
                            return Ok(records);
                        }
                        let after = bytes[i];
                        if after == b',' {
                            fields.push(field.clone());
                            field.clear();
                            i += 1;
                            break;
                        } else if after == b'\n' {
                            fields.push(field.clone());
                            field.clear();
                            i += 1;
                            if !(fields.len() == 1 && fields[0].is_empty()) {
                                records.push(std::mem::take(&mut fields));
                            } else {
                                fields.clear();
                            }
                            at_record_start = true;
                            break;
                        } else {
                            return Err(CsvError::Invalid);
                        }
                    }
                } else {
                    // Regular char inside quotes. Need to handle UTF-8 correctly.
                    // We'll push bytes as chars via UTF-8 decoding.
                    let ch_len = utf8_len(qc);
                    if i + ch_len > n {
                        return Err(CsvError::Invalid);
                    }
                    let s = std::str::from_utf8(&bytes[i..i + ch_len])
                        .map_err(|_| CsvError::Invalid)?;
                    field.push_str(s);
                    i += ch_len;
                }
            }
            // After closing quote handled above (break or return).
            continue;
        }

        // Unquoted field.
        if c == b',' {
            fields.push(field.clone());
            field.clear();
            i += 1;
            continue;
        }
        if c == b'\n' {
            fields.push(field.clone());
            field.clear();
            i += 1;
            if !(fields.len() == 1 && fields[0].is_empty()) {
                records.push(std::mem::take(&mut fields));
            } else {
                fields.clear();
            }
            at_record_start = true;
            continue;
        }
        if c == b'"' {
            // Quote inside unquoted field -> invalid.
            return Err(CsvError::Invalid);
        }
        // Regular char.
        let ch_len = utf8_len(c);
        if i + ch_len > n {
            return Err(CsvError::Invalid);
        }
        let s = std::str::from_utf8(&bytes[i..i + ch_len]).map_err(|_| CsvError::Invalid)?;
        field.push_str(s);
        i += ch_len;
    }

    Ok(records)
}

fn utf8_len(b: u8) -> usize {
    if b < 0x80 {
        1
    } else if b < 0xE0 {
        2
    } else if b < 0xF0 {
        3
    } else {
        4
    }
}

fn parse_int(s: &str) -> Option<i64> {
    let bytes = s.as_bytes();
    if bytes.is_empty() {
        return None;
    }
    let mut i = 0;
    let mut neg = false;
    if bytes[0] == b'-' {
        neg = true;
        i = 1;
        if i >= bytes.len() {
            return None;
        }
    }
    let mut val: i64 = 0;
    let mut any = false;
    while i < bytes.len() {
        let c = bytes[i];
        if !c.is_ascii_digit() {
            return None;
        }
        any = true;
        let d = (c - b'0') as i64;
        val = val.checked_mul(10)?;
        val = val.checked_add(d)?;
        i += 1;
    }
    if !any {
        return None;
    }
    if neg {
        Some(-val)
    } else {
        Some(val)
    }
}

fn run(input: &str) -> Option<String> {
    // First line: "G V"
    let first_line_end = input.find('\n').unwrap_or(input.len());
    let first_line = &input[..first_line_end];
    let rest_start = if first_line_end < input.len() {
        first_line_end + 1
    } else {
        input.len()
    };

    // Parse G and V names.
    let parts: Vec<&str> = first_line.split(' ').collect();
    if parts.len() != 2 {
        return None;
    }
    let g_name = parts[0];
    let v_name = parts[1];
    if g_name.is_empty() || v_name.is_empty() {
        return None;
    }

    let rest = &input[rest_start..];
    let records = match parse_csv(rest) {
        Ok(r) => r,
        Err(_) => return None,
    };

    if records.is_empty() {
        // No header -> invalid? Task says first record is header.
        return None;
    }

    let header = &records[0];
    // Header names must be distinct and include G and V.
    {
        let mut seen = std::collections::HashSet::new();
        for h in header {
            if !seen.insert(h.as_str()) {
                return None;
            }
        }
    }
    let mut g_idx: Option<usize> = None;
    let mut v_idx: Option<usize> = None;
    for (idx, h) in header.iter().enumerate() {
        if h == g_name {
            g_idx = Some(idx);
        }
        if h == v_name {
            v_idx = Some(idx);
        }
    }
    let g_idx = g_idx?;
    let v_idx = v_idx?;

    let ncols = header.len();
    let mut sums: BTreeMap<String, i64> = BTreeMap::new();

    for rec in &records[1..] {
        if rec.len() != ncols {
            return None;
        }
        let v_str = &rec[v_idx];
        let v = parse_int(v_str)?;
        let g = rec[g_idx].clone();
        let entry = sums.entry(g).or_insert(0i64);
        *entry = entry.checked_add(v)?;
    }

    if sums.is_empty() {
        return Some(String::new());
    }

    let mut out = String::new();
    for (g, s) in &sums {
        out.push_str(g);
        out.push('\t');
        out.push_str(&s.to_string());
        out.push('\n');
    }
    Some(out)
}
