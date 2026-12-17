use std::collections::BTreeMap;
use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    if io::stdin().read_to_string(&mut input).is_err() {
        return;
    }

    let mut lines_iter = input.lines();
    
    // Read G and V
    let first_line = match lines_iter.next() {
        Some(l) => l,
        None => return,
    };
    let gv_parts: Vec<&str> = first_line.split_whitespace().collect();
    if gv_parts.len() != 2 {
        println!("ERR");
        return;
    }
    let g_name = gv_parts[0];
    let v_name = gv_parts[1];

    // The rest of the input is CSV. Since lines() strips \n, we need to handle
    // quoted newlines manually. Let's process the input as a byte slice.
    let csv_data = &input[first_line.len() + 1..];
    let mut cursor = 0;
    let bytes = csv_data.as_bytes();

    let mut records = Vec::new();
    let mut current_record = Vec::new();
    let mut current_field = String::new();
    let mut in_quotes = false;

    while cursor < bytes.len() {
        let b = bytes[cursor];
        if in_quotes {
            if b == b'"' {
                if cursor + 1 < bytes.len() && bytes[cursor + 1] == b'"' {
                    current_field.push('"');
                    cursor += 1;
                } else {
                    in_quotes = false;
                }
            } else {
                current_field.push(b as char);
            }
        } else {
            if b == b'"' {
                if !current_field.is_empty() {
                    println!("ERR");
                    return;
                }
                in_quotes = true;
            } else if b == b',' {
                current_record.push(current_field.clone());
                current_field.clear();
            } else if b == b'\n' {
                current_record.push(current_field.clone());
                current_field.clear();
                records.push(current_record.clone());
                current_record.clear();
            } else if b == b'\r' {
                // ignore \r
            } else {
                current_field.push(b as char);
            }
        }
        cursor += 1;
    }
    if in_quotes {
        println!("ERR");
        return;
    }
    if !current_field.is_empty() || !current_record.is_empty() {
        current_record.push(current_field);
        records.push(current_record);
    }

    // Filter out empty lines (records that are a single empty field)
    let filtered_records: Vec<Vec<String>> = records
        .into_iter()
        .filter(|r| !(r.len() == 1 && r[0].is_empty()))
        .collect();

    if filtered_records.is_empty() {
        return;
    }

    let header = &filtered_records[0];
    let mut g_idx = None;
    let mut v_idx = None;
    let mut seen_headers = std::collections::HashSet::new();

    for (i, name) in header.iter().enumerate() {
        if !seen_headers.insert(name) {
            println!("ERR");
            return;
        }
        if name == g_name { g_idx = Some(i); }
        if name == v_name { v_idx = Some(i); }
    }

    let (g_idx, v_idx) = match (g_idx, v_idx) {
        (Some(g), Some(v)) if g != v => (g, v),
        _ => { println!("ERR"); return; },
    };

    let mut sums: BTreeMap<String, i64> = BTreeMap::new();
    let mut has_data = false;

    for record in filtered_records.iter().skip(1) {
        has_data = true;
        if record.len() != header.len() {
            println!("ERR");
            return;
        }
        let g_val = &record[g_idx];
        let v_str = &record[v_idx];
        let v_val = match v_str.parse::<i64>() {
            Ok(n) => n,
            Err(_) => { println!("ERR"); return; },
        };
        *sums.entry(g_val.clone()).or_insert(0) += v_val;
    }

    if !has_data {
        return;
    }

    for (g, sum) in sums {
        println!("{}\t{}", g, sum);
    }
}
