use std::io::{self, BufRead};

fn main() {
    let stdin = io::stdin();
    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => continue,
        };
        
        // Skip completely empty lines
        if line.is_empty() {
            continue;
        }
        
        let mut stack: Vec<(char, usize)> = Vec::new(); // (opening bracket, column 1-based)
        let mut max_depth = 0;
        let mut error_col = None;
        
        for (i, ch) in line.char_indices() {
            let col = i + 1; // 1-based column
            
            match ch {
                '(' | '[' | '{' | '<' => {
                    stack.push((ch, col));
                    if stack.len() > max_depth {
                        max_depth = stack.len();
                    }
                }
                ')' | ']' | '}' | '>' => {
                    let expected_open = match ch {
                        ')' => '(',
                        ']' => '[',
                        '}' => '{',
                        '>' => '<',
                        _ => unreachable!(),
                    };
                    
                    if let Some(&(open_ch, _)) = stack.last() {
                        if open_ch == expected_open {
                            stack.pop();
                        } else {
                            // Mismatched closing bracket
                            error_col = Some(col);
                            break;
                        }
                    } else {
                        // No opener to match this closer
                        error_col = Some(col);
                        break;
                    }
                }
                _ => {}
            }
        }
        
        if let Some(err) = error_col {
            println!("ERR {}", err);
        } else if !stack.is_empty() {
            // Unclosed brackets remain; report the most recently opened one still unclosed
            // The last element in the stack is the most recent unclosed opener
            let (_, col) = stack.last().unwrap();
            println!("ERR {}", col);
        } else {
            println!("OK {}", max_depth);
        }
    }
}
