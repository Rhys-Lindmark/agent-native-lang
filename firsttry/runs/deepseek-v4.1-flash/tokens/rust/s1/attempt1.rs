use std::io::{self, BufRead, Write};

fn is_ident_start(c: char) -> bool {
    c.is_ascii_alphabetic() || c == '_'
}

fn is_ident_continue(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '_'
}

fn tokenize(line: &str) -> Result<Vec<(String, String)>, usize> {
    let chars: Vec<char> = line.chars().collect();
    let mut tokens: Vec<(String, String)> = Vec::new();
    let mut i = 0;
    let n = chars.len();

    while i < n {
        let c = chars[i];
        if c == ' ' || c == '\t' {
            i += 1;
            continue;
        }

        let col = i + 1;

        if is_ident_start(c) {
            let start = i;
            i += 1;
            while i < n && is_ident_continue(chars[i]) {
                i += 1;
            }
            let text: String = chars[start..i].iter().collect();
            tokens.push(("ID".to_string(), text));
            continue;
        }

        if c.is_ascii_digit() {
            let start = i;
            while i < n && chars[i].is_ascii_digit() {
                i += 1;
            }
            if i < n && (chars[i].is_ascii_alphabetic() || chars[i] == '_') {
                return Err(col);
            }
            let text: String = chars[start..i].iter().collect();
            tokens.push(("INT".to_string(), text));
            continue;
        }

        if c == '"' {
            let start = i;
            let mut j = i + 1;
            let mut closed = false;
            while j < n {
                let ch = chars[j];
                if ch == '"' {
                    closed = true;
                    j += 1;
                    break;
                }
                if ch == '\\' {
                    let esc_col = j + 1;
                    if j + 1 >= n {
                        return Err(esc_col);
                    }
                    let next = chars[j + 1];
                    if next == '"' || next == '\\' || next == 'n' || next == 't' {
                        j += 2;
                    } else {
                        return Err(esc_col);
                    }
                } else {
                    j += 1;
                }
            }
            if !closed {
                return Err(col);
            }
            let text: String = chars[start..j].iter().collect();
            tokens.push(("STR".to_string(), text));
            i = j;
            continue;
        }

        // Operators
        let two: Option<&str> = if i + 1 < n {
            let pair = (c, chars[i + 1]);
            match pair {
                ('=', '=') => Some("=="),
                ('!', '=') => Some("!="),
                ('<', '=') => Some("<="),
                ('>', '=') => Some(">="),
                ('&', '&') => Some("&&"),
                ('|', '|') => Some("||"),
                _ => None,
            }
        } else {
            None
        };

        if let Some(op) = two {
            tokens.push(("OP".to_string(), op.to_string()));
            i += 2;
            continue;
        }

        match c {
            '+' | '-' | '*' | '/' | '<' | '>' | '=' | '!' | '(' | ')' | '{' | '}' | ';' => {
                tokens.push(("OP".to_string(), c.to_string()));
                i += 1;
                continue;
            }
            _ => return Err(col),
        }
    }

    Ok(tokens)
}

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());

    for line_res in stdin.lock().lines() {
        let line = match line_res {
            Ok(l) => l,
            Err(_) => break,
        };
        // Skip lines that are empty or contain only spaces and tabs
        if line.chars().all(|c| c == ' ' || c == '\t') {
            continue;
        }
        match tokenize(&line) {
            Ok(tokens) => {
                let mut first = true;
                for (kind, text) in tokens {
                    if !first {
                        write!(out, " ").unwrap();
                    }
                    first = false;
                    write!(out, "{}:{}", kind, text).unwrap();
                }
                writeln!(out).unwrap();
            }
            Err(col) => {
                writeln!(out, "ERR {}", col).unwrap();
            }
        }
    }
}
