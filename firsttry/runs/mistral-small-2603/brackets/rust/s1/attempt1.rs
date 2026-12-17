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
        let mut is_ok = true;

        for (col, c) in line.chars().enumerate() {
            let col = col + 1; // 1-based column
            match c {
                '(' | '[' | '{' | '<' => {
                    stack.push((c, col));
                    if stack.len() > max_depth {
                        max_depth = stack.len();
                    }
                }
                ')' => {
                    if let Some((expected, _)) = stack.last() {
                        if *expected != '(' {
                            error_col = col;
                            is_ok = false;
                            break;
                        }
                    } else {
                        error_col = col;
                        is_ok = false;
                        break;
                    }
                    stack.pop();
                }
                ']' => {
                    if let Some((expected, _)) = stack.last() {
                        if *expected != '[' {
                            error_col = col;
                            is_ok = false;
                            break;
                        }
                    } else {
                        error_col = col;
                        is_ok = false;
                        break;
                    }
                    stack.pop();
                }
                '}' => {
                    if let Some((expected, _)) = stack.last() {
                        if *expected != '{' {
                            error_col = col;
                            is_ok = false;
                            break;
                        }
                    } else {
                        error_col = col;
                        is_ok = false;
                        break;
                    }
                    stack.pop();
                }
                '>' => {
                    if let Some((expected, _)) = stack.last() {
                        if *expected != '<' {
                            error_col = col;
                            is_ok = false;
                            break;
                        }
                    } else {
                        error_col = col;
                        is_ok = false;
                        break;
                    }
                    stack.pop();
                }
                _ => {}
            }
        }

        if !is_ok {
            println!("ERR {}", error_col);
        } else if !stack.is_empty() {
            println!("ERR {}", stack.last().unwrap().1);
        } else {
            println!("OK {}", max_depth);
        }
    }
}
