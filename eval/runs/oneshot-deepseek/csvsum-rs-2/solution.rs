use std::io::{self, Read, Write};
use std::collections::BTreeMap;

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }
    match run(&input) {
        Ok(out) => {
            let stdout = io::stdout();
            let mut lock = stdout.lock();
            let _ = lock.write_all(out.as_bytes());
        }
        Err(()) => {
            println!("ERR");
        }
    }
}

fn run(input: &str) -> Result<String, ()> {
    // Parse first line: "G V"
    let first_line_end = input.find('\n').unwrap_or(input.len());
    let first_line = &input[..first_line_end];
    let rest = if first_line_end < input.len() { &input[first_line_end + 1..] } else { "" };

    let mut parts = first_line.splitn(2, ' ');
    let g_name = parts.next().ok_or(())?;
    let v_name = parts.next().ok_or(())?;
    if g_name.is_empty() || v_name.is_empty() {
        return Err(());
    }
    // No extra spaces allowed? The spec says separated by one space.
    // If there were more spaces, v_name would contain them. That's likely invalid.
    // We'll treat v_name containing space as invalid since header names... hmm.
    // Let's just require exactly one space: no space in v_name.
    if v_name.contains(' ') {
        return Err(());
    }

    // Parse CSV records from rest.
    let records = parse_csv(rest)?;

    if records.is_empty() {
        return Err(());
    }

    let header = &records[0];
    // Header names distinct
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

    let mut sums: BTreeMap<Vec<u8>, i128> = BTreeMap::new();

    for rec in &records[1..] {
        if rec.len() != header.len() {
            return Err(());
        }
        let v_str = &rec[v_idx];
        let val = parse_int(v_str).ok_or(())?;
        let g = rec[g_idx].clone().into_bytes();
        *sums.entry(g).or_insert(0) += val;
    }

    let mut out = String::new();
    for (g, s) in &sums {
        // Group value bytes may not be valid UTF-8? They came from valid UTF-8 input string,
        // but the field content is still valid UTF-8 bytes.
        out.push_str(std::str::from_utf8(g).map_err(|_| ())?);
        out.push('\t');
        out.push_str(&s.to_string());
        out.push('\n');
    }
    Ok(out)
}

fn parse_int(s: &str) -> Option<i128> {
    let b = s.as_bytes();
    if b.is_empty() {
        return None;
    }
    let (neg, digits) = if b[0] == b'-' { (true, &b[1..]) } else { (false, b) };
    if digits.is_empty() {
        return None;
    }
    let mut val: i128 = 0;
    for &c in digits {
        if !c.is_ascii_digit() {
            return None;
        }
        val = val.checked_mul(10)?.checked_add((c - b'0') as i128)?;
    }
    Some(if neg { -val } else { val })
}

// Parse CSV text into records of fields (each field is a String).
// Records end with '\n'; last may lack it. A record that is a single empty field
// (i.e., an empty line) is skipped.
fn parse_csv(s: &str) -> Result<Vec<Vec<String>>, ()> {
    let bytes = s.as_bytes();
    let mut records: Vec<Vec<String>> = Vec::new();
    let mut i = 0;
    let n = bytes.len();

    while i < n {
        // Parse one record starting at i.
        let mut fields: Vec<String> = Vec::new();
        let mut field = String::new();
        let mut field_started_quoted = false;

        loop {
            // At start of a field.
            if i < n && bytes[i] == b'"' {
                // Quoted field.
                field_started_quoted = true;
                i += 1;
                loop {
                    if i >= n {
                        return Err(()); // unclosed quote
                    }
                    let c = bytes[i];
                    if c == b'"' {
                        if i + 1 < n && bytes[i + 1] == b'"' {
                            field.push('"');
                            i += 2;
                        } else {
                            i += 1;
                            break;
                        }
                    } else {
                        // Inside quotes, newlines are literal. But we need to handle UTF-8.
                        // We'll read char by char using str slicing.
                        // Since bytes may be multi-byte UTF-8, we need to find next char.
                        // Simpler: use the string slice from i.
                        let ch = s[i..].chars().next().ok_or(())?;
                        field.push(ch);
                        i += ch.len_utf8();
                    }
                }
                // After closing quote, next must be comma, newline, or EOF.
                if i < n {
                    let c = bytes[i];
                    if c == b',' {
                        fields.push(std::mem::take(&mut field));
                        i += 1;
                        continue;
                    } else if c == b'\n' {
                        fields.push(std::mem::take(&mut field));
                        i += 1;
                        break;
                    } else {
                        return Err(());
                    }
                } else {
                    fields.push(std::mem::take(&mut field));
                    break;
                }
            } else {
                // Unquoted field.
                let start = i;
                while i < n && bytes[i] != b',' && bytes[i] != b'\n' {
                    if bytes[i] == b'"' {
                        return Err(()); // quote in unquoted field
                    }
                    i += 1;
                }
                // The field content is s[start..i]. Must be valid UTF-8 (it is, since s is &str).
                field.push_str(&s[start..i]);
                if i < n && bytes[i] == b',' {
                    fields.push(std::mem::take(&mut field));
                    i += 1;
                    continue;
                } else {
                    // newline or EOF
                    fields.push(std::mem::take(&mut field));
                    if i < n {
                        i += 1; // skip newline
                    }
                    break;
                }
            }
        }

        // Skip empty record: single empty field (unquoted empty line).
        // Note: a record with a single quoted empty field `""` is NOT skipped.
        if fields.len() == 1 && fields[0].is_empty() && !field_started_quoted {
            continue;
        }

        records.push(fields);
    }

    Ok(records)
}
