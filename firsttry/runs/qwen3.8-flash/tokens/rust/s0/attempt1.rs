use std::io::{self, Read};

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).unwrap();

    for line in input.lines() {
        // Skip empty lines or lines with only spaces and tabs
        if line.trim_matches(|c| c == ' ' || c == '\t').is_empty() {
            continue;
        }

        match tokenize(line) {
            Ok(tokens) => {
                let parts: Vec<String> = tokens.iter().map(|(kind, text)| format!("{}:{}", kind, text)).collect();
                println!("{}", parts.join(" "));
            }
            Err(col) => {
                println!("ERR {}", col);
            }
        }
    }
}

fn tokenize(line: &str) -> Result<Vec<(String, String)>, usize> {
    let chars: Vec<char> = line.chars().collect();
    let n = chars.len();
    let mut pos = 0;
    let mut tokens: Vec<(String, String)> = Vec::new();

    while pos < n {
        // Skip spaces and tabs
        if chars[pos] == ' ' || chars[pos] == '\t' {
            pos += 1;
            continue;
        }

        let ch = chars[pos];
        let start_col = pos + 1; // 1-based column

        if is_id_start(ch) {
            // ID token
            let start_pos = pos;
            pos += 1;
            while pos < n && is_id_char(chars[pos]) {
                pos += 1;
            }
            let text: String = chars[start_pos..pos].iter().collect();
            tokens.push(("ID".to_string(), text));
        } else if ch.is_ascii_digit() {
            // INT token
            let start_pos = pos;
            pos += 1;
            while pos < n && chars[pos].is_ascii_digit() {
                pos += 1;
            }
            // Check if immediately followed by ASCII letter or _
            if pos < n && (chars[pos].is_ascii_alphabetic() || chars[pos] == '_') {
                return Err(start_col);
            }
            let text: String = chars[start_pos..pos].iter().collect();
            tokens.push(("INT".to_string(), text));
        } else if ch == '"' {
            // STR token
            let start_pos = pos;
            pos += 1; // skip opening quote
            let mut closed = false;
            while pos < n {
                if chars[pos] == '\\' {
                    // escape sequence
                    if pos + 1 >= n {
                        return Err(start_col);
                    }
                    let next = chars[pos + 1];
                    if next != '"' && next != '\\' && next != 'n' && next != 't' {
                        return Err(pos + 1); // error at backslash's column (1-based)
                    }
                    pos += 2; // skip backslash and the escaped char
                } else if chars[pos] == '"' {
                    pos += 1; // skip closing quote
                    closed = true;
                    break;
                } else {
                    pos += 1;
                }
            }
            if !closed {
                return Err(start_col);
            }
            let text: String = chars[start_pos..pos].iter().collect();
            tokens.push(("STR".to_string(), text));
        } else {
            // OP token - longest match first
            let op_strs: &[&str] = &[
                "==", "!=", "<=", ">=", "&&", "||",
                "+", "-", "*", "/", "<", ">", "=", "!", "(", ")", "{", "}", ";",
            ];

            let mut matched = false;
            for &op in op_strs {
                let len = op.len();
                if pos + len <= n {
                    let slice: String = chars[pos..pos+len].iter().collect();
                    if slice == op {
                        tokens.push(("OP".to_string(), op.to_string()));
                        pos += len;
                        matched = true;
                        break;
                    }
                }
            }

            if !matched {
                return Err(start_col);
            }
        }
    }

    Ok(tokens)
}

fn is_id_start(c: char) -> bool {
    c.is_ascii_alphabetic() || c == '_'
}

fn is_id_char(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '_'
}
