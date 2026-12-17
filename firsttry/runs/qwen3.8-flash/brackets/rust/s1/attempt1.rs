use std::io::{self, BufRead, Write};

fn main() {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut out = stdout.lock();

    for line in stdin.lock().lines() {
        let line = match line {
            Ok(l) => l,
            Err(_) => break,
        };

        // Skip completely empty lines
        if line.is_empty() {
            continue;
        }

        let mut stack: Vec<(char, usize)> = Vec::new(); // (opening bracket, 1-based column)
        let mut depth = 0usize;
        let mut max_depth = 0usize;
        let mut error_col: Option<usize> = None;

        for (i, ch) in line.char_indices() {
            let col = i + 1; // 1-based column

            match ch {
                '(' | '[' | '{' | '<' => {
                    stack.push((ch, col));
                    depth += 1;
                    if depth > max_depth {
                        max_depth = depth;
                    }
                }
                ')' | ']' | '}' | '>' => {
                    let matches_top = match stack.last() {
                        Some(&(open_ch, _)) => {
                            (open_ch == '(' && ch == ')') ||
                            (open_ch == '[' && ch == ']') ||
                            (open_ch == '{' && ch == '}') ||
                            (open_ch == '<' && ch == '>')
                        }
                        None => false,
                    };

                    if matches_top {
                        stack.pop();
                        depth -= 1;
                    } else {
                        error_col = Some(col);
                        break;
                    }
                }
                _ => {}
            }
        }

        if let Some(err_col) = error_col {
            writeln!(out, "ERR {}", err_col).unwrap();
        } else if !stack.is_empty() {
            // Unclosed brackets: report the column of the most recently opened one that is still unclosed.
            // The stack contains all unclosed openers in order. The "most recently opened" one that is still unclosed
            // is the last element pushed onto the stack (top of stack), since we never popped it.
            let (_, col) = stack.last().unwrap();
            writeln!(out, "ERR {}", col).unwrap();
        } else {
            writeln!(out, "OK {}", max_depth).unwrap();
        }
    }

    out.flush().unwrap();
}
