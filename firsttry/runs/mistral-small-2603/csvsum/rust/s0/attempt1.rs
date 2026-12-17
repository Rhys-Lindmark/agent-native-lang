use std::collections::HashMap;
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
    let (group_col, value_col) = (header_parts[0], header_parts[1]);

    let mut groups = HashMap::new();
    let mut col_indices = None;
    let mut has_data = false;

    for line in lines {
        if line.is_empty() {
            continue;
        }

        let mut fields = Vec::new();
        let mut current = String::new();
        let mut in_quotes = false;
        let mut chars = line.chars().peekable();

        while let Some(ch) = chars.next() {
            match ch {
                '"' => {
                    if in_quotes {
                        match chars.peek() {
                            Some(&'"') => {
                                current.push('"');
                                chars.next();
                            }
                            _ => {
                                in_quotes = false;
                            }
                        }
                    } else {
                        if !current.is_empty() {
                            println!("ERR");
                            return;
                        }
                        in_quotes = true;
                    }
                }
                ',' if !in_quotes => {
                    fields.push(current);
                    current = String::new();
                }
                _ => {
                    current.push(ch);
                }
            }
        }
        fields.push(current);

        if fields.is_empty() {
            continue;
        }

        if col_indices.is_none() {
            // Process header
            col_indices = Some(
                fields
                    .iter()
                    .enumerate()
                    .filter_map(|(i, name)| {
                        if name == group_col {
                            Some((i, true))
                        } else if name == value_col {
                            Some((i, false))
                        } else {
                            None
                        }
                    })
                    .collect::<Vec<_>>(),
            );

            if col_indices.as_ref().map_or(0, |v| v.len()) != 2 {
                println!("ERR");
                return;
            }
        } else {
            // Process data row
            has_data = true;
            for (i, is_group) in col_indices.as_ref().unwrap() {
                if *i >= fields.len() {
                    println!("ERR");
                    return;
                }
                if *is_group {
                    groups
                        .entry(fields[*i].clone())
                        .or_insert(0i64);
                } else {
                    match fields[*i].parse::<i64>() {
                        Ok(val) => {
                            *groups.entry(fields[col_indices.as_ref().unwrap()[0].0].clone()).or_insert(0) += val;
                        }
                        Err(_) => {
                            println!("ERR");
                            return;
                        }
                    }
                }
            }
        }
    }

    if !has_data {
        return;
    }

    let mut groups_vec: Vec<_> = groups.into_iter().collect();
    groups_vec.sort_by(|a, b| a.0.cmp(&b.0));

    let stdout = io::stdout();
    let mut handle = stdout.lock();
    for (group, sum) in groups_vec {
        writeln!(handle, "{}\t{}", group, sum).unwrap();
    }
}
