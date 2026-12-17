use std::collections::BTreeMap;
use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    match run(&input) {
        Some(out) => {
            let mut stdout = io::stdout();
            let _ = stdout.write_all(out.as_bytes());
        }
        None => {
            println!("ERR");
        }
    }
}

fn run(input: &str) -> Option<String> {
    // Parse the first line: "G V"
    let bytes = input.as_bytes();
    let mut pos = 0usize;

    // Read first line (up to newline or EOF)
    let first_line_end = find_newline(bytes, pos).unwrap_or(bytes.len());
    let first_line = std::str::from_utf8(&bytes[pos..first_line_end]).ok()?;
    // First line must be exactly "G V": two names separated by one space.
    let mut parts = first_line.splitn(2, ' ');
    let g_name = parts.next()?;
    let v_name = parts.next()?;
    if g_name.is_empty() || v_name.is_empty() {
        return None;
    }
    if v_name.contains(' ') {
        return None;
    }
    // Advance past the newline if present
    pos = if first_line_end < bytes.len() { first_line_end + 1 } else { first_line_end };

    // Parse CSV records from pos
    let mut records: Vec<Vec<String>> = Vec::new();
    let mut fields: Vec<String> = Vec::new();
    let mut field = String::new();
    let mut in_quotes = false;
    let mut field_started = false; // whether current field has started (any char or opening quote)
    let mut after_quote = false; // just closed a quote, must be followed by , \n or EOF
    let mut record_had_content = false; // whether current record has any chars (to detect empty line)

    let mut i = pos;
    let n = bytes.len();

    // Helper closure to finalize a field
    macro_rules! finish_field {
        () => {{
            fields.push(std::mem::take(&mut field));
            field_started = false;
            after_quote = false;
        }};
    }

    macro_rules! finish_record {
        () => {{
            // If record is empty (single empty field and no content at all), skip
            // A record that is a single empty field (an empty line) is skipped.
            if fields.is_empty() && !field_started && !record_had_content && field.is_empty() && !after_quote {
                // empty line
            } else {
                finish_field!();
                records.push(std::mem::take(&mut fields));
            }
            record_had_content = false;
        }};
    }

    while i < n {
        let c = bytes[i];
        if in_quotes {
            if c == b'"' {
                // Could be closing quote or escaped ""
                if i + 1 < n && bytes[i + 1] == b'"' {
                    field.push('"');
                    i += 2;
                    continue;
                } else {
                    in_quotes = false;
                    after_quote = true;
                    i += 1;
                    continue;
                }
            } else {
                // Inside quotes, commas and newlines are literal
                // But we need to handle UTF-8: push char
                // Handle multi-byte UTF-8 properly
                let ch_len = utf8_len(c);
                if i + ch_len > n {
                    return None;
                }
                let s = std::str::from_utf8(&bytes[i..i + ch_len]).ok()?;
                field.push_str(s);
                i += ch_len;
                continue;
            }
        } else {
            if after_quote {
                // After closing quote, must be , \n or EOF
                if c == b',' {
                    finish_field!();
                    record_had_content = true;
                    i += 1;
                    continue;
                } else if c == b'\n' {
                    finish_record!();
                    i += 1;
                    continue;
                } else {
                    return None;
                }
            }
            if c == b'"' {
                if field_started || !field.is_empty() {
                    // Quote not at beginning of field
                    return None;
                }
                in_quotes = true;
                field_started = true;
                record_had_content = true;
                i += 1;
                continue;
            } else if c == b',' {
                finish_field!();
                record_had_content = true;
                i += 1;
                continue;
            } else if c == b'\n' {
                finish_record!();
                i += 1;
                continue;
            } else {
                // Regular char (could be multi-byte UTF-8)
                let ch_len = utf8_len(c);
                if i + ch_len > n {
                    return None;
                }
                let s = std::str::from_utf8(&bytes[i..i + ch_len]).ok()?;
                field.push_str(s);
                field_started = true;
                record_had_content = true;
                i += ch_len;
                continue;
            }
        }
    }

    // End of input
    if in_quotes {
        return None;
    }
    if after_quote {
        // Closing quote at EOF is valid
        finish_field!();
        records.push(std::mem::take(&mut fields));
    } else {
        // Finish last record if there is content or fields pending
        if field_started || !field.is_empty() || !fields.is_empty() || record_had_content {
            finish_field!();
            records.push(std::mem::take(&mut fields));
        }
    }

    // Now process records
    if records.is_empty() {
        return None; // no header
    }

    let header = &records[0];
    if header.is_empty() {
        return None;
    }

    // Check header names distinct
    {
        let mut seen = std::collections::HashSet::new();
        for h in header.iter() {
            if !seen.insert(h.clone()) {
                return None;
            }
        }
    }

    // Find indices of G and V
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

    let mut sums: BTreeMap<String, i128> = BTreeMap::new();

    for rec in records.iter().skip(1) {
        if rec.len() != ncols {
            return None;
        }
        let v_str = &rec[v_idx];
        let val = parse_int(v_str)?;
        let g_val = &rec[g_idx];
        *sums.entry(g_val.clone()).or_insert(0) += val;
    }

    if sums.is_empty() {
        return Some(String::new());
    }

    let mut out = String::new();
    for (k, v) in sums.iter() {
        out.push_str(k);
        out.push('\t');
        out.push_str(&v.to_string());
        out.push('\n');
    }
    Some(out)
}

fn find_newline(bytes: &[u8], start: usize) -> Option<usize> {
    let mut i = start;
    while i < bytes.len() {
        if bytes[i] == b'\n' {
            return Some(i);
        }
        i += 1;
    }
    None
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

fn parse_int(s: &str) -> Option<i128> {
    let bytes = s.as_bytes();
    if bytes.is_empty() {
        return None;
    }
    let mut i = 0;
    let neg = if bytes[0] == b'-' {
        i = 1;
        if bytes.len() == 1 {
            return None;
        }
        true
    } else {
        false
    };
    let mut val: i128 = 0;
    while i < bytes.len() {
        let c = bytes[i];
        if !(b'0'..=b'9').contains(&c) {
            return None;
        }
        val = val.checked_mul(10)?;
        val = val.checked_add((c - b'0') as i128)?;
        i += 1;
    }
    Some(if neg { -val } else { val })
}
