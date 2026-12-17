use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };

        // Skip lines that are empty or contain only spaces and tabs
        if line.trim().is_empty() && !line.contains(|c: char| c != ' ' && c != '\t') {
            if line.is_empty() || line.chars().all(|c| c == ' ' || c == '\t') {
                continue;
            }
        }

        match tokenize(&line) {
            Ok(tokens) => println!("{}", tokens.join(" ")),
            Err(col) => println!("ERR {}", col),
        }
    }
}

fn tokenize(line: &str) -> Result<Vec<String>, usize> {
    let chars: Vec<char> = line.chars().collect();
    let mut pos = 0;
    let mut tokens = Vec::new();

    while pos < chars.len() {
        let c = chars[pos];
        let col = pos + 1;

        if c == ' ' || c == '\t' {
            pos += 1;
            continue;
        }

        if c.is_ascii_alphabetic() || c == '_' {
            let start = pos;
            while pos < chars.len() && (chars[pos].is_ascii_alphanumeric() || chars[pos] == '_') {
                pos += 1;
            }
            let text: String = chars[start..pos].iter().collect();
            tokens.push(format!("ID:{}", text));
        } else if c.is_ascii_digit() {
            let start = pos;
            while pos < chars.len() && chars[pos].is_ascii_digit() {
                pos += 1;
            }
            // Check if digits are immediately followed by a letter or underscore
            if pos < chars.len() && (chars[pos].is_ascii_alphabetic() || chars[pos] == '_') {
                return Err(col);
            }
            let text: String = chars[start..pos].iter().collect();
            tokens.push(format!("INT:{}", text));
        } else if c == '"' {
            let start_pos = pos;
            let mut text = String::from("\"");
            pos += 1;
            let mut closed = false;
            while pos < chars.len() {
                if chars[pos] == '\\' {
                    if pos + 1 < chars.len() {
                        let next = chars[pos + 1];
                        if next == '"' || next == '\\' || next == 'n' || next == 't' {
                            text.push('\\');
                            text.push(next);
                            pos += 2;
                            continue;
                        } else {
                            return Err(pos + 1); // Error at the backslash's column
                        }
                    } else {
                        return Err(pos + 1); // Backslash at end of line
                    }
                } else if chars[pos] == '"' {
                    text.push('"');
                    closed = true;
                    pos += 1;
                    break;
                } else {
                    text.push(chars[pos]);
                    pos += 1;
                }
            }
            if !closed {
                return Err(start_pos + 1);
            }
            tokens.push(format!("STR:{}", text));
        } else {
            // Operators
            let remaining: String = chars[pos..].iter().collect();
            let ops = ["==", "!=", "<=", ">=", "&&", "||"];
            let mut found_op = None;

            for op in ops {
                if remaining.starts_with(op) {
                    found_op = Some(op);
                    break;
                }
            }

            if let Some(op) = found_op {
                tokens.push(format!("OP:{}", op));
                pos += op.len();
            } else {
                let single_ops = "+-*/<>=!(){} ;";
                if single_ops.contains(c) {
                    tokens.push(format!("OP:{}", c));
                    pos += 1;
                } else {
                    return Err(col);
                }
            }
        }
    }
    Ok(tokens)
}
