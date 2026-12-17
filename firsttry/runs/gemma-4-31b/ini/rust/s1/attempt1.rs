use std::collections::BTreeMap;
use std::io::{self, BufRead};

fn is_valid_name(s: &str) -> bool {
    !s.is_empty() && s.chars().all(|c| {
        c.is_ascii_alphanumeric() || c == '_' || c == '.' || c == '-'
    })
}

fn main() {
    let stdin = io::stdin();
    let lines: Vec<String> = stdin.lock().lines().map(|l| l.unwrap_or_default()).collect();

    // Map: Section Name -> (Map: Key -> Value)
    let mut config: BTreeMap<String, BTreeMap<String, String>> = BTreeMap::new();
    let mut current_section: Option<String> = None;
    let mut query_start_idx = lines.len();

    for (i, line) in lines.iter().enumerate() {
        let line_num = i + 1;
        let trimmed = line.trim_start();
        
        if trimmed.is_empty() {
            continue;
        }

        if trimmed.starts_with(';') || trimmed.starts_with('#') {
            continue;
        }

        if trimmed == "---" && line.trim() == "---" {
            query_start_idx = i + 1;
            break;
        }

        let full_trimmed = line.trim();
        if full_trimmed.starts_with('[') && full_trimmed.ends_with(']') {
            let name = full_trimmed[1..full_trimmed.len() - 1].trim();
            if is_valid_name(name) {
                let section_name = name.to_string();
                config.entry(section_name.clone()).or_insert_with(BTreeMap::new);
                current_section = Some(section_name);
            } else {
                println!("ERR {}", line_num);
                return;
            }
        } else if let Some(pos) = full_trimmed.find('=') {
            let key = full_trimmed[..pos].trim();
            let value = full_trimmed[pos + 1..].trim();
            
            if let Some(ref section) = current_section {
                if is_valid_name(key) {
                    config.get_mut(section).unwrap().insert(key.to_string(), value.to_string());
                } else {
                    println!("ERR {}", line_num);
                    return;
                }
            } else {
                // Entry before any section header
                println!("ERR {}", line_num);
                return;
            }
        } else {
            // Not a comment, not empty, not a section, not an entry
            println!("ERR {}", line_num);
            return;
        }
    }

    // Process queries
    for i in query_start_idx..lines.len() {
        let line = &lines[i];
        if line.trim().is_empty() { continue; }
        
        let parts: Vec<&str> = line.split(' ').collect();
        if parts.is_empty() { continue; }

        match parts[0] {
            "GET" => {
                if parts.len() >= 3 {
                    let section = parts[1];
                    let key = parts[2];
                    match config.get(section).and_then(|s| s.get(key)) {
                        Some(val) => println!("{}", val),
                        None => println!("MISSING"),
                    }
                }
            }
            "KEYS" => {
                if parts.len() >= 2 {
                    let section = parts[1];
                    match config.get(section) {
                        Some(keys_map) => {
                            if keys_map.is_empty() {
                                println!("(none)");
                            } else {
                                let mut sorted_keys: Vec<_> = keys_map.keys().collect();
                                sorted_keys.sort();
                                let result = sorted_keys
                                    .into_iter()
                                    .map(|k| k.as_str())
                                    .collect::<Vec<_>>()
                                    .join(" ");
                                println!("{}", result);
                            }
                        }
                        None => println!("MISSING"),
                    }
                }
            }
            _ => {}
        }
    }
}
