use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        if let Ok(text) = line {
            if text.trim().is_empty() {
                continue;
            }
            process_line(&text);
        }
    }
}

fn process_line(line: &str) {
    let chars: Vec<char> = line.chars().collect();
    let mut pos = 0;
    let mut tokens = Vec::new();

    while pos < chars.len() {
        // Skip spaces and tabs
        if chars[pos] == ' ' || chars[pos] == '\t' {
            pos += 1;
            continue;
        }

        let col = pos + 1;
        let c = chars[pos];

        if c.is_ascii_alphabetic() || c == '_' {
            // ID
            let start = pos;
            while pos < chars.len() && (chars[pos].is_ascii_alphanumeric() || chars[pos] == '_') {
                pos += 1;
            }
            let text: String = chars[start..pos].iter().collect();
            tokens.push(format!("ID:{}", text));
        } else if c.is_ascii_digit() {
            // INT
            let start = pos;
            while pos < chars.len() && chars[pos].is_ascii_digit() {
                pos += 1;
            }
            if pos < chars.len() && (chars[pos].is_ascii_alphabetic() || chars[pos] == '_') {
                println!("ERR {}", col);
                return;
            }
            let text: String = chars[start..pos].iter().collect();
            tokens.push(format!("INT:{}", text));
        } else if c == '"' {
            // STR
            let start = pos;
            pos += 1; // skip opening quote
            while pos < chars.len() && chars[pos] != '"' {
                if chars[pos] == '\\' {
                    if pos + 1 >= chars.len() {
                        println!("ERR {}", pos + 1); // Error at backslash
                        return;
                    }
                    let next = chars[pos + 1];
                    if next == '"' || next == '\\' || next == 'n' || next == 't' {
                        pos += 2;
                    } else {
                        println!("ERR {}", pos + 1);
                        return;
                    }
                } else {
                    pos += 1;
                }
            }
            if pos >= chars.len() {
                println!("ERR {}", col); // Missing closing quote
                return;
            }
            pos += 1; // skip closing quote
            let text: String = chars[start..pos].iter().collect();
            tokens.push(format!("STR:{}", text));
        } else {
            // OP or Error
            let op_text = get_op(&chars, pos);
            if let Some(op) = op_text {
                tokens.push(format!("OP:{}", op));
                pos += op.len();
            } else {
                println!("ERR {}", col);
                return;
            }
        }
    }
    println!("{}", tokens.join(" "));
}

fn get_op(chars: &[char], pos: usize) -> Option<String> {
    if pos + 1 >= chars.len() {
        // Single char check
        let c = chars[pos];
        if "+-*/<>=!(){};".contains(c) {
            return Some(c.to_string());
        }
        return None;
    }

    // Check 2-char ops
    let two_char: String = chars[pos..pos + 2].iter().collect();
    match two_char.as_str() {
        "==" | "!=" | "<=" | ">=" | "&&" | "||" => return Some(two_char),
        _ => {}
    }

    // Fallback to 1-char ops
    let c = chars[pos];
    if "+-*/<>=!(){};".contains(c) {
        return Some(c.to_string());
    }

    None
}
