use std::collections::BTreeMap;
use std::io::{self, BufRead};

fn is_valid_name(name: &str) -> bool {
    if name.is_empty() {
        return false;
    }
    name.chars().all(|c| {
        c.is_ascii_alphanumeric() || c == '_' || c == '.' || c == '-'
    })
}

fn main() {
    let stdin = io::stdin();
    let lines: Vec<String> = stdin.lock().lines().filter_map(|l| l.ok()).collect();

    let mut sections: BTreeMap<String, BTreeMap<String, String>> = BTreeMap::new();
    let mut current_section: Option<String> = None;
    let mut query_start_idx = None;

    for (idx, line) in lines.iter().enumerate() {
        let line_num = idx + 1;
        let trimmed = line.trim();

        // Check for query separator
        if trimmed == "---" {
            query_start_idx = Some(idx + 1);
            break;
        }

        if trimmed.is_empty() || trimmed.starts_with(';') || trimmed.starts_with('#') {
            continue;
        }

        if trimmed.starts_with('[') && trimmed.ends_with(']') {
            let name = trimmed[1..trimmed.len() - 1].trim();
            if is_valid_name(name) {
                let section_name = name.to_string();
                sections.entry(section_name.clone()).or_insert_with(BTreeMap::new);
                current_section = Some(section_name);
            } else {
                println!("ERR {}", line_num);
                return;
            }
        } else if let Some(pos) = trimmed.find('=') {
            let key = trimmed[..pos].trim();
            let value = trimmed[pos + 1..].trim();

            if is_valid_name(key) {
                if let Some(ref section_name) = current_section {
                    sections.get_mut(section_name).unwrap().insert(key.to_string(), value.to_string());
                } else {
                    // Entry before any section header
                    println!("ERR {}", line_num);
                    return;
                }
            } else {
                println!("ERR {}", line_num);
                return;
            }
        } else {
            // Invalid line format
            println!("ERR {}", line_num);
            return;
        }
    }

    // If no "---" was found, we process nothing as queries
    let start = query_start_idx.unwrap_or(lines.len());

    for i in start..lines.len() {
        let line = &lines[i];
        let parts: Vec<&str> = line.split(' ').collect();
        if parts.is_empty() {
            continue;
        }

        match parts[0] {
            "GET" => {
                if parts.len() >= 3 {
                    let section = parts[1];
                    let key = parts[2];
                    if let Some(sec_map) = sections.get(section) {
                        if let Some(val) = sec_map.get(key) {
                            println!("{}", val);
                        } else {
                            println!("MISSING");
                        }
                    } else {
                        println!("MISSING");
                    }
                }
            }
            "KEYS" => {
                if parts.len() >= 2 {
                    let section = parts[1];
                    if let Some(sec_map) = sections.get(section) {
                        if sec_map.is_empty() {
                            println!("(none)");
                        } else {
                            let keys: Vec<_> = sec_map.keys().collect();
                            // BTreeMap keys are already sorted by byte value (lexicographically)
                            let result = keys.into_iter().map(|k| k.as_str()).collect::<Vec<_>>().join(" ");
                            println!("{}", result);
                        }
                    } else {
                        println!("MISSING");
                    }
                }
            }
            _ => {}
        }
    }
}

