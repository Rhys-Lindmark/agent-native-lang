use std::collections::BTreeMap;
use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    match run(&input) {
        Ok(output) => {
            let stdout = io::stdout();
            let mut handle = stdout.lock();
            let _ = handle.write_all(output.as_bytes());
        }
        Err(()) => {
            println!("ERR");
        }
    }
}

fn run(input: &str) -> Result<String, ()> {
    // Parse first line: "G V"
    let (first_line, rest) = match input.find('\n') {
        Some(pos) => (&input[..pos], &input[pos + 1..]),
        None => (input, ""),
    };

    let header_parts: Vec<&str> = first_line.split(' ').collect();
    if header_parts.len() != 2 {
        return Err(());
    }
    let g_name = header_parts[0];
    let v_name = header_parts[1];
    if g_name.is_empty() || v_name.is_empty() || g_name == v_name {
        return Err(());
    }

    // Parse records from rest
    let records = parse_csv(rest)?;

    // First record is header
    if records.is_empty() {
        return Err(());
    }
    let header = &records[0];
    // Header names must be distinct
    {
        let mut seen = std::collections::HashSet::new();
        for h in header {
            if !seen.insert(h.as_str()) {
                return Err(());
            }
        }
    }
    let g_idx = header.iter().position(|h| h == g_name).ok_or(())?;
    let v_idx = header.iter().position(|h| h == v_name).ok_or(())?;

    let mut sums: BTreeMap<String, i64> = BTreeMap::new();

    for rec in &records[1..] {
        if rec.len() != header.len() {
            return Err(());
        }
        let v_str = &rec[v_idx];
        let val = parse_int(v_str)?;
        let group = rec[g_idx].clone();
        let entry = sums.entry(group).or_insert(0);
        *entry = entry.checked_add(val).ok_or(())?;
    }

    let mut out = String::new();
    for (k, v) in sums {
        out.push_str(&k);
        out.push('\t');
        out.push_str(&v.to_string());
        out.push('\n');
    }
    Ok(out)
}

fn parse_int(s: &str) -> Result<i64, ()> {
    if s.is_empty() {
        return Err(());
    }
    let bytes = s.as_bytes();
    let mut i = 0;
    if bytes[0] == b'-' {
        i = 1;
        if bytes.len() == 1 {
            return Err(());
        }
    }
    for &b in &bytes[i..] {
        if !b.is_ascii_digit() {
            return Err(());
        }
    }
    s.parse::<i64>().map_err(|_| ())
}

fn parse_csv(input: &str) -> Result<Vec<Vec<String>>, ()> {
    let bytes = input.as_bytes();
    let mut records: Vec<Vec<String>> = Vec::new();
    let mut fields: Vec<String> = Vec::new();
    let mut field = String::new();
    let mut i = 0;
    let n = bytes.len();

    // State: at start of field, in unquoted field, in quoted field
    // We'll track position within record.
    let mut at_field_start = true;
    let mut in_quotes = false;
    let mut record_has_content = false; // whether current record has any field started

    // Special handling: a record that is a single empty field (empty line) is skipped.
    // We detect this by checking if the line was completely empty.

    while i < n {
        let b = bytes[i];
        if in_quotes {
            if b == b'"' {
                // Check if next is also quote
                if i + 1 < n && bytes[i + 1] == b'"' {
                    field.push('"');
                    i += 2;
                } else {
                    // Closing quote
                    in_quotes = false;
                    i += 1;
                    // After closing quote, must be comma, newline, or EOF
                    if i < n {
                        let next = bytes[i];
                        if next == b',' {
                            fields.push(std::mem::take(&mut field));
                            at_field_start = true;
                            record_has_content = true;
                            i += 1;
                        } else if next == b'\n' {
                            fields.push(std::mem::take(&mut field));
                            records.push(std::mem::take(&mut fields));
                            at_field_start = true;
                            record_has_content = false;
                            i += 1;
                        } else {
                            return Err(());
                        }
                    } else {
                        // EOF after closing quote
                        fields.push(std::mem::take(&mut field));
                        records.push(std::mem::take(&mut fields));
                        at_field_start = true;
                        record_has_content = false;
                    }
                }
            } else {
                // Inside quotes, any char including newline is literal
                // Need to handle UTF-8: we're iterating bytes, but field is String.
                // We must push the character, not the byte, to preserve UTF-8.
                // Let's find the char at position i.
                let ch = input[i..].chars().next().ok_or(())?;
                field.push(ch);
                i += ch.len_utf8();
            }
        } else {
            // Not in quotes
            if at_field_start {
                if b == b'"' {
                    // Start quoted field
                    in_quotes = true;
                    at_field_start = false;
                    record_has_content = true;
                    i += 1;
                } else if b == b',' {
                    // Empty unquoted field
                    fields.push(String::new());
                    at_field_start = true;
                    record_has_content = true;
                    i += 1;
                } else if b == b'\n' {
                    // End of record
                    if record_has_content || !field.is_empty() || !fields.is_empty() {
                        fields.push(std::mem::take(&mut field));
                        records.push(std::mem::take(&mut fields));
                    } else {
                        // Empty line: single empty field -> skip
                        // But we need to check: was this line truly empty?
                        // If record_has_content is false and fields empty and field empty,
                        // it's an empty line. Skip.
                    }
                    at_field_start = true;
                    record_has_content = false;
                    i += 1;
                } else if b == b'"' {
                    // Already handled above
                    unreachable!();
                } else {
                    // Start unquoted field
                    at_field_start = false;
                    record_has_content = true;
                    let ch = input[i..].chars().next().ok_or(())?;
                    field.push(ch);
                    i += ch.len_utf8();
                }
            } else {
                // In unquoted field
                if b == b',' {
                    fields.push(std::mem::take(&mut field));
                    at_field_start = true;
                    i += 1;
                } else if b == b'\n' {
                    fields.push(std::mem::take(&mut field));
                    records.push(std::mem::take(&mut fields));
                    at_field_start = true;
                    record_has_content = false;
                    i += 1;
                } else if b == b'"' {
                    // Quote inside unquoted field is invalid
                    return Err(());
                } else {
                    let ch = input[i..].chars().next().ok_or(())?;
                    field.push(ch);
                    i += ch.len_utf8();
                }
            }
        }
    }

    if in_quotes {
        return Err(());
    }

    // Handle last record if no trailing newline
    if !at_field_start || !field.is_empty() || !fields.is_empty() {
        fields.push(field);
        records.push(fields);
    }

    Ok(records)
}
