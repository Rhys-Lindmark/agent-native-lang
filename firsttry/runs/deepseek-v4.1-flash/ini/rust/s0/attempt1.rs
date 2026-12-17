use std::collections::BTreeMap;
use std::io::{self, BufRead, Write};

fn is_valid_name(s: &str) -> bool {
    !s.is_empty()
        && s.chars()
            .all(|c| c.is_ascii_alphanumeric() || c == '_' || c == '.' || c == '-')
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    // Section name -> (key -> value) preserving insertion order for keys? Need sorted by byte value for KEYS,
    // so use BTreeMap which sorts by byte value (String Ord is byte-wise lexicographic).
    let mut sections: BTreeMap<String, BTreeMap<String, String>> = BTreeMap::new();
    let mut current_section: Option<String> = None;
    let mut in_config = true;
    let mut line_no: usize = 0;
    let mut error: Option<usize> = None;

    let mut lines = stdin.lock().lines();

    while let Some(line_res) = lines.next() {
        let line = match line_res {
            Ok(l) => l,
            Err(_) => break,
        };
        line_no += 1;

        if in_config {
            let trimmed = line.trim();
            // Check for separator
            if trimmed == "---" && !line.contains('\n') {
                // It's exactly "---" after trim? The spec says "a line that is exactly `---`". 
                // "exactly" likely means the line content equals "---" possibly with trailing \r? 
                // We'll treat trimmed == "---" as separator. But "exactly" might mean no whitespace.
                // Let's be strict: line == "---" (after removing \r). Hmm.
                // The example has "---" alone. We'll accept trimmed == "---" to be safe? 
                // Actually spec: "a line that is exactly `---`". That suggests no leading/trailing whitespace.
                // But then config line "  ---  " would be invalid config. Let's check exact.
                if line == "---" || line == "---\r" {
                    in_config = false;
                    continue;
                }
            }

            if trimmed.is_empty() {
                continue;
            }

            let first = trimmed.chars().next().unwrap();
            if first == ';' || first == '#' {
                continue;
            }

            if trimmed.starts_with('[') {
                // Section header: trimmed line is `[name]`; name inside trimmed.
                if trimmed.ends_with(']') && trimmed.len() >= 2 {
                    let name = &trimmed[1..trimmed.len() - 1];
                    let name = name.trim();
                    if is_valid_name(name) {
                        current_section = Some(name.to_string());
                        sections.entry(name.to_string()).or_insert_with(BTreeMap::new);
                        continue;
                    }
                }
                // invalid section header
                error = Some(line_no);
                break;
            }

            // entry: contains '='
            if let Some(eq_pos) = trimmed.find('=') {
                if current_section.is_none() {
                    error = Some(line_no);
                    break;
                }
                let key = trimmed[..eq_pos].trim();
                let value = trimmed[eq_pos + 1..].trim();
                if is_valid_name(key) {
                    let sec = current_section.as_ref().unwrap();
                    sections
                        .get_mut(sec)
                        .unwrap()
                        .insert(key.to_string(), value.to_string());
                    continue;
                } else {
                    error = Some(line_no);
                    break;
                }
            }

            // none of the above
            error = Some(line_no);
            break;
        } else {
            // query mode
            let q = line.trim();
            if q.is_empty() {
                continue;
            }
            let mut parts = q.split(' ');
            let cmd = parts.next().unwrap_or("");
            match cmd {
                "GET" => {
                    let sec = parts.next().unwrap_or("");
                    let key = parts.next().unwrap_or("");
                    if let Some(map) = sections.get(sec) {
                        if let Some(val) = map.get(key) {
                            writeln!(out, "{}", val).unwrap();
                        } else {
                            writeln!(out, "MISSING").unwrap();
                        }
                    } else {
                        writeln!(out, "MISSING").unwrap();
                    }
                }
                "KEYS" => {
                    let sec = parts.next().unwrap_or("");
                    if let Some(map) = sections.get(sec) {
                        if map.is_empty() {
                            writeln!(out, "(none)").unwrap();
                        } else {
                            let keys: Vec<&String> = map.keys().collect();
                            let joined = keys
                                .iter()
                                .map(|s| s.as_str())
                                .collect::<Vec<_>>()
                                .join(" ");
                            writeln!(out, "{}", joined).unwrap();
                        }
                    } else {
                        writeln!(out, "MISSING").unwrap();
                    }
                }
                _ => {
                    // well-formed guaranteed, but just in case
                }
            }
        }
    }

    if let Some(n) = error {
        writeln!(out, "ERR {}", n).unwrap();
    }

    out.flush().unwrap();
}
