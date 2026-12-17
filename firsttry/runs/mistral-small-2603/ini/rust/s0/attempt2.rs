use std::collections::BTreeMap;
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines();
    let mut config = Config::new();
    let mut line_num = 0;
    let mut has_separator = false;
    let mut query_start = 0;

    // First pass: parse config until separator or end
    while let Some(line) = lines.next() {
        line_num += 1;
        let line = line.unwrap();
        let trimmed = line.trim();

        // Check for separator line
        if trimmed == "---" {
            query_start = line_num;
            has_separator = true;
            break;
        }

        // Skip empty lines and comments
        if trimmed.is_empty() || trimmed.starts_with(';') || trimmed.starts_with('#') {
            continue;
        }

        // Parse section header
        if trimmed.starts_with('[') && trimmed.ends_with(']') {
            let name = trimmed[1..trimmed.len() - 1].trim();
            if !is_valid_name(name) {
                println!("ERR {}", line_num);
                return;
            }
            config.current_section = Some(name.to_string());
            continue;
        }

        // Parse entry
        if let Some(eq_pos) = trimmed.find('=') {
            let key = trimmed[..eq_pos].trim();
            let value = trimmed[eq_pos + 1..].trim();

            if !is_valid_name(key) {
                println!("ERR {}", line_num);
                return;
            }

            if config.current_section.is_none() {
                println!("ERR {}", line_num);
                return;
            }

            config.sections
                .entry(config.current_section.as_ref().unwrap().clone())
                .or_default()
                .insert(key.to_string(), value.to_string());
            continue;
        }

        // Invalid line
        println!("ERR {}", line_num);
        return;
    }

    // Second pass: process queries if separator was found
    if has_separator {
        for line in lines {
            line_num += 1;
            let line = line.unwrap();
            let parts: Vec<&str> = line.split_whitespace().collect();

            match parts.as_slice() {
                ["GET", section, key] => {
                    if let Some(section_map) = config.sections.get(*section) {
                        if let Some(value) = section_map.get(*key) {
                            println!("{}", value);
                        } else {
                            println!("MISSING");
                        }
                    } else {
                        println!("MISSING");
                    }
                }
                ["KEYS", section] => {
                    if let Some(section_map) = config.sections.get(*section) {
                        if section_map.is_empty() {
                            println!("(none)");
                        } else {
                            let mut keys: Vec<_> = section_map.keys().cloned().collect();
                            keys.sort();
                            println!("{}", keys.join(" "));
                        }
                    } else {
                        println!("MISSING");
                    }
                }
                _ => {} // Ignore malformed queries (per problem statement, they're always well-formed)
            }
        }
    }
}

struct Config {
    sections: BTreeMap<String, BTreeMap<String, String>>,
    current_section: Option<String>,
}

impl Config {
    fn new() -> Self {
        Config {
            sections: BTreeMap::new(),
            current_section: None,
        }
    }
}

fn is_valid_name(name: &str) -> bool {
    if name.is_empty() {
        return false;
    }
    name.chars().all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '.' || c == '-')
}
