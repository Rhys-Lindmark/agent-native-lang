use std::io::{self, BufRead, Write};

fn is_valid_name_char(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '_' || c == '.' || c == '-'
}

fn is_valid_name(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    for c in s.chars() {
        if !is_valid_name_char(c) {
            return false;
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
    let sep_index = lines.iter().position(|l| l.trim_end_matches('\r') == "---");
    
    let config_lines: &[String];
    let query_lines: &[String];
    
    if let Some(idx) = sep_index {
        config_lines = &lines[..idx];
        query_lines = &lines[idx + 1..];
    } else {
        config_lines = &lines[..];
        query_lines = &[];
    }

    // Parse config
    // sections: HashMap<String, HashMap<String, String>>
    // We need to preserve order of keys within a section? No, KEYS sorts by byte value.
    // But we need to track which sections exist and their keys.
    use std::collections::HashMap;
    
    let mut sections: HashMap<String, HashMap<String, String>> = HashMap::new();
    let mut current_section: Option<String> = None;
    
    let mut error_line: Option<usize> = None;
    
    for (i, raw_line) in config_lines.iter().enumerate() {
        let line_num = i + 1; // 1-based
        let trimmed = raw_line.trim();
        
        // Skip empty or whitespace-only lines
        if trimmed.is_empty() {
            continue;
        }
        
        // Check for comment
        if trimmed.starts_with(';') || trimmed.starts_with('#') {
            continue;
        }
        
        // Check for section header
        if trimmed.starts_with('[') && trimmed.ends_with(']') {
            let inner = &trimmed[1..trimmed.len()-1].trim();
            if !is_valid_name(inner) {
                error_line = Some(line_num);
                break;
            }
            current_section = Some(inner.to_string());
            // Ensure section exists in map
            if !sections.contains_key(inner) {
                sections.insert(inner.to_string(), HashMap::new());
            }
            continue;
        }
        
        // Must be an entry
        if let Some(eq_pos) = trimmed.find('=') {
            let key_part = trimmed[..eq_pos].trim();
            let val_part = trimmed[eq_pos+1..].trim();
            
            if !is_valid_name(key_part) {
                error_line = Some(line_num);
                break;
            }
            
            match current_section {
                Some(ref sec) => {
                    let entries = sections.get_mut(sec).unwrap();
                    entries.insert(key_part.to_string(), val_part.to_string());
                }
                None => {
                    // Entry before any section header
                    error_line = Some(line_num);
                    break;
                }
            }
        } else {
            // Not a valid line type
            error_line = Some(line_num);
            break;
        }
    }
    
    if let Some(err) = error_line {
        writeln!(out, "ERR {}", err).unwrap();
        return;
    }
    
    // Process queries
    for qline in query_lines {
        let trimmed_q = qline.trim();
        if trimmed_q.is_empty() {
            continue;
        }
        
        let parts: Vec<&str> = trimmed_q.splitn(3, ' ').collect();
        
        if parts[0] == "GET" {
            if parts.len() < 3 {
                // Malformed query, but task says always well-formed
                continue;
            }
            let section = parts[1];
            let key = parts[2];
            
            match sections.get(section) {
                Some(entries) => {
                    match entries.get(key) {
                        Some(val) => {
                            writeln!(out, "{}", val).unwrap();
                        }
                        None => {
                            writeln!(out, "MISSING").unwrap();
                        }
                    }
                }
                None => {
                    writeln!(out, "MISSING").unwrap();
                }
            }
        } else if parts[0] == "KEYS" {
            if parts.len() < 2 {
                continue;
            }
            let section = parts[1];
            
            match sections.get(section) {
                Some(entries) => {
                    if entries.is_empty() {
                        writeln!(out, "(none)").unwrap();
                    } else {
                        let mut keys: Vec<&String> = entries.keys().collect();
                        keys.sort_by(|a, b| a.as_bytes().cmp(b.as_bytes()));
                        let joined = keys.iter().map(|k| k.as_str()).collect::<Vec<_>>().join(" ");
                        writeln!(out, "{}", joined).unwrap();
                    }
                }
                None => {
                    writeln!(out, "MISSING").unwrap();
                }
            }
        }
    }
}
