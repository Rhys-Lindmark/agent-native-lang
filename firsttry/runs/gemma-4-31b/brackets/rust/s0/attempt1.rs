use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    let handle = stdin.lock();

    for line_result in handle.lines() {
        let line = match line_result {
            Ok(l) => l,
            Err(_) => break,
        };

        // Skip completely empty lines
        if line.is_empty() {
            continue;
        }

        match check_brackets(&line) {
            BracketResult::Ok(depth) => println!("OK {}", depth),
            BracketResult::Err(col) => println!("ERR {}", col),
        }
    }
}

enum BracketResult {
    Ok(usize),
    Err(usize),
}

struct OpenBracket {
    kind: char,
    col: usize,
}

fn check_brackets(text: &str) -> BracketResult {
    let mut stack: Vec<OpenBracket> = Vec::new();
    let mut max_depth = 0;

    for (i, c) in text.chars().enumerate() {
        let col = i + 1;
        match c {
            '(' | '[' | '{' | '<' => {
                stack.push(OpenBracket { kind: c, col });
                let current_depth = stack.len();
                if current_depth > max_depth {
                    max_depth = current_depth;
                }
            }
            ')' | ']' | '}' | '>' => {
                if let Some(last) = stack.pop() {
                    if !is_matching(last.kind, c) {
                        // Mismatch: the current closing bracket is the error
                        return BracketResult::Err(col);
                    }
                } else {
                    // Closing bracket with nothing open
                    return BracketResult::Err(col);
                }
            }
            _ => {} // Ignore other characters
        }
    }

    if let Some(last) = stack.pop() {
        // Scan ended with unclosed openers; error is the most recent one
        BracketResult::Err(last.col)
    } else {
        BracketResult::Ok(max_depth)
    }
}

fn is_matching(open: char, close: char) -> bool {
    match (open, close) {
        ('(', ')') => true,
        ('[', ']') => true,
        ('{', '}') => true,
        ('<', '>') => true,
        _ => false,
    }
}
