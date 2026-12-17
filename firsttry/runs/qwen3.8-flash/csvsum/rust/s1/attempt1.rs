use std::io::{self, Read, Write};
use std::collections::BTreeMap;

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        print!("ERR");
        return;
    }

    // Split into lines by \n. The last record may lack a trailing newline.
    // We need to parse CSV properly with quoted fields that can contain newlines.
    // So we cannot simply split by \n first. We need a proper CSV parser.
    
    // First, read the first line to get G and V names.
    // But wait: the header is also a CSV record. And the first line "G V" is NOT part of the CSV data.
    // Let me re-read the problem statement.
    
    // "Input: the first line is `G V`: the names of the group column and the value column, separated by one space."
    // "The rest of stdin is CSV text:"
    // "The first record is the header."
    
    // So the structure is:
    // Line 1: G_name V_name (space-separated)
    // Then CSV records follow. The first CSV record is the header row.
    
    // Let's find the end of the first line.
    let first_newline = match input.find('\n') {
        Some(pos) => pos,
        None => {
            // No newline means only one line? But we need at least the header record after the spec line.
            // If there's no second line, it's invalid because we need a header record.
            print!("ERR");
            return;
        }
    };
    
    let spec_line = &input[..first_newline];
    let rest_of_input = &input[first_newline + 1..];
    
    // Parse spec_line: should be exactly two parts separated by one space.
    let spec_parts: Vec<&str> = spec_line.split(' ').collect();
    if spec_parts.len() != 2 || spec_parts[0].is_empty() || spec_parts[1].is_empty() {
        print!("ERR");
        return;
    }
    let g_name = spec_parts[0];
    let v_name = spec_parts[1];
    
    // Now parse the CSV from rest_of_input.
    // We need to handle quoted fields with embedded commas and newlines.
    // A record ends with a newline (\n), but the last record may lack it.
    // An empty line (single empty field) is skipped.
    
    // Let's write a CSV parser that yields records (each record is a Vec<String>).
    let records = match parse_csv(rest_of_input) {
        Ok(r) => r,
        Err(_) => {
            print!("ERR");
            return;
        }
    };
    
    if records.is_empty() {
        // No records at all - but we need at least a header. Invalid.
        print!("ERR");
        return;
    }
    
    let header = &records[0];
    
    // Check header names are distinct and include g_name and v_name.
    let mut seen_names = std::collections::HashSet::new();
    for name in header.iter() {
        if !seen_names.insert(name.as_str()) {
            print!("ERR");
            return;
        }
    }
    
    let g_idx = match header.iter().position(|x| x == g_name) {
        Some(i) => i,
        None => {
            print!("ERR");
            return;
        }
    };
    let v_idx = match header.iter().position(|x| x == v_name) {
        Some(i) => i,
        None => {
            print!("ERR");
            return;
        }
    };
    
    let num_fields = header.len();
    
    // Process data records
    let mut sums: BTreeMap<String, i64> = BTreeMap::new();
    let mut has_data = false;
    
    for record in &records[1..] {
        // Skip empty records (single empty field)
        if record.len() == 1 && record[0].is_empty() {
            continue;
        }
        
        // Every other record must have as many fields as the header
        if record.len() != num_fields {
            print!("ERR");
            return;
        }
        
        let group_val = &record[g_idx];
        let val_str = &record[v_idx];
        
        // Parse integer
        let val = match parse_integer(val_str) {
            Some(v) => v,
            None => {
                print!("ERR");
                return;
            }
        };
        
        *sums.entry(group_val.clone()).or_insert(0) += val;
        has_data = true;
    }
    
    if !has_data {
        // Print nothing if there are no data records
        return;
    }
    
    // Output sorted by group value in ascending byte order
    let mut output = String::new();
    for (key, sum) in &sums {
        output.push_str(key);
        output.push('\t');
        output.push_str(&sum.to_string());
        output.push('\n');
    }
    
    // Remove trailing newline? The problem says "Print one line per distinct group value". 
    // Each line ends with \n typically. Let's just print as-is.
    io::stdout().write_all(output.as_bytes()).unwrap();
}

fn parse_integer(s: &str) -> Option<i64> {
    if s.is_empty() {
        return None;
    }
    let bytes = s.as_bytes();
    let start = if bytes[0] == b'-' { 1 } else { 0 };
    if start >= bytes.len() {
        return None;
    }
    for &b in &bytes[start..] {
        if !b.is_ascii_digit() {
            return None;
        }
    }
    s.parse::<i64>().ok()
}

fn parse_csv(input: &str) -> Result<Vec<Vec<String>>, ()> {
    let mut records: Vec<Vec<String>> = Vec::new();
    let mut current_record: Vec<String> = Vec::new();
    let mut current_field = String::new();
    let mut in_quotes = false;
    let mut field_started_quoted = false;
    let mut chars = input.chars().peekable();
    
    while let Some(c) = chars.next() {
        if in_quotes {
            if c == '"' {
                // Check if next char is also a quote (escaped quote)
                if chars.peek() == Some(&'"') {
                    current_field.push('"');
                    chars.next(); // consume the second quote
                } else {
                    // Closing quote
                    in_quotes = false;
                    // After closing quote, next char must be comma, newline, or EOF
                    // We'll check this when we encounter the next delimiter or EOF
                }
            } else {
                current_field.push(c);
            }
        } else {
            if c == '"' {
                if current_field.is_empty() && !field_started_quoted {
                    // Start of a quoted field
                    in_quotes = true;
                    field_started_quoted = true;
                } else {
                    // Quote inside unquoted field or after content - invalid
                    return Err(());
                }
            } else if c == ',' {
                // End of field
                current_record.push(current_field.clone());
                current_field.clear();
                field_started_quoted = false;
            } else if c == '\n' {
                // End of record
                current_record.push(current_field.clone());
                current_field.clear();
                field_started_quoted = false;
                records.push(current_record.clone());
                current_record.clear();
            } else {
                if field_started_quoted {
                    // Content after closing quote before delimiter - invalid
                    // Wait, if field_started_quoted was set, in_quotes would be true until closing.
                    // Once closed, field_started_quoted remains true until next field starts.
                    // Actually, once the quoted field is closed, any non-delimiter char is invalid.
                    return Err(());
                }
                current_field.push(c);
            }
        }
    }
    
    // Handle end of input
    if in_quotes {
        // Unclosed quote
        return Err(());
    }
    
    // Don't forget the last field/record if input didn't end with newline
    if !current_field.is_empty() || !current_record.is_empty() || field_started_quoted {
        current_record.push(current_field.clone());
        records.push(current_record.clone());
    }
    
    Ok(records)
}
