use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = line.expect("Failed to read line");
        if line.is_empty() {
            continue;
        }
        let mut stack = Vec::new();
        let mut max_depth = 0;
        let mut error_col = 0;
        let mut found_error = false;

        for (col, c) in line.chars().enumerate() {
            match c {
                '(' | '[' | '{' | '<' => {
                    stack.push((c, col + 1)); // 1-based column
                    if stack.len() > max_depth {
                        max_depth = stack.len();
                    }
                }
                ')' | ']' | '}' | '>' => {
                    if let Some((last_open, last_col)) = stack.pop() {
                        let expected = match c {
                            ')' => '(',
                            ']' => '[',
                            '}' => '{',
                            '>' => '<',
                            _ => unreachable!(),
                        };
                        if last_open != expected {
                            error_col = col + 1;
                            found_error = true;
                            break;
                        }
                    } else {
                        error_col = col + 1;
                        found_error = true;
                        break;
                    }
                }
                _ => {}
            }
        }

        if found_error {
            println!("ERR {}", error_col);
        } else if !stack.is_empty() {
            // If there are unclosed brackets, use the column of the most recent one
            // We stored the column when we pushed it, so we need to find the last one
            if let Some((_, col)) = stack.last() {
                error_col = *col;
            }
            println!("ERR {}", error_col);
        } else {
            println!("OK {}", max_depth);
        }
    }
}
