use std::collections::{BTreeMap, HashMap};
use std::io::{self, BufRead, Write};

fn is_valid_name(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    for c in s.chars() {
        match c {
            'A'..='Z' | 'a'..='z' | '0'..='9' | '_' | '.' | '-' => {}
            _ => return false,
        }
    }
    true
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = stdout.lock();

    // Read all lines from stdin
    let mut lines: Vec<String> = Vec::new();
    for line in stdin.lock().lines() {
        match line {
            Ok(l) => lines.push(l),
            Err(_) => break,
        }
    }

    // Find the separator "---"
    let sep_idx = lines.iter().position(|l| l == "---");

    let config_lines: &[String];
    let query_lines: &[String];

    if let Some(idx) = sep_idx {
        config_lines = &lines[..idx];
        query_lines = &lines[idx + 1..];
    } else {
        config_lines = &lines[..];
        query_lines = &[];
    }

    // Parse config
    // sections: map section name -> BTreeMap<key, value> (BTreeMap keeps keys sorted by byte value)
    let mut sections: HashMap<String, BTreeMap<String, String>> = HashMap::new();
    let mut current_section: Option<String> = None;
    let mut error_line: Option<usize> = None;

    for (i, line) in config_lines.iter().enumerate() {
        let line_num = i + 1; // 1-based
        let trimmed = line.trim();

        // Empty or only whitespace
        if trimmed.is_empty() {
            continue;
        }

        // Comment: first character after leading whitespace is ';' or '#'
        if trimmed.starts_with(';') || trimmed.starts_with('#') {
            continue;
        }

        // Section header: [name]
        if trimmed.starts_with('[') && trimmed.ends_with(']') {
            let inner = &trimmed[1..trimmed.len() - 1];
            let name = inner.trim();
            if !is_valid_name(name) {
                error_line = Some(line_num);
                break;
            }
            current_section = Some(name.to_string());
            // Ensure section exists
            sections.entry(name.to_string()).or_insert_with(BTreeMap::new);
            continue;
        }

        // Entry: contains '='
        if trimmed.contains('=') {
            let eq_pos = trimmed.find('=').unwrap();
            let key_part = &trimmed[..eq_pos];
            let val_part = &trimmed[eq_pos + 1..];
            let key = key_part.trim();
            let value = val_part.trim();

            if !is_valid_name(key) {
                error_line = Some(line_num);
                break;
            }

            if current_section.is_none() {
                error_line = Some(line_num);
                break;
            }

            let sec = current_section.as_ref().unwrap();
            sections
                .entry(sec.clone())
                .or_insert_with(BTreeMap::new)
                .insert(key.to_string(), value.to_string());
            continue;
        }

        // Invalid line
        error_line = Some(line_num);
        break;
    }

    if let Some(err) = error_line {
        writeln!(out, "ERR {}", err).unwrap();
        return;
    }

    // Process queries
    for qline in query_lines {
        let parts: Vec<&str> = qline.splitn(3, ' ').collect();
        if parts.len() < 2 {
            continue;
        }
        let cmd = parts[0];
        match cmd {
            "GET" => {
                if parts.len() < 3 {
                    continue;
                }
                let section = parts[1];
                let key = parts[2];
                if let Some(sec_map) = sections.get(section) {
                    if let Some(val) = sec_map.get(key) {
                        writeln!(out, "{}", val).unwrap();
                    } else {
                        writeln!(out, "MISSING").unwrap();
                    }
                } else {
                    writeln!(out, "MISSING").unwrap();
                }
            }
            "KEYS" => {
                let section = parts[1];
                if let Some(sec_map) = sections.get(section) {
                    if sec_map.is_empty() {
                        writeln!(out, "(none)").unwrap();
                    } else {
                        let keys_str: Vec<String> = sec_map.keys().map(|k| k.clone()).collect();
                        writeln!(out, "{}", keys_str.join(" ")).unwrap();
                    }
                } else {
                    writeln!(out, "MISSING").unwrap();
                }
            }
            _ => {}
        }
    }
}
