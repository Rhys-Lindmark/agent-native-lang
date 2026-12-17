use std::io::{self, Read};

fn valid_name(s: &str) -> bool {
    if s.is_empty() {
        return false;
    }
    for c in s.chars() {
        let ok = c.is_ascii_alphanumeric() || c == '_' || c == '.' || c == '-';
        if !ok {
            return false;
        }
    }
    true
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    // Split into lines. We need to handle the possibility of a trailing newline.
    let all_lines: Vec<&str> = input.split('\n').collect();
    // If input ends with '\n', split produces a trailing empty string that wasn't really a line.
    // But we must count lines carefully. Let's build a list of lines:
    // The actual lines are all_lines except possibly the last if it's empty due to trailing newline.
    let mut lines: Vec<&str> = Vec::new();
    {
        let n = all_lines.len();
        let mut end = n;
        // If the input is empty, there are no lines.
        if input.is_empty() {
            end = 0;
        } else if input.ends_with('\n') {
            // last element is the empty string after final newline; it's not a line
            end = n - 1;
        }
        for i in 0..end {
            lines.push(all_lines[i]);
        }
    }

    // Find the separator line that is exactly "---"
    let mut sep_index: Option<usize> = None;
    for (i, line) in lines.iter().enumerate() {
        if *line == "---" {
            sep_index = Some(i);
            break;
        }
    }

    let config_end = sep_index.unwrap_or(lines.len());

    // Data structures: sections in order of first appearance.
    // For each section: name, and a map from key -> value preserving insertion order? 
    // We need KEYS sorted by byte value. We can store keys in a Vec and update values.
    struct Section {
        name: String,
        keys: Vec<String>, // keys in insertion order, but we sort on output
        values: Vec<String>,
    }

    let mut sections: Vec<Section> = Vec::new();

    fn find_section(sections: &Vec<Section>, name: &str) -> Option<usize> {
        for (i, s) in sections.iter().enumerate() {
            if s.name == name {
                return Some(i);
            }
        }
        None
    }

    let mut current: Option<usize> = None;

    let mut err: Option<usize> = None;

    for (i, line) in lines.iter().enumerate() {
        if i >= config_end {
            break;
        }
        let trimmed = line.trim_matches(|c| c == ' ' || c == '\t');
        if trimmed.is_empty() {
            continue;
        }
        let first = trimmed.chars().next().unwrap();
        if first == ';' || first == '#' {
            continue;
        }
        if trimmed.starts_with('[') && trimmed.ends_with(']') && trimmed.len() >= 2 {
            let name = trimmed[1..trimmed.len() - 1].trim_matches(|c| c == ' ' || c == '\t');
            if !valid_name(name) {
                err = Some(i + 1);
                break;
            }
            if let Some(idx) = find_section(&sections, name) {
                current = Some(idx);
            } else {
                sections.push(Section {
                    name: name.to_string(),
                    keys: Vec::new(),
                    values: Vec::new(),
                });
                current = Some(sections.len() - 1);
            }
            continue;
        }
        // entry
        if let Some(eq_pos) = trimmed.find('=') {
            let key = trimmed[..eq_pos].trim_matches(|c| c == ' ' || c == '\t');
            let value = trimmed[eq_pos + 1..].trim_matches(|c| c == ' ' || c == '\t');
            if !valid_name(key) {
                err = Some(i + 1);
                break;
            }
            if current.is_none() {
                err = Some(i + 1);
                break;
            }
            let sec = &mut sections[current.unwrap()];
            // find existing key
            let mut found = None;
            for (ki, k) in sec.keys.iter().enumerate() {
                if k == key {
                    found = Some(ki);
                    break;
                }
            }
            if let Some(ki) = found {
                sec.values[ki] = value.to_string();
            } else {
                sec.keys.push(key.to_string());
                sec.values.push(value.to_string());
            }
        } else {
            err = Some(i + 1);
            break;
        }
    }

    if let Some(n) = err {
        println!("ERR {}", n);
        return;
    }

    // Answer queries
    if let Some(si) = sep_index {
        for line in lines.iter().skip(si + 1) {
            // Each query line is well-formed with tokens separated by one space.
            let mut parts: Vec<&str> = line.split(' ').collect();
            if parts.is_empty() {
                continue;
            }
            match parts[0] {
                "GET" => {
                    if parts.len() < 3 {
                        continue;
                    }
                    let section = parts[1];
                    let key = parts[2];
                    let mut out = String::from("MISSING");
                    if let Some(idx) = find_section(&sections, section) {
                        let sec = &sections[idx];
                        for (ki, k) in sec.keys.iter().enumerate() {
                            if k == key {
                                out = sec.values[ki].clone();
                                break;
                            }
                        }
                    }
                    println!("{}", out);
                }
                "KEYS" => {
                    if parts.len() < 2 {
                        continue;
                    }
                    let section = parts[1];
                    if let Some(idx) = find_section(&sections, section) {
                        let sec = &sections[idx];
                        if sec.keys.is_empty() {
                            println!("(none)");
                        } else {
                            let mut sorted: Vec<&String> = sec.keys.iter().collect();
                            sorted.sort();
                            let joined = sorted.iter().map(|s| s.as_str()).collect::<Vec<_>>().join(" ");
                            println!("{}", joined);
                        }
                    } else {
                        println!("MISSING");
                    }
                }
                _ => {}
            }
        }
    }
}
