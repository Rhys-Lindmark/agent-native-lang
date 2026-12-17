use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    for line in input.lines() {
        // Skip empty lines or lines with only spaces and tabs
        if line.trim_matches(|c| c == ' ' || c == '\t').is_empty() {
            continue;
        }

        match tokenize_line(line) {
            Ok(tokens) => {
                let output: Vec<String> = tokens.iter().map(|(kind, text)| format!("{}:{}", kind, text)).collect();
                println!("{}", output.join(" "));
            }
            Err(col) => {
                println!("ERR {}", col);
            }
        }
    }
}

fn tokenize_line(line: &str) -> Result<Vec<(String, String)>, usize> {
    let chars: Vec<char> = line.chars().collect();
    let len = chars.len();
    let mut pos = 0;
    let mut tokens = Vec::new();

    while pos < len {
        let c = chars[pos];

        // Skip spaces and tabs
        if c == ' ' || c == '\t' {
            pos += 1;
            continue;
        }

        let col = pos + 1; // 1-based column

        // ID: starts with letter or _
        if c.is_ascii_alphabetic() || c == '_' {
            let start = pos;
            pos += 1;
            while pos < len && (chars[pos].is_ascii_alphanumeric() || chars[pos] == '_') {
                pos += 1;
            }
            let text: String = chars[start..pos].iter().collect();
            tokens.push(("ID".to_string(), text));
            continue;
        }

        // INT: one or more digits
        if c.is_ascii_digit() {
            let start = pos;
            pos += 1;
            while pos < len && chars[pos].is_ascii_digit() {
                pos += 1;
            }
            // Check if immediately followed by ASCII letter or _
            if pos < len && (chars[pos].is_ascii_alphabetic() || chars[pos] == '_') {
                return Err(start + 1); // Error at first digit's column
            }
            let text: String = chars[start..pos].iter().collect();
            tokens.push(("INT".to_string(), text));
            continue;
        }

        // STR: starts with "
        if c == '"' {
            let start = pos;
            pos += 1; // skip opening quote
            let mut found_closing = false;
            while pos < len {
                let ch = chars[pos];
                if ch == '"' {
                    pos += 1;
                    found_closing = true;
                    break;
                } else if ch == '\\' {
                    pos += 1;
                    if pos >= len {
                        // Backslash at end of line, missing closing quote
                        return Err(start + 1);
                    }
                    let esc = chars[pos];
                    if esc != '"' && esc != '\\' && esc != 'n' && esc != 't' {
                        return Err(pos); // Error at backslash's column (backslash is at pos-1, so its column is pos)
                        // Wait, the backslash is at position pos-1 (0-indexed), so its column is (pos-1)+1 = pos.
                        // Let me recalculate: when we see '\\', it's at index pos_before_increment.
                        // Actually let me redo this more carefully.
                    }
                    pos += 1;
                } else {
                    pos += 1;
                }
            }
            if !found_closing {
                return Err(start + 1); // Missing closing quote, error at opening quote's column
            }
            let text: String = chars[start..pos].iter().collect();
            tokens.push(("STR".to_string(), text));
            continue;
        }

        // OP: longest match among == != <= >= && || and single chars + - * / < > = ! ( ) { } ;
        // First try two-character operators
        if pos + 1 < len {
            let two_char: String = chars[pos..pos+2].iter().collect();
            if two_char == "==" || two_char == "!=" || two_char == "<=" || two_char == ">=" || two_char == "&&" || two_char == "||" {
                tokens.push(("OP".to_string(), two_char));
                pos += 2;
                continue;
            }
        }

        // Single character operators
        if "+-*/<>=!(){};".contains(c) {
            tokens.push(("OP".to_string(), c.to_string()));
            pos += 1;
            continue;
        }

        // Any other character is an error
        return Err(col);
    }

    Ok(tokens)
}
