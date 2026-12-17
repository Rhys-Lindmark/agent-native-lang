use std::collections::BTreeMap;
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let mut lines = stdin.lock().lines().enumerate().map(|(i, l)| (i + 1, l.unwrap()));
    let mut current_section: Option<String> = None;
    let mut sections: BTreeMap<String, BTreeMap<String, String>> = BTreeMap::new();
    let mut has_separator = false;
    let mut line_count = 0;

    while let Some((i, line)) = lines.next() {
        line_count += 1;
        let trimmed = line.trim();
        if trimmed.is_empty() || trimmed.starts_with(';') || trimmed.starts_with('#') {
            continue;
        }
        if trimmed == "---" {
            has_separator = true;
            break;
        }
        if let Some(caps) = trimmed.strip_prefix('[').and_then(|s| s.strip_suffix(']')) {
            let name = caps.trim();
            if !is_valid_name(name) {
                println!("ERR {}", i);
                return;
            }
            current_section = Some(name.to_string());
        } else if let Some(pos) = trimmed.find('=') {
            let key = trimmed[..pos].trim();
            let value = trimmed[pos + 1..].trim();
            if !is_valid_name(key) {
                println!("ERR {}", i);
                return;
            }
            if current_section.is_none() {
                println!("ERR {}", i);
                return;
            }
            let section = current_section.as_ref().unwrap();
            sections
                .entry(section.clone())
                .or_default()
                .insert(key.to_string(), value.to_string());
        } else {
            println!("ERR {}", i);
            return;
        }
    }

    if !has_separator {
        return;
    }

    for (i, line) in lines {
        let parts: Vec<&str> = line.split_whitespace().collect();
        match parts.as_slice() {
            ["GET", section, key] => {
                if let Some(keys) = sections.get(*section) {
                    if let Some(value) = keys.get(*key) {
                        println!("{}", value);
                    } else {
                        println!("MISSING");
                    }
                } else {
                    println!("MISSING");
                }
            }
            ["KEYS", section] => {
                if let Some(keys) = sections.get(*section) {
                    if keys.is_empty() {
                        println!("(none)");
                    } else {
                        let mut keys: Vec<&String> = keys.keys().collect();
                        keys.sort();
                        println!("{}", keys.join(" "));
                    }
                } else {
                    println!("MISSING");
                }
            }
            _ => unreachable!(),
        }
    }
}

fn is_valid_name(name: &str) -> bool {
    if name.is_empty() {
        return false;
    }
    name.chars().all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '.' || c == '-')
}
