use std::collections::BTreeMap;
use std::io::{Read, Write};

fn main() {
    let mut input = Vec::new();
    if let Err(_) = std::io::stdin().read_to_end(&mut input) {
        return;
    }

    let mut cursor = 0;
    let bytes = &input;

    // Read G and V from first line
    let mut first_line = Vec::new();
    while cursor < bytes.len() {
        if bytes[cursor] == b'\n' {
            break;
        }
        first_line.push(bytes[cursor]);
        cursor += 1;
    }
    if cursor < bytes.len() && bytes[cursor] == b'\n' {
        cursor += 1;
    }

    let first_line_str = String::from_utf8_lossy(&first_line);
    let parts: Vec<&str> = first_line_str.split_whitespace().collect();
    if parts.len() != 2 {
        println!("ERR");
        return;
    }
    let g_name = parts[0];
    let v_name = parts[1];

    // CSV Parser state
    let mut records = Vec::new();
    let mut current_record = Vec::new();
    let mut current_field = Vec::new();
    let mut in_quotes = false;

    while cursor < bytes.len() {
        let b = bytes[cursor];
        if in_quotes {
            if b == b'"' {
                if cursor + 1 < bytes.len() && bytes[cursor + 1] == b'"' {
                    current_field.push(b'"');
                    cursor += 1;
                } else {
                    in_quotes = false;
                }
            } else {
                current_field.push(b);
            }
        } else {
            if b == b'"' {
                if !current_field.is_empty() {
                    println!("ERR");
                    return;
                }
                in_quotes = true;
            } else if b == b',' {
                current_record.push(String::from_utf8_lossy(&current_field).into_owned());
                current_field.clear();
            } else if b == b'\n' {
                current_record.push(String::from_utf8_lossy(&current_field).into_owned());
                current_field.clear();
                if !current_record.is_empty() || !current_field.is_empty() {
                    records.push(current_record);
                }
                current_record = Vec::new();
            } else {
                current_field.push(b);
            }
        }
        cursor += 1;
    }

    if in_quotes {
        println!("ERR");
        return;
    }

    // Handle last record if not terminated by newline
    if !current_field.is_empty() || !current_record.is_empty() {
        current_record.push(String::from_utf8_lossy(&current_field).into_owned());
        records.push(current_record);
    }

    if records.is_empty() {
        return;
    }

    // Header validation
    let header = &records[0];
    let mut g_idx = None;
    let mut v_idx = None;
    let mut seen_headers = std::collections::HashSet::new();

    for (i, name) in header.iter().enumerate() {
        if !seen_headers.insert(name) {
            println!("ERR");
            return;
        }
        if *name == g_name { g_idx = Some(i); }
        if *name == v_name { v_idx = Some(i); }
    }

    let (g_idx, v_idx) = match (g_idx, v_idx) {
        (Some(g), Some(v)) if g != v => (g, v),
        _ => { println!("ERR"); return; }
    };

    let num_cols = header.len();
    let mut sums: BTreeMap<String, i64> = BTreeMap::new();
    let mut has_data = false;

    for record in records.iter().skip(1) {
        if record.len() == 1 && record[0].is_empty() {
            continue;
        }
        if record.len() != num_cols {
            println!("ERR");
            return;
        }
        
        let g_val = &record[g_idx];
        let v_str = &record[v_idx];
        
        let v_val = match v_str.parse::<i64>() {
            Ok(n) => n,
            Err(_) => { println!("ERR"); return; }
        };

        *sums.entry(g_val.clone()).or_insert(0) += v_val;
        has_data = true;
    }

    if !has_data {
        return;
    }

    let stdout = std::io::stdout();
    let mut handle = std::io::BufWriter::new(stdout.lock());
    for (g, sum) in sums {
        if let Err(_) = writeln!(handle, "{}\t{}", g, sum) {
            return;
        }
    }
}
