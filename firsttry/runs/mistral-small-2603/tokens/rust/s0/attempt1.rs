#![allow(non_snake_case)]
use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() {
            continue;
        }
        let mut tokens = Vec::new();
        let mut chars = line.char_indices().peekable();
        let mut error = None;
        while let Some((col, c)) = chars.next() {
            if c.is_ascii_whitespace() {
                continue;
            }

            if error.is_none() {
                match c {
                    'a'..='z' | 'A'..='Z' | '_' => {
                        let mut ident = String::from(c);
                        while let Some((_, next_c)) = chars.peek() {
                            if next_c.is_ascii_alphanumeric() || *next_c == '_' {
                                ident.push(*next_c);
                                chars.next();
                            } else {
                                break;
                            }
                        }
                        tokens.push(("ID", ident));
                    }
                    '0'..='9' => {
                        let mut num = String::from(c);
                        let start_col = col + 1;
                        let mut has_alpha = false;
                        while let Some((_, next_c)) = chars.peek() {
                            if next_c.is_ascii_digit() {
                                num.push(*next_c);
                                chars.next();
                            } else if next_c.is_ascii_alphabetic() || *next_c == '_' {
                                has_alpha = true;
                                break;
                            } else {
                                break;
                            }
                        }
                        if has_alpha {
                            error = Some(start_col);
                        } else {
                            tokens.push(("INT", num));
                        }
                    }
                    '"' => {
                        let start_col = col + 1;
                        let mut s = String::from(c);
                        let mut valid = true;
                        while let Some((_, next_c)) = chars.next() {
                            s.push(next_c);
                            match next_c {
                                '"' => break,
                                '\\' => {
                                    if let Some((_, esc_c)) = chars.next() {
                                        s.push(esc_c);
                                        match esc_c {
                                            '"' | '\\' | 'n' | 't' => {}
                                            _ => {
                                                valid = false;
                                                error = Some(col + 1);
                                                break;
                                            }
                                        }
                                    } else {
                                        error = Some(col + 1);
                                        valid = false;
                                    }
                                }
                                _ => {}
                            }
                        }
                        if valid && !s.ends_with('"') {
                            error = Some(start_col);
                        }
                        tokens.push(("STR", s));
                    }
                    '=' | '!' | '<' | '>' | '&' | '|' | '+' | '-' | '*' | '/' | '(' | ')' | '{' | '}' | ';' => {
                        let mut op = String::from(c);
                        if let Some((_, next_c)) = chars.peek() {
                            match op.as_str() {
                                "=" if *next_c == '=' => {
                                    op.push('=');
                                    chars.next();
                                }
                                "!" if *next_c == '=' => {
                                    op.push('=');
                                    chars.next();
                                }
                                "<" if *next_c == '=' => {
                                    op.push('=');
                                    chars.next();
                                }
                                ">" if *next_c == '=' => {
                                    op.push('=');
                                    chars.next();
                                }
                                "&" if *next_c == '&' => {
                                    op.push('&');
                                    chars.next();
                                }
                                "|" if *next_c == '|' => {
                                    op.push('|');
                                    chars.next();
                                }
                                _ => {}
                            }
                        }
                        tokens.push(("OP", op));
                    }
                    _ => {
                        error = Some(col + 1);
                    }
                }
            }
        }
        if let Some(col) = error {
            println!("ERR {}", col);
        } else {
            let output: Vec<String> = tokens.iter().map(|(kind, text)| format!("{}:{}", kind, text)).collect();
            println!("{}", output.join(" "));
        }
    }
}
