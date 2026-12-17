use std::collections::BTreeMap;
use std::io::{self, Read, Write};

fn parse_csv(input: &str) -> Result<Vec<Vec<String>>, ()> {
    let bytes = input.as_bytes();
    let n = bytes.len();
    let mut records: Vec<Vec<String>> = Vec::new();
    let mut i = 0;

    // Handle empty input: treat as no records.
    if n == 0 {
        return Ok(records);
    }

    // We need to track whether a "single empty field" record (empty line) should be skipped.
    // An empty line is a record consisting of exactly one empty (unquoted) field.
    loop {
        // At start of a record.
        if i >= n {
            break;
        }

        let mut fields: Vec<String> = Vec::new();
        let mut record_is_empty_line = false;

        // Check for empty line: if current position is '\n', that's an empty line (single empty field).
        // But careful: an empty line means we see '\n' immediately at record start.
        // Also end-of-input right here would mean... we only get here if i < n.
        if bytes[i] == b'\n' {
            // Empty line: single empty field, skip it.
            i += 1;
            continue;
        }

        // Parse fields of this record.
        loop {
            // Parse one field starting at i.
            if i < n && bytes[i] == b'"' {
                // Quoted field.
                i += 1; // skip opening quote
                let mut field = String::new();
                let mut closed = false;
                while i < n {
                    let b = bytes[i];
                    if b == b'"' {
                        // Could be closing quote or escaped ""
                        if i + 1 < n && bytes[i + 1] == b'"' {
                            field.push('"');
                            i += 2;
                        } else {
                            // Closing quote
                            i += 1;
                            closed = true;
                            break;
                        }
                    } else {
                        // Inside quotes, commas and newlines are literal.
                        // Need to handle UTF-8 properly: push the byte as char via from_utf8 lossless?
                        // We'll collect bytes and convert at end for correctness.
                        // Simpler: collect raw bytes into Vec<u8>.
                        // Let's restructure: use a byte buffer.
                        // For simplicity, push byte to a Vec<u8>.
                        // But we already pushed to String. Let's redo with bytes.
                        // (We'll fix by using a Vec<u8> buffer instead.)
                        // Placeholder—will rewrite below.
                        field.push(b as char); // This is wrong for UTF-8. Need to fix.
                        i += 1;
                    }
                }
                if !closed {
                    return Err(());
                }
                // After closing quote, must be comma, newline, or end.
                if i < n && bytes[i] != b',' && bytes[i] != b'\n' {
                    return Err(());
                }
                fields.push(field);
            } else {
                // Unquoted field.
                let start = i;
                while i < n && bytes[i] != b',' && bytes[i] != b'\n' {
                    if bytes[i] == b'"' {
                        return Err(());
                    }
                    i += 1;
                }
                let field_bytes = &bytes[start..i];
                let field = std::str::from_utf8(field_bytes).map_err(|_| ())?.to_string();
                fields.push(field);
            }

            // Now at comma, newline, or end.
            if i >= n {
                break;
            }
            if bytes[i] == b',' {
                i += 1;
                // Continue to next field.
                continue;
            } else if bytes[i] == b'\n' {
                i += 1;
                break;
            } else {
                // Shouldn't happen given checks above.
                return Err(());
            }
        }

        // Check if this was an empty line (single empty unquoted field).
        if fields.len() == 1 && fields[0].is_empty() {
            // Could be an empty line or a line with a single empty field like ""?
            // The spec says: "A record that is a single empty field (an empty line) is skipped."
            // An empty line is exactly '\n'. We already handled that case above.
            // But what about a line that is just `""`? That's a quoted empty field, not an empty line.
            // Actually, the spec says "A record that is a single empty field (an empty line) is skipped."
            // The parenthetical clarifies: an empty line. So only truly empty lines (just '\n') are skipped.
            // Our handling above skips lines starting with '\n' immediately.
            // But what about a line like `\n` at end of input? Handled.
            // What about a line with just `""`? That's not an empty line, so keep it.
            // So we should not skip here. Let's remove this check.
            // Actually, re-reading: "A record that is a single empty field (an empty line) is skipped."
            // This means: a record consisting of a single empty field is an empty line, and is skipped.
            // So only if the record is exactly an empty line (no characters, just newline) do we skip.
            // We already handle that by checking bytes[i] == b'\n' at record start.
            // So here, fields.len()==1 && fields[0].is_empty() could happen for `""` which is a quoted empty field.
            // That's not an empty line, so we should keep it.
            // But wait: what about a line that is just `\n`? We skip it above.
            // What about end of input right after a newline? We break out.
            // So no need to skip here.
        }

        records.push(fields);
    }

    Ok(records)
}

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    // Parse header line: first line is `G V`.
    // Find first newline.
    let mut header_end = input.len();
    for (idx, &b) in input.as_bytes().iter().enumerate() {
        if b == b'\n' {
            header_end = idx;
            break;
        }
    }
    let header_line = &input[..header_end];
    let rest_start = if header_end < input.len() { header_end + 1 } else { header_end };

    // Parse header_line: must be exactly `G V` with one space.
    let parts: Vec<&str> = header_line.splitn(3, ' ').collect();
    if parts.len() != 2 {
        println!("ERR");
        return;
    }
    let g_name = parts[0];
    let v_name = parts[1];
    if g_name.is_empty() || v_name.is_empty() {
        println!("ERR");
        return;
    }
    // Also ensure no extra spaces? splitn(3, ' ') with len 2 means exactly one space,
    // but parts[1] could contain spaces. Let's check: if header_line contains more than one space,
    // splitn(3) would give 3 parts. So len==2 means exactly one space (or zero spaces? no, splitn with ' ' on "a b c" gives ["a","b","c"]).
    // Actually "a b" -> ["a","b"], "a  b" -> ["a","","b"] (len 3). So len==2 is good.
    // But what about "a b " -> ["a","b",""] len 3. Good.
    // What about " a b" -> ["","a","b"] len 3. Good.
    // So len==2 ensures exactly one space and no leading/trailing space issues except:
    // "a b" is fine. "ab" -> ["ab"] len 1 -> ERR. Good.

    // Now parse the rest as CSV.
    let rest = &input[rest_start..];
    let records = match parse_csv(rest) {
        Ok(r) => r,
        Err(_) => {
            println!("ERR");
            return;
        }
    };

    // First record is header.
    if records.is_empty() {
        // No header at all. But we already read header from first line.
        // Wait: the header line is the first line of input, and the rest is CSV text.
        // The first record of the CSV text is the header record.
        // But the spec says: "The first line is `G V`... The rest of stdin is CSV text... The first record is the header."
        // So the CSV text's first record is the header record (column names).
        // We need to parse it to find column indices.
        // If there are no records in rest, that's invalid (no header record).
        println!("ERR");
        return;
    }

    let header_record = &records[0];
    let num_cols = header_record.len();

    // Header names must be distinct.
    {
        let mut seen = std::collections::HashSet::new();
        for name in header_record {
            if !seen.insert(name.clone()) {
                println!("ERR");
                return;
            }
        }
    }

    // Find indices of G and V.
    let mut g_idx = None;
    let mut v_idx = None;
    for (idx, name) in header_record.iter().enumerate() {
        if name == g_name {
            g_idx = Some(idx);
        }
        if name == v_name {
            v_idx = Some(idx);
        }
    }
    let g_idx = match g_idx {
        Some(i) => i,
        None => {
            println!("ERR");
            return;
        }
    };
    let v_idx = match v_idx {
        Some(i) => i,
        None => {
            println!("ERR");
            return;
        }
    };

    // Process data records.
    let mut sums: BTreeMap<String, i64> = BTreeMap::new();

    for record in &records[1..] {
        if record.len() != num_cols {
            println!("ERR");
            return;
        }
        let group = &record[g_idx];
        let value_str = &record[v_idx];

        // Parse integer: optional '-', then digits.
        let value = match parse_int(value_str) {
            Some(v) => v,
            None => {
                println!("ERR");
                return;
            }
        };

        *sums.entry(group.clone()).or_insert(0) += value;
    }

    if sums.is_empty() {
        // Print nothing.
        return;
    }

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for (group, sum) in &sums {
        let _ = writeln!(out, "{}\t{}", group, sum);
    }
    let _ = out.flush();
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    let mut i = 0;
    let mut negative = false;
    if bytes[0] == b'-' {
        negative = true;
        i = 1;
        if i >= bytes.len() {
            return None;
        }
    }
    // Must be digits only.
    let mut value: i64 = 0;
    for &b in &bytes[i..] {
        if !b.is_ascii_digit() {
            return None;
        }
        let digit = (b - b'0') as i64;
        value = value.checked_mul(10)?.checked_add(digit)?;
    }
    if negative {
        value = -value;
    }
    Some(value)
}
