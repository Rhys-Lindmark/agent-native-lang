use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        println!("ERR");
        return;
    }

    // Split into lines for the first line (G V) and the rest (CSV data)
    let mut lines_iter = input.lines();
    
    // Get the first non-empty line? No, the spec says "the first line is G V".
    // We need to handle potential empty lines before? The spec doesn't mention them.
    // Let's assume the very first line of stdin is the G V line.
    let first_line = match lines_iter.next() {
        Some(l) => l,
        None => {
            println!("ERR");
            return;
        }
    };

    // Parse G and V from first line
    let parts: Vec<&str> = first_line.split(' ').collect();
    if parts.len() != 2 || parts[0].is_empty() || parts[1].is_empty() {
        println!("ERR");
        return;
    }
    let group_name = parts[0];
    let value_name = parts[1];

    // The rest of the input is CSV text. We need to parse it as a single string
    // because quoted fields can contain newlines.
    let csv_data: String = lines_iter.collect::<Vec<_>>().join("\n");
    // But wait, if we join with \n, we might lose trailing newline info or add extra ones.
    // Better approach: take the original input after the first line.
    // Let's find where the first line ends in the original input.
    
    // Actually, let's re-read more carefully.
    // "Input: the first line is `G V`... The rest of stdin is CSV text"
    // So we need to separate the first line from the rest.
    
    let bytes = input.as_bytes();
    let mut pos = 0;
    while pos < bytes.len() && bytes[pos] != b'\n' {
        pos += 1;
    }
    if pos >= bytes.len() {
        // Only one line, no CSV data
        // Check if header has at least one record? 
        // "The first record is the header." If there's no second line, there's no header record.
        // Then "Print nothing if there are no data records." But also need to validate structure.
        // If only G V line exists, there is no CSV at all. Is that an error?
        // The task says "The rest of stdin is CSV text". If empty, then no records including header.
        // "Header names must be distinct and must include G and V." - this implies a header exists.
        // If no CSV text, no header, so ERR? Or just print nothing since no data records?
        // Let's look at example. It has header + data.
        // If input is just "city amount\n", then no CSV records. No header. Should be ERR?
        // Let's assume if there's no valid CSV with header, it's ERR.
        println!("ERR");
        return;
    }
    pos += 1; // skip the newline
    
    let csv_str = &input[pos..];
    
    // Now parse CSV
    let records = parse_csv(csv_str);
    
    if records.is_none() {
        println!("ERR");
        return;
    }
    let records = records.unwrap();
    
    if records.is_empty() {
        // No records at all, not even header
        println!("ERR");
        return;
    }
    
    let header = &records[0];
    
    // Validate header
    if header.is_empty() {
        println!("ERR");
        return;
    }
    
    // Check distinctness
    let mut seen = std::collections::HashSet::new();
    for field in header {
        if !seen.insert(field.clone()) {
            println!("ERR");
            return;
        }
    }
    
    // Find indices of group and value columns
    let g_idx = header.iter().position(|f| f == group_name);
    let v_idx = header.iter().position(|f| f == value_name);
    
    if g_idx.is_none() || v_idx.is_none() {
        println!("ERR");
        return;
    }
    let g_idx = g_idx.unwrap();
    let v_idx = v_idx.unwrap();
    
    let num_fields = header.len();
    
    // Process data records
    let mut sums: std::collections::HashMap<String, i64> = std::collections::HashMap::new();
    
    for (i, record) in records.iter().enumerate().skip(1) {
        // Skip empty lines: "A record that is a single empty field (an empty line) is skipped."
        if record.len() == 1 && record[0].is_empty() {
            continue;
        }
        
        if record.len() != num_fields {
            println!("ERR");
            return;
        }
        
        let group_val = &record[g_idx];
        let val_str = &record[v_idx];
        
        // Parse integer
        match parse_int(val_str) {
            Some(v) => {
                *sums.entry(group_val.clone()).or_insert(0) += v;
            }
            None => {
                println!("ERR");
                return;
            }
        }
    }
    
    if sums.is_empty() {
        // No data records (after skipping empties), but header was valid
        // "Print nothing if there are no data records."
        return;
    }
    
    // Sort by group value in ascending byte order
    let mut entries: Vec<(String, i64)> = sums.into_iter().collect();
    entries.sort_by(|a, b| a.0.cmp(&b.0));
    
    for (group, sum) in entries {
        println!("{}\t{}", group, sum);
    }
}

fn parse_int(s: &str) -> Option<i64> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    let mut idx = 0;
    let negative = if bytes[idx] == b'-' {
        idx += 1;
        true
    } else {
        false
    };
    
    if idx >= bytes.len() {
        return None; // Just "-"
    }
    
    let mut val: i64 = 0;
    for &b in &bytes[idx..] {
        if b < b'0' || b > b'9' {
            return None;
        }
        val = val.checked_mul(10)?.checked_add((b - b'0') as i64)?;
    }
    
    if negative {
        Some(-val)
    } else {
        Some(val)
    }
}

fn parse_csv(input: &str) -> Option<Vec<Vec<String>>> {
    let mut records: Vec<Vec<String>> = Vec::new();
    let bytes = input.as_bytes();
    let len = bytes.len();
    let mut pos = 0;
    
    while pos <= len {
        let mut fields: Vec<String> = Vec::new();
        let mut current_field = String::new();
        let mut in_quotes = false;
        let mut record_complete = false;
        let mut start_of_record = pos;
        
        while pos < len {
            let c = bytes[pos];
            
            if in_quotes {
                if c == b'"' {
                    if pos + 1 < len && bytes[pos + 1] == b'"' {
                        current_field.push('"');
                        pos += 2;
                    } else {
                        // Closing quote
                        in_quotes = false;
                        pos += 1;
                        // After closing quote, must be comma, newline, or end of input
                        if pos < len {
                            let next_c = bytes[pos];
                            if next_c != b',' && next_c != b'\n' {
                                return None; // Invalid: quote followed by something else
                            }
                        }
                    }
                } else {
                    current_field.push(c as char);
                    pos += 1;
                }
            } else {
                if c == b'"' {
                    // Quote must start at beginning of field
                    if !current_field.is_empty() {
                        return None; // Quote inside unquoted field
                    }
                    in_quotes = true;
                    pos += 1;
                } else if c == b',' {
                    fields.push(current_field.clone());
                    current_field.clear();
                    pos += 1;
                } else if c == b'\n' {
                    fields.push(current_field.clone());
                    current_field.clear();
                    pos += 1;
                    record_complete = true;
                    break;
                } else {
                    current_field.push(c as char);
                    pos += 1;
                }
            }
        }
        
        // End of input reached
        if !record_complete {
            if in_quotes {
                return None; // Unclosed quote
            }
            fields.push(current_field.clone());
            record_complete = true;
        }
        
        // If we have a record, check if it's an empty line
        // "A record that is a single empty field (an empty line) is skipped."
        if fields.len() == 1 && fields[0].is_empty() {
            // Skip this record
            continue;
        }
        
        records.push(fields);
        
        // If pos == len and we just finished, we're done
        if pos >= len {
            break;
        }
    }
    
    Some(records)
}
