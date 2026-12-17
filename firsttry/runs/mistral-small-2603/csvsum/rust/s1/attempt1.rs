use std::collections::BTreeMap;
use std::env;
use std::io::{self, Read, Write};

fn main() {
    let mut input = String::new();
    if let Err(_) = io::stdin().read_to_string(&mut input) {
        println!("ERR");
        return;
    }

    let mut lines = input.lines();
    let header_line = match lines.next() {
        Some(line) => line,
        None => {
            println!("ERR");
            return;
        }
    };

    let header_parts: Vec<&str> = header_line.split(' ').collect();
    if header_parts.len() != 2 {
        println!("ERR");
        return;
    }
    let group_col = header_parts[0];
    let value_col = header_parts[1];

    let mut group_idx = None;
    let mut value_idx = None;
    let mut header_fields = Vec::new();

    if let Some(header) = lines.next() {
        header_fields = parse_csv_line(header);
        if header_fields.len() != header_parts.len() {
            println!("ERR");
            return;
        }

        for (i, field) in header_fields.iter().enumerate() {
            if field == group_col {
                group_idx = Some(i);
            }
            if field == value_col {
                value_idx = Some(i);
            }
        }

        if group_idx.is_none() || value_idx.is_none() {
            println!("ERR");
            return;
        }
    } else {
        println!("ERR");
        return;
    }

    let group_idx = group_idx.unwrap();
    let value_idx = value_idx.unwrap();

    let mut sums: BTreeMap<String, i64> = BTreeMap::new();

    for line in lines {
        if line.trim().is_empty() {
            continue;
        }

        let fields = parse_csv_line(line);
        if fields.len() != header_fields.len() {
            println!("ERR");
            return;
        }

        let group = &fields[group_idx];
        let value_str = &fields[value_idx];

        let value = match value_str.parse::<i64>() {
            Ok(v) => v,
            Err(_) => {
                println!("ERR");
                return;
            }
        };

        *sums.entry(group.to_string()).or_insert(0) += value;
    }

    let stdout = io::stdout();
    let mut handle = stdout.lock();
    for (group, sum) in sums {
        writeln!(handle, "{}\t{}", group, sum).unwrap();
    }
}

fn parse_csv_line(line: &str) -> Vec<String> {
    let mut fields = Vec::new();
    let mut current = String::new();
    let mut chars = line.chars().peekable();
    let mut in_quotes = false;

    while let Some(c) = chars.next() {
        match c {
            '"' => {
                if in_quotes {
                    // Check for escaped quote
                    if let Some(&'"') = chars.peek() {
                        current.push('"');
                        chars.next();
                    } else {
                        in_quotes = false;
                    }
                } else {
                    in_quotes = true;
                }
            }
            ',' if !in_quotes => {
                fields.push(current);
                current = String::new();
            }
            _ => current.push(c),
        }
    }

    // Add the last field
    fields.push(current);

    fields
}
