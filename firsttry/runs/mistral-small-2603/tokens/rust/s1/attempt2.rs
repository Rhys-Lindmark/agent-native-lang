use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = line.unwrap_or_default();
        if line.trim().is_empty() {
            continue;
        }
        match tokenize_line(&line) {
            Ok(tokens) => {
                println!("{}", tokens.join(" "));
            }
            Err((col, _)) => {
                println!("ERR {}", col);
            }
        }
    }
}

fn tokenize_line(line: &str) -> Result<Vec<String>, (usize, String)> {
    let mut tokens = Vec::new();
    let mut chars = line.chars().enumerate().peekable();
    let mut col = 1;

    while let Some((idx, ch)) = chars.next() {
        if ch.is_ascii_whitespace() {
            col += 1;
            continue;
        }

        match ch {
            '"' => {
                // Handle string literal
                let start_col = col;
                let mut s = String::from(ch);
                let mut valid = true;
                let mut escape = false;

                while let Some((_, next_ch)) = chars.next() {
                    col += 1;
                    if escape {
                        match next_ch {
                            '"' | '\\' | 'n' | 't' => {
                                s.push('\\');
                                s.push(next_ch);
                                escape = false;
                            }
                            _ => {
                                valid = false;
                                break;
                            }
                        }
                    } else if next_ch == '\\' {
                        escape = true;
                    } else if next_ch == '"' {
                        s.push(next_ch);
                        tokens.push(format!("STR:{}", s));
                        break;
                    } else {
                        s.push(next_ch);
                    }
                }

                if !valid || escape {
                    return Err((start_col, "unterminated string".to_string()));
                }
            }
            '0'..='9' => {
                // Handle integer literal
                let start_col = col;
                let mut num = String::from(ch);
                let mut valid = true;

                while let Some((_, next_ch)) = chars.peek() {
                    if next_ch.is_ascii_digit() {
                        num.push(*next_ch);
                        chars.next();
                        col += 1;
                    } else if next_ch.is_ascii_alphabetic() || *next_ch == '_' {
                        valid = false;
                        break;
                    } else {
                        break;
                    }
                }

                if !valid {
                    return Err((start_col, "invalid digit in number".to_string()));
                }
                tokens.push(format!("INT:{}", num));
            }
            'a'..='z' | 'A'..='Z' | '_' => {
                // Handle identifier
                let start_col = col;
                let mut id = String::from(ch);

                while let Some((_, next_ch)) = chars.peek() {
                    if next_ch.is_ascii_alphanumeric() || *next_ch == '_' {
                        id.push(*next_ch);
                        chars.next();
                        col += 1;
                    } else {
                        break;
                    }
                }
                tokens.push(format!("ID:{}", id));
            }
            '=' | '!' | '<' | '>' | '&' | '|' | '+' | '-' | '*' | '/' | '(' | ')' | '{' | '}' | ';' => {
                // Handle operators
                let start_col = col;
                let mut op = String::from(ch);
                let is_double = match ch {
                    '=' | '!' | '<' | '>' | '&' | '|' => true,
                    _ => false,
                };

                if is_double {
                    if let Some((_, next_ch)) = chars.peek() {
                        let pair = format!("{}{}", ch, next_ch);
                        if pair == "==" || pair == "!=" || pair == "<=" || pair == ">=" ||
                           pair == "&&" || pair == "||" {
                            op.push(*next_ch);
                            chars.next();
                            col += 1;
                        }
                    }
                }
                tokens.push(format!("OP:{}", op));
            }
            _ => {
                return Err((col, "invalid character".to_string()));
            }
        }
        col += 1;
    }

    Ok(tokens)
}
